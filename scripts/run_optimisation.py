"""Run predeclared synthetic stress cases; no measured or forecast results."""
import copy
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
solver=load('scheduler','engine/src/grid_accord/optimization/scheduler.py')
heuristic=load('shared','engine/src/grid_accord/simulation/shared_network.py')

def scenarios():
    base=json.loads((ROOT/'configs/scenarios/shared_network.json').read_text())
    yield 'reference',base
    early=copy.deepcopy(base);early['vehicles'][2]['departure_slot']=8
    yield 'early_departure',early
    low=copy.deepcopy(base)
    for b in low['buildings']:b['pv_kw']=[x*0.2 for x in b['pv_kw']]
    yield 'low_solar',low
    overload=copy.deepcopy(base)
    for v in overload['vehicles']:v['requested_battery_kwh']=60
    yield 'high_energy_requests',overload

def run():
    report={}
    for name,s in scenarios():
        results={}
        for policy,flag in [('independent',False),('coordinated_heuristic',True)]:
            r=heuristic.simulate(s,flag)
            results[policy]={k:v for k,v in r.items() if k!='timeline'}
        optimal=solver.optimise(s)
        results['optimiser']={k:v for k,v in optimal.items() if k!='timeline'}
        results['terminal_energy_comparable']=all(abs(r['final_battery_kwh']-s['battery']['initial_kwh'])<1e-6 for r in results.values() if isinstance(r,dict))
        report[name]={'scenario':s,'results':results}
        print(name,[(k,v.get('vehicles_ready'),round(v.get('grid_import_kwh',0),3)) for k,v in results.items() if isinstance(v,dict)],flush=True)
    (ROOT/'data/reports/optimisation_comparison.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':run()
