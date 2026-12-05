"""Profile the committed measurements and select forecasting candidates by training quality.

Run after validate_datasets.py. This does not clean, impute, or modify measurements.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/datasets'
REPORT = ROOT / 'data/reports'
VALIDATION_START = pd.Timestamp('2024-01-01', tz='UTC')
TEST_START = pd.Timestamp('2024-04-01', tz='UTC')


def feeder_audit():
    rows = []
    for path in sorted((DATA / 'feederbw/measurements_15min').glob('*.parquet')):
        frame = pq.read_table(path, columns=['timestamp_utc', 'active_power_kW',
                                            'active_power_kW__valid_count', 'source_rows']).to_pandas()
        t, power = frame.timestamp_utc, frame.active_power_kW
        valid = np.isfinite(power)
        complete = valid & frame.active_power_kW__valid_count.eq(15) & frame.source_rows.eq(15)
        item = {'feeder': int(path.stem.split('_')[1]), 'rows': len(frame),
                'start_utc': t.iloc[0].isoformat(), 'end_utc': t.iloc[-1].isoformat(),
                'missing_power_rows': int(power.isna().sum()),
                'nonfinite_power_rows': int((~valid).sum()),
                'incomplete_rows': int((~complete).sum()),
                'negative_power_rows': int((power < 0).sum()),
                'min_power_kw': float(power.min()), 'max_power_kw': float(power.max())}
        for name, mask in [('train', t < VALIDATION_START),
                           ('validation', (t >= VALIDATION_START) & (t < TEST_START)),
                           ('test', t >= TEST_START)]:
            item[f'{name}_rows'] = int(mask.sum())
            item[f'{name}_missing_rows'] = int((mask & ~valid).sum())
            item[f'{name}_incomplete_rows'] = int((mask & ~complete).sum())
            item[f'{name}_complete_fraction'] = float(complete[mask].mean())
        rows.append(item)
    result = pd.DataFrame(rows)
    result.to_csv(REPORT / 'feeder_quality.csv', index=False)
    # Holdout observations do not influence this candidate ranking.
    candidates = result.sort_values(['train_missing_rows', 'train_incomplete_rows', 'feeder']).head(3)
    return result, candidates.feeder.astype(int).tolist()


def solar_audit():
    rows = []
    for path in sorted((DATA / 'mpvbench').glob('*.parquet')):
        frame = pq.read_table(path).to_pandas()
        for col in frame.columns.drop('time'):
            values = frame[col]
            rows.append({'table': path.name, 'system': col, 'rows': len(frame),
                         'start_source_time': frame.time.iloc[0].isoformat(),
                         'end_source_time': frame.time.iloc[-1].isoformat(),
                         'timezone': 'unspecified in source CSV',
                         'missing_rows': int(values.isna().sum()),
                         'nonfinite_rows': int((~np.isfinite(values)).sum()),
                         'negative_rows': int((values < 0).sum()),
                         'minimum': float(values.min()), 'maximum': float(values.max()),
                         'unit': 'W' if path.name.startswith('p_') else 'degC (device temperature)'})
    result = pd.DataFrame(rows)
    result.to_csv(REPORT / 'solar_quality.csv', index=False)
    return result


def ev_audit():
    folder = DATA / 'kit_ev'
    overview = pq.read_table(folder / 'charging.parquet').to_pandas()
    stats = {}
    reader = pq.ParquetFile(folder / 'ev-charging_lf.parquet')
    columns = ['charging_uuid', 'timestamp_ns', 'soc_percent', 'p_l1_w', 'p_l2_w', 'p_l3_w']
    for batch in reader.iter_batches(batch_size=262144, columns=columns):
        frame = batch.to_pandas()
        frame['session'] = frame.charging_uuid.astype(str)
        for col in ['soc_percent', 'p_l1_w', 'p_l2_w', 'p_l3_w']:
            frame[col] = frame[col].astype(float)
        frame['total_power_w'] = frame[['p_l1_w', 'p_l2_w', 'p_l3_w']].sum(axis=1, min_count=3)
        for session, group in frame.groupby('session', sort=False):
            current = stats.setdefault(session, {'rows': 0, 'missing_soc_rows': 0,
                         'invalid_soc_rows': 0, 'missing_power_rows': 0, 'negative_power_rows': 0,
                         'start': None, 'end': None, 'soc_min': None, 'soc_max': None,
                         'power_min_w': None, 'power_max_w': None})
            current['rows'] += len(group)
            current['missing_soc_rows'] += int(group.soc_percent.isna().sum())
            current['invalid_soc_rows'] += int((group.soc_percent.notna() & ~group.soc_percent.between(0, 100)).sum())
            current['missing_power_rows'] += int(group.total_power_w.isna().sum())
            current['negative_power_rows'] += int((group.total_power_w < 0).sum())
            bounds = {'start': group.timestamp_ns.min(), 'end': group.timestamp_ns.max(),
                      'soc_min': group.soc_percent.min(), 'soc_max': group.soc_percent.max(),
                      'power_min_w': group.total_power_w.min(), 'power_max_w': group.total_power_w.max()}
            for key, value in bounds.items():
                if pd.isna(value): continue
                fn = min if key in ['start', 'soc_min', 'power_min_w'] else max
                current[key] = value if current[key] is None else fn(current[key], value)
    rows = []
    for _, car in overview.iterrows():
        sid = str(car.charging_uuid)
        s = stats[sid]
        rows.append({'charging_uuid': sid, 'car_brand': car.car_brand, 'car_model': car.car_model,
                     'recorded_date': str(car.date),
                     'source_battery_kwh': float(car.car_battery_size) if pd.notna(car.car_battery_size) else None,
                     **{k: v for k, v in s.items() if k not in ['start', 'end']},
                     'start_source_time': s['start'].isoformat(), 'end_source_time': s['end'].isoformat(),
                     'recording_duration_hours': (s['end'] - s['start']).total_seconds() / 3600,
                     'timezone': 'unspecified in LF Arrow timestamp'})
    result = pd.DataFrame(rows)
    result.to_csv(REPORT / 'ev_session_quality.csv', index=False)
    return result


def render_report(summary, feeders, ev):
    missing_fraction = summary['feeders']['missing_power_rows'] / summary['feeders']['interval_rows']
    incomplete_fraction = summary['feeders']['incomplete_rows'] / summary['feeders']['interval_rows']
    candidate_rows = []
    for fid in summary['feeders']['training_quality_candidates']:
        row = feeders[feeders.feeder.eq(fid)].iloc[0]
        candidate_rows.append(f"| {fid} | {row.train_complete_fraction:.3%} | {row.validation_complete_fraction:.3%} | {row.test_complete_fraction:.3%} |")
    invalid = ev[ev.invalid_soc_rows.gt(0)]
    invalid_names = ', '.join(invalid.car_brand + ' ' + invalid.car_model)
    text = f"""# Dataset audit: first modelling inputs

