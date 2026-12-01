"""Validate committed dataset hashes, completeness, timestamps and EV relations."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2] / 'data/datasets'


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''): h.update(chunk)
    return h.hexdigest()


def validate_manifest(name):
    folder = ROOT / name
    manifest = json.loads((folder / 'manifest.json').read_text())
    declared = {x['path'] for x in manifest['files']}
    actual = {str(x.relative_to(folder)) for x in folder.rglob('*.parquet')}
    if declared != actual: raise ValueError(f'{name}: files differ from manifest')
    rows = 0
    for entry in manifest['files']:
        path = folder / entry['path']
        pf = pq.ParquetFile(path)
        if path.stat().st_size != entry['bytes'] or sha256(path) != entry['sha256']:
            raise ValueError(f'Checksum/size mismatch: {path}')
        if pf.metadata.num_rows != entry['rows'] or pf.schema_arrow.names != entry['columns']:
            raise ValueError(f'Schema/count mismatch: {path}')
        rows += entry['rows']
    return {'files': len(actual), 'rows_across_tables': rows,
            'bytes': sum(x['bytes'] for x in manifest['files'])}


def validate_mpv():
    folder = ROOT / 'mpvbench'
    expected = {'p_watt_5min.parquet': 210528, 'p_watt_15min.parquet': 70176,
                't_celsius_5min.parquet': 210528, 't_celsius_15min.parquet': 70176}
    for name, rows in expected.items():
        table = pq.read_table(folder / name)
        if table.num_rows != rows or table.column_names != ['time', '1a', '1b', '2a', '2b', '1c']:
            raise ValueError(f'MPV source coverage/schema mismatch: {name}')
        times = table['time'].to_pandas()
        delta = pd.Timedelta(minutes=5 if '5min' in name and '15min' not in name else 15)
        if not times.is_unique or not times.is_monotonic_increasing or not times.diff().iloc[1:].eq(delta).all():
            raise ValueError(f'MPV timestamps invalid: {name}')
        if times.iloc[0] != pd.Timestamp('2024-01-01') or times.iloc[-1] >= pd.Timestamp('2026-01-01'):
            raise ValueError(f'MPV date range invalid: {name}')


def validate_kit():
    folder = ROOT / 'kit_ev'
    overview = pq.read_table(folder / 'charging.parquet')
    ids = set(overview['charging_uuid'].combine_chunks().storage.to_pylist())
    if overview.num_rows != 18 or len(ids) != 18: raise ValueError('Expected 18 charging sessions')
    measurements = pq.ParquetFile(folder / 'ev-charging_lf.parquet')
    if measurements.metadata.num_rows != 24474687: raise ValueError('KIT LF measurement count mismatch')
    observed = set()
    for batch in measurements.iter_batches(batch_size=262144, columns=['charging_uuid']):
        observed.update(pc.unique(batch.column(0).storage).to_pylist())
    if observed != ids: raise ValueError('KIT measurements do not match the session overview')
    if pq.ParquetFile(folder / 'temperature.parquet').metadata.num_rows != 54722:
        raise ValueError('KIT temperature count mismatch')


def validate_feeder():
    folder = ROOT / 'feederbw'
    paths = sorted((folder / 'measurements_15min').glob('*.parquet'))
    if len(paths) != 200: raise ValueError(f'Expected 200 feeders, got {len(paths)}')
    for fid, path in enumerate(paths, 1):
        if path.name != f'feeder_{fid:03d}.parquet': raise ValueError(f'Unexpected feeder file: {path}')
        frame = pq.read_table(path).to_pandas()
        times = frame['timestamp_utc']
        if str(times.dt.tz) != 'UTC' or not times.is_unique or not times.is_monotonic_increasing:
            raise ValueError(f'Invalid UTC timestamp sequence: {path}')
        if not times.diff().iloc[1:].eq(pd.Timedelta(minutes=15)).all():
            raise ValueError(f'Invalid 15-minute cadence: {path}')
        if not frame.feeder.eq(fid).all(): raise ValueError(f'Wrong feeder identifier: {path}')
        counts = frame['source_rows']
        if not counts.between(0, 15).all(): raise ValueError(f'Invalid source bin counts: {path}')
        for col in [c for c in frame if c.endswith('__valid_count')]:
            valid = frame[col]
            measurement = col.removesuffix('__valid_count')
            if not ((valid >= 0) & (valid <= counts)).all(): raise ValueError(f'Invalid coverage count: {path}/{col}')
            if not frame.loc[valid == 0, measurement].isna().all():
                raise ValueError(f'Missing observations incorrectly filled: {path}/{measurement}')
    lineage = json.loads((folder / 'manifest.json').read_text())['lineage']
    if len(lineage) != 200 or len({x['file'] for x in lineage}) != 200:
        raise ValueError('Feeder source lineage incomplete')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--datasets', nargs='+', choices=['kit_ev', 'mpvbench', 'feederbw'],
                        default=['kit_ev', 'mpvbench', 'feederbw'])
    args = parser.parse_args()
    checks = {'kit_ev': validate_kit, 'mpvbench': validate_mpv, 'feederbw': validate_feeder}
    report = {}
    for name in args.datasets:
        report[name] = validate_manifest(name)
        checks[name]()
        report[name]['validation'] = 'passed'
        print(name, report[name], flush=True)
    if set(args.datasets) == set(checks):
        (ROOT / 'validation_report.json').write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__': main()
