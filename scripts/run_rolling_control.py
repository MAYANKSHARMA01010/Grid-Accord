"""Use predeclared 2025 dates and validation-selected solar models in a synthetic campus."""
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
f=load('forecast','engine/src/grid_accord/forecasting/day_ahead.py');controller=load('rolling','engine/src/grid_accord/simulation/rolling.py')

def run():
    y=pq.read_table(ROOT/'data/datasets/mpvbench/p_watt_15min.parquet').to_pandas().set_index('time')['1a']
    x=f.features(y).to_numpy();values=y.to_numpy();valid=np.isfinite(x).all(axis=1)&np.isfinite(values)
    train=valid&(y.index<'2024-10-01');validation=valid&(y.index>='2024-10-01')&(y.index<'2025-01-01')
    candidates=[(f.metrics(values[validation],x[validation,0])['mae'],'yesterday',None)]
    for alpha in (0.1,1.0,10.0,100.0):
        model=f.fit(x[train],values[train],alpha)
        candidates.append((f.metrics(values[validation],np.maximum(0,f.predict(model,x[validation])))['mae'],'ridge',alpha))
    score,choice,alpha=min(candidates,key=lambda v:v[0]);model=f.fit(x[train|validation],values[train|validation],alpha) if choice=='ridge' else None
    dates=['2025-01-15','2025-04-15','2025-07-15','2025-10-15']
    report={'kind':'Synthetic campus with scaled measured solar shapes; not a measured Garching replay',
            'model_selected_on_2024_validation':choice,'alpha':alpha,'validation_mae_w':score,
            'dates_declared_before_evaluation':dates,'scale':'source watts / assumed 600 W reference * assumed 60 kW installation; not a verified rooftop model',
            'feedback':'Ideal interval-average PV feedback used by execution safety layer; ignores sensor latency and intra-interval variability',
            'limitations':['No cross-source clock joins: solar source-native hours mapped to a synthetic scenario clock.', 'Fixed base demand and known bookings; no demand forecast or surprise arrivals.', 'Only four dates, not a representative annual control evaluation.', 'Future forecast arrays are frozen at source-clock midnight; no oracle future PV is used by the planner.'], 'cases':{}}
    s=json.loads((ROOT/'configs/scenarios/shared_network.json').read_text())
    for day in dates:
        start=pd.Timestamp(day)+pd.Timedelta(hours=8);idx=y.index.get_indexer(pd.date_range(start,periods=s['intervals'],freq='15min'))
        observed=values[idx]/600*60
        forecast=(x[idx,0] if choice=='yesterday' else np.maximum(0,f.predict(model,x[idx])))/600*60
        results={}
        for rolling in (False,True):
            r=controller.control(s,forecast.tolist(),observed.tolist(),rolling)
            results[r['policy']]={k:v for k,v in r.items() if k!='timeline'}
        report['cases'][day]={'actual_pv_kw':observed.tolist(),'forecast_pv_kw':forecast.tolist(),'results':results}
        print(day,results,flush=True)
    (ROOT/'data/reports/rolling_control.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':run()