This report profiles the committed, validated snapshots. No source observations
were changed, imputed or clipped. Machine-readable outputs live in `data/reports`;
`configs/data_selection.json` defines the proposed first forecasting experiments.

## Electricity measurements

- 200 feeders, {summary['feeders']['interval_rows']:,} fifteen-minute intervals.
- {summary['feeders']['missing_power_rows']:,} missing/nonfinite target values ({missing_fraction:.3%}).
- {summary['feeders']['incomplete_rows']:,} bins lack complete finite power coverage ({incomplete_fraction:.3%}).
- {summary['feeders']['negative_power_rows']:,} negative net-power observations. Retain their sign; do not treat net feeder power as isolated building demand.

Initial candidates are ranked using **training coverage only**, not holdout
accuracy or test quality. They are independent feeder examples, not a verified
connected campus. Full per-feeder results are in `data/reports/feeder_quality.csv`.

| Feeder | Complete train bins | Complete validation bins | Complete test bins |
| --- | --- | --- | --- |
{chr(10).join(candidate_rows)}

Train ends before 2024-01-01 UTC, validation covers January-March 2024 UTC,
and the test starts 2024-04-01 UTC through the source end. Calendar boundaries
are explicit UTC boundaries, not a claim that they match source-local midnight.
Exclude incomplete/nonfinite scored targets and report excluded coverage. Fit
preprocessing on training data only; never fill evaluation targets using future
observations. Weather is excluded initially until issue/availability times are
verified. The first comparator should be the same time on the previous day.

## Solar measurements

Four tables contain power/device-temperature measurements for five systems over
2024-2025. No missing or negative power cells were found. Some power observations
exceed the documented 600 W nominal inverter rating (for example, system 1b);
this requires source review before using a hard capacity model. Do not silently
clip the recordings to manufacture consistency.

Use the 15-minute power table for the first model. Train January-September 2024,
validate October-December 2024 and test on 2025, all on the original source clock.
Timestamp timezone is unresolved: standalone forecasting is possible, but a
joint UTC campus replay is not yet justified. Device temperature is not a
substitute for a weather forecast available at decision time.

## EV measurements

- {summary['ev']['session_count']} sessions and {summary['ev']['measurement_rows']:,} low-frequency measurement rows.
- {summary['ev']['sessions_without_battery_capacity']} sessions have no reported battery capacity.
- {summary['ev']['missing_soc_rows']:,} missing SOC readings.
- {summary['ev']['invalid_soc_rows']:,} SOC readings outside 0-100%, in {invalid_names}.
- {summary['ev']['missing_total_power_rows']:,} missing three-phase total-power values.
- {summary['ev']['negative_total_power_rows']:,} negative three-phase power readings; review their meaning and instrumentation offsets, rather than inferring vehicle-to-grid operation.

Mask invalid SOC in derived analysis, retain the source, and do not invent
missing capacities. A reported battery size does not establish usable capacity
for an exact model year/variant. Recording-window duration is not active charging
duration or a 0-100% charging time. LF timestamp timezone is unresolved; do not
merge it directly with UTC ambient-temperature measurements.

