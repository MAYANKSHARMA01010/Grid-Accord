"""Download public sources, preserve EV data, and prepare 15-minute feeder data.

Run from any directory: python scripts/data/prepare_datasets.py
Requires the pinned packages in scripts/data/requirements.txt.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq
import requests

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/datasets'
CACHE = ROOT / 'data/raw/downloads'


def log(message):
    print(message, flush=True)


def digest(path, algo='sha256'):
    h = hashlib.new(algo)
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def get_json(url):
    response = requests.get(url, timeout=(30, 120))
    response.raise_for_status()
    return response.json()


def download(url, dest, expected_md5=None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (not expected_md5 or digest(dest, 'md5') == expected_md5):
        return dest
    temp = dest.with_suffix(dest.suffix + '.part')
    log(f'Downloading {dest.name}')
    with requests.get(url, stream=True, timeout=(30, 180)) as response:
        response.raise_for_status()
        if response.status_code != 200:
            raise RuntimeError(f'Expected full response for {dest.name}: {response.status_code}')
        with temp.open('wb') as stream:
            for chunk in response.iter_content(4 * 1024 * 1024):
                stream.write(chunk)
    if expected_md5 and digest(temp, 'md5') != expected_md5:
        raise ValueError(f'Source checksum mismatch: {dest.name}')
    temp.replace(dest)
    return dest


class RemoteZip(io.RawIOBase):
    """Seekable HTTP range access; only one ZIP member is held at a time."""
    def __init__(self, url, size):
        self.url, self.size, self.pos = url, size, 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, offset, whence=0):
        self.pos = offset if whence == 0 else self.pos + offset if whence == 1 else self.size + offset
        if self.pos < 0: raise ValueError('Negative seek')
        return self.pos
    def read(self, count=-1):
        if count == 0 or self.pos >= self.size: return b''
        end = self.size - 1 if count < 0 else min(self.size - 1, self.pos + count - 1)
        start = self.pos
        for attempt in range(4):
            try:
                # Unique query avoids caches serving a previously requested byte range.
                url = self.url + f'?range_start={start}&range_end={end}'
                response = requests.get(url, headers={'Range': f'bytes={start}-{end}'}, timeout=(30, 180))
                response.raise_for_status()
                expected = f'bytes {start}-{end}/{self.size}'
                if response.status_code != 206 or response.headers.get('Content-Range') != expected:
                    raise RuntimeError(f'Invalid byte-range response: {response.status_code}, {response.headers.get("Content-Range")}')
                content = response.content
                if len(content) != end - start + 1: raise ValueError('Truncated range response')
                self.pos = end + 1
                return content
            except (requests.RequestException, ValueError, RuntimeError) as exc:
                if isinstance(exc, requests.HTTPError) and exc.response is not None and exc.response.status_code in (401, 403, 429):
                    # Stop on denied access or throttling; do not work around limits.
                    raise
                if attempt == 3: raise
                time.sleep(2 ** attempt)


def write_manifest(folder, source, extra=None):
    files = []
    for path in sorted(folder.rglob('*.parquet')):
        pf = pq.ParquetFile(path)
        files.append({'path': str(path.relative_to(folder)), 'bytes': path.stat().st_size,
                      'rows': pf.metadata.num_rows, 'columns': pf.schema_arrow.names,
                      'sha256': digest(path)})
    manifest = {'source': source, 'files': files, **(extra or {})}
    (folder / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    log(f'{folder.name}: {len(files)} Parquet files verified')


def record(record_id, folder):
    metadata = get_json(f'https://zenodo.org/api/records/{record_id}')
    folder.mkdir(parents=True, exist_ok=True)
    # Keep citation/licence information and exact upstream file checksums.
    (folder / 'source_record.json').write_text(json.dumps(metadata, indent=2) + '\n')
    if metadata['metadata']['license']['id'] != 'cc-by-4.0':
        raise ValueError('Unexpected source licence; review before redistributing')
    return metadata


def prepare_kit():
    folder = OUT / 'kit_ev'
    metadata = record(17866847, folder)
    selected = {'charging.parquet', 'temperature.parquet', 'ev-charging_lf.parquet'}
    for item in metadata['files']:
        if item['key'] not in selected: continue
        path = download(item['links']['self'], folder / item['key'], item['checksum'].split(':')[1])
        pq.ParquetFile(path)  # Verify the source is a readable Parquet file.
    write_manifest(folder, 'https://zenodo.org/records/17866847', {
        'licence': 'CC-BY-4.0', 'measurement_period': ['2025-10-28', '2025-12-02'],
        'transformation': 'Original source Parquet files, byte-for-byte with verified upstream MD5.',
        'excluded': {'ev-charging_hf.parquet': '22.4 GB high-frequency waveform data excluded by project-ready scope.',
                     'csv_duplicates': 'Equivalent CSV representations omitted.'}})


def prepare_mpv(source):
    folder = OUT / 'mpvbench'
    folder.mkdir(parents=True, exist_ok=True)
    sha = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    converted = []
    for path in sorted((source / 'data').glob('*.csv')):
        table = pacsv.read_csv(path)
        schema = pa.schema([pa.field(f.name, pa.timestamp('ms', tz=f.type.tz)) if pa.types.is_timestamp(f.type) and f.type.unit == 's' else f for f in table.schema])
        table = table.cast(schema)
        # Preserve all measurements, columns and source timestamp semantics.
        dest = folder / (path.stem + '.parquet')
        pq.write_table(table, dest, compression='zstd')
        restored = pq.read_table(dest)
        pd.testing.assert_frame_equal(table.to_pandas(), restored.to_pandas(), check_exact=True)
        converted.append({'name': path.name, 'sha256': digest(path), 'rows': table.num_rows})
    shutil.copyfile(source / 'LICENSE', folder / 'LICENSE')
    shutil.copyfile(source / 'README.md', folder / 'SOURCE_README.md')
    for path in (source / 'data').glob('*metadata.md'):
        shutil.copyfile(path, folder / path.name)
    # Normalise source-document whitespace; pin reference images to the source commit.
    for path in [*folder.glob('*.md'), folder / 'LICENSE']:
        text = path.read_text().replace('(img/', f'(https://raw.githubusercontent.com/KIT-IAI/MPVBench/{sha}/data/img/')
        path.write_text('\n'.join(line.rstrip() for line in text.splitlines()).rstrip() + '\n')
    write_manifest(folder, 'https://github.com/KIT-IAI/MPVBench', {
        'source_commit': sha, 'measurement_period': ['2024-01-01', '2025-12-31'],
        'licence': 'Upstream BSD-2-Clause; original licence and dataset documentation included.',
        'transformation': 'Lossless CSV to Zstandard Parquet; timestamps stored at millisecond precision without timezone relabelling; no resampling.',
        'source_files': converted, 'note': 'Five small PV systems; not campus rooftop measurements.'})


def aggregate_feeder(table):
    frame = table.to_pandas()
    if 'timestamp_UTC' not in frame:
        raise ValueError('Missing documented timestamp_UTC column')
    # The upstream loader explicitly interprets timestamp_UTC strings as UTC.
    stamp = pd.to_datetime(frame.pop('timestamp_UTC'), utc=True)
    feeder = frame.pop('feeder')
    if feeder.nunique() != 1: raise ValueError('Expected exactly one feeder per source file')
    frame = frame.drop(columns=['timestamp_CET_CEST'], errors='ignore')
    frame.index = pd.DatetimeIndex(stamp)
    if not frame.index.is_unique: raise ValueError('Duplicate source timestamps')
    frame = frame.sort_index()
    numeric = frame.select_dtypes(include='number')
    if len(numeric.columns) != len(frame.columns):
        raise ValueError(f'Unreviewed nonnumeric columns: {set(frame.columns) - set(numeric.columns)}')
    result = numeric.resample('15min', closed='left', label='left').mean()
    result['source_rows'] = frame.resample('15min', closed='left', label='left').size()
    counts = numeric.resample('15min', closed='left', label='left').count().add_suffix('__valid_count')
    result = pd.concat([result, counts], axis=1)
    result.insert(0, 'feeder', int(feeder.iloc[0]))
    result.index.name = 'timestamp_utc'
    return pa.Table.from_pandas(result.reset_index(), preserve_index=False)


def process_member(item, member):
    folder = OUT / 'feederbw'
    dest = folder / 'measurements_15min' / Path(member.filename).name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        # Each worker needs its own seek pointer and ZIP handle.
        with zipfile.ZipFile(RemoteZip(item['links']['self'], item['size'])) as archive:
            data = archive.read(member.filename)  # Verifies source-member CRC32.
        table = pq.read_table(pa.BufferReader(data))
        result = aggregate_feeder(table)
        temp = dest.with_suffix('.parquet.part')
        pq.write_table(result, temp, compression='zstd')
        temp.replace(dest)
        log(f'{dest.name}: {table.num_rows:,} -> {result.num_rows:,} rows')
    return {'file': dest.name, 'archive': item['key'],
            'source_member': member.filename, 'crc32': f'{member.CRC:08x}'}


def prepare_feeder():
    folder = OUT / 'feederbw'
    metadata = record(19550073, folder)
    entries = metadata['files']
    meta = next(x for x in entries if x['key'] == 'feeder_metadata.csv')
    path = download(meta['links']['self'], CACHE / meta['key'], meta['checksum'].split(':')[1])
    pq.write_table(pacsv.read_csv(path), folder / 'feeder_metadata.parquet', compression='zstd')
    weather = next(x for x in entries if x['key'] == 'weather_data.parquet')
    download(weather['links']['self'], folder / weather['key'], weather['checksum'].split(':')[1])
    archives = sorted((x for x in entries if x['key'].endswith('.zip')), key=lambda x: x['key'])
    lineage = []
    members = []
    for item in archives:
        with zipfile.ZipFile(RemoteZip(item['links']['self'], item['size'])) as archive:
            members.extend((item, member) for member in archive.infolist() if member.filename.endswith('.parquet'))
    with ThreadPoolExecutor(max_workers=6) as executor:
        futures = [executor.submit(process_member, item, member) for item, member in members]
        for future in as_completed(futures):
            lineage.append(future.result())
    lineage.sort(key=lambda item: item['file'])
    if len(lineage) != 200: raise ValueError(f'Expected 200 feeders, found {len(lineage)}')
    write_manifest(folder, 'https://zenodo.org/records/19550073', {
        'licence': 'CC-BY-4.0', 'measurement_period': ['2023-04-01', '2025-03-31'],
        'transformation': '15-minute UTC means of numeric measurements; source row and per-column valid counts retained. Original metadata converted losslessly to Parquet; weather preserved unchanged.',
        'lineage': lineage,
        'note': 'Measured feeder-level grid data, not individual campus-building load or isolated solar generation.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--datasets', nargs='+', choices=['kit', 'mpv', 'feeder'], default=['kit', 'mpv', 'feeder'])
    parser.add_argument('--mpv-source', type=Path, default=ROOT.parent / 'MPVBench-source')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {'kit': prepare_kit, 'mpv': lambda: prepare_mpv(args.mpv_source), 'feeder': prepare_feeder}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(jobs[name]): name for name in args.datasets}
        for future in as_completed(futures):
            future.result()
            log(f'Complete: {futures[future]}')

if __name__ == '__main__': main()
