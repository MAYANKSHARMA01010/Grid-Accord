"""Evaluate real-data day-ahead forecasts without joining independent measurement sites."""
import hashlib
import importlib.util
import json
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('day_ahead',ROOT/'engine/src/grid_accord/forecasting/day_ahead.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def run():
    config=json.loads((ROOT/'configs/data_selection.json').read_text())
    output=ROOT/'data/processed/forecasting';output.mkdir(parents=True,exist_ok=True)
    report={'protocol':'Daily midnight issue; 96 interval-average targets; lagged day/week inputs; no future weather. Zero reporting latency assumed.',
            'model':'Standardised ridge regression; alpha chosen on validation MAE; refit before fixed test period; coefficients frozen throughout test.',
            'limitations':['Retrospective benchmark, not live deployment or controller results.',
                           'Solar source clock timezone unresolved; not joined to UTC feeder data.',
                           'Lagged interval ending at midnight is assumed immediately available.',
                           'Identical finite-target/input scoring mask for every comparator. No holdout imputation.'],
            'selection_sha256':hashlib.sha256((ROOT/'configs/data_selection.json').read_bytes()).hexdigest(),'series':{}}
    examples=[]
    def evaluate(name,series,val,test,unit,positive=False):
        summary,pred=module.benchmark(series,pd.Timestamp(val,tz=series.index.tz),pd.Timestamp(test,tz=series.index.tz),positive)
        summary['unit']=unit;summary['clock']=str(series.index.tz) if series.index.tz else 'unresolved source-native clock'
        report['series'][name]=summary
        pred.index.name='target_time';pred.to_parquet(output/f'{name}.parquet',compression='zstd')
        sample=pd.concat([pred.head(96),pred.tail(96)]).reset_index();sample.insert(0,'series',name);examples.append(sample)
        print(name,summary['metrics'],flush=True)
    for fid in config['feeder_ids']:
        f=pq.read_table(ROOT/f'data/datasets/feederbw/measurements_15min/feeder_{fid:03d}.parquet').to_pandas().set_index('timestamp_utc')
        y=f.active_power_kW.where(f.active_power_kW__valid_count.eq(15)&f.source_rows.eq(15))
        evaluate(f'feeder_{fid:03d}',y,'2024-01-01','2024-04-01','kW')
    solar=pq.read_table(ROOT/'data/datasets'/config['solar_table']).to_pandas().set_index('time')
    for col in config['solar_systems']:
        evaluate(f'solar_{col}',solar[col],'2024-10-01','2025-01-01','W',True)
    (ROOT/'data/reports/forecasting_benchmark.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    pd.concat(examples,ignore_index=True).to_csv(ROOT/'data/reports/forecast_examples.csv',index=False)

if __name__=='__main__':run()