Use these measurements for charging-characteristic calibration. They do not
provide a campus fleet census, driver arrival distribution, departure deadlines,
or observed future travel needs. Those require explicit scenario assumptions.

## Decision for the next step

1. Keep electricity and solar forecasting as separate, chronological benchmarks.
2. Define the three-building network, battery, chargers, bookings and base building
   demand as explicit simulation assumptions. None is established by geographic proximity.
3. Do not add measured net feeder power and separate PV/EV components together:
   the net measurement already includes connected generation and loads.
4. Resolve timestamp conventions before a cross-source replay; keep source-clock
   experiments distinct from any synthetic common-clock simulation.
5. Build an independent-operation baseline before optimising coordination, using
   the same electrical assets and comparable initial/final battery energy.

No forecast accuracy, operating-cost savings or deployment readiness is claimed
by this audit. The software is not an operational campus installation.
"""
    (ROOT / 'docs/data-audit.md').write_text(text)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    feeders, selected = feeder_audit()
    solar = solar_audit()
    ev = ev_audit()
    summary = {'source_manifest_sha256': {
        name: hashlib.sha256((DATA / name / 'manifest.json').read_bytes()).hexdigest()
        for name in ['feederbw', 'mpvbench', 'kit_ev']},
        'feeders': {'count': len(feeders), 'interval_rows': int(feeders.rows.sum()),
                    'missing_power_rows': int(feeders.missing_power_rows.sum()),
                    'incomplete_rows': int(feeders.incomplete_rows.sum()),
                    'negative_power_rows': int(feeders.negative_power_rows.sum()),
                    'training_quality_candidates': selected,
                    'selection_rule': 'Lowest training missing/nonfinite rows, then incomplete training bins, then feeder ID. Holdout excluded from ranking.'},
        'solar': {'table_count': int(solar.table.nunique()), 'system_count': int(solar.system.nunique()),
                  'missing_cells': int(solar.missing_rows.sum()),
                  'negative_power_cells': int(solar[solar.unit.eq('W')].negative_rows.sum()),
                  'timezone_alignment': 'unresolved; keep source-native clock for standalone forecasting'},
        'ev': {'session_count': len(ev), 'measurement_rows': int(ev.rows.sum()),
               'sessions_without_battery_capacity': int(ev.source_battery_kwh.isna().sum()),
               'missing_soc_rows': int(ev.missing_soc_rows.sum()),
               'invalid_soc_rows': int(ev.invalid_soc_rows.sum()),
               'missing_total_power_rows': int(ev.missing_power_rows.sum()),
               'negative_total_power_rows': int(ev.negative_power_rows.sum()),
               'duration_definition': 'Elapsed recording window, not necessarily active charging or a 0-100% charge.',
               'timezone_alignment': 'LF timezone unresolved; do not merge directly with UTC-aware ambient temperature'},
        'splits_utc': {'train_end_exclusive': VALIDATION_START.isoformat(),
                       'validation_end_exclusive': TEST_START.isoformat(),
                       'test': '2024-04-01 through end of recorded data'},
        'limitations': ['Independent locations; no verified physical campus connections.',
                       'Feeder power already includes connected generation/loads; not standalone building demand.',
                       'Bookings, deadlines, network, storage and rooftop scaling remain explicit simulation assumptions.',
                       'No forecasting skill or scheduling savings have been evaluated by this audit.']}
    (REPORT / 'quality_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    selection = {
        'purpose': 'Initial standalone forecasting experiments; not three physically connected buildings',
        'feeder_ids': selected,
        'feeder_target': 'active_power_kW (net power; retain signed observations)',
        'feeder_quality_policy': 'Exclude nonfinite targets and bins without 15 valid source readings from scored targets. Do not fill holdout targets.',
        'feeder_splits_utc': summary['splits_utc'],
        'feeder_predictors': 'Historical observations and calendar only initially; weather availability must be reviewed before inclusion.',
        'solar_table': 'mpvbench/p_watt_15min.parquet',
        'solar_systems': ['1a', '1b', '2a', '2b', '1c'],
        'solar_splits_source_clock': {'train': '2024-01-01 through 2024-09-30',
                                      'validation': '2024-10-01 through 2024-12-31',
                                      'test': '2025-01-01 through 2025-12-31'},
        'solar_timezone': 'Unresolved; standalone forecasting only until documented alignment is established.',
        'ev_role': 'Charging-characteristic calibration only; not driver-arrival or departure prediction.',
        'ev_quality_policy': 'Treat SOC outside 0-100 as invalid, preserve raw observations, do not invent missing battery capacities; verify usable capacity and variant separately.',
        'cross_dataset_join': 'Disabled: different sites, date ranges and timestamp conventions.',
        'baseline': 'Same time yesterday, evaluated only where prior inputs and scored targets are valid.',
        'performance_claims': 'None yet; audit does not establish forecast accuracy or charging savings.'}
    (ROOT / 'configs/data_selection.json').write_text(json.dumps(selection, indent=2) + '\n')
    render_report(summary, feeders, ev)
    print(json.dumps(summary, indent=2), flush=True)

if __name__ == '__main__': main()
