"""Local engine adapters and bounded in-memory run storage."""
import importlib.util
import json
from pathlib import Path
from threading import Lock
from uuid import uuid4
from collections import OrderedDict
from backend.app.schemas.simulation import Scenario

ROOT=Path(__file__).resolve().parents[3]
SCENARIOS={'shared_network':'shared_network.json','three_buildings':'three_buildings.json'}
REPORTS={'audit':'data/reports/quality_summary.json','baseline':'data/reports/independent_baseline.json','shared_network':'data/reports/shared_network_comparison.json','optimisation':'data/reports/optimisation_comparison.json','forecasting':'data/reports/forecasting_benchmark.json','rolling':'data/reports/rolling_control.json'}

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
ENGINES={'baseline':load('baseline','engine/src/grid_accord/simulation/baseline.py'),
         'shared':load('shared','engine/src/grid_accord/simulation/shared_network.py'),
         'optimised':load('scheduler','engine/src/grid_accord/optimization/scheduler.py'),
         'rolling':load('rolling','engine/src/grid_accord/simulation/rolling.py')}

class BusyError(Exception):pass

class RunService:
    def __init__(self):self.execution=Lock();self.storage_lock=Lock();self.runs=OrderedDict()
    def run(self,request):
        if not self.execution.acquire(blocking=False):raise BusyError('Another simulation is running')
        try:
            scenario=request.scenario.model_dump() if request.scenario else json.loads((ROOT/'configs/scenarios'/SCENARIOS[request.scenario_id]).read_text())
            if request.policy!='baseline':scenario=Scenario.model_validate(scenario).model_dump()
            if request.policy in ('rolling','fixed'):
                if len(request.forecast_pv_kw)!=scenario['intervals'] or len(request.actual_pv_kw)!=scenario['intervals']:raise ValueError('PV arrays must match horizon')
                # Current rolling adapter models generation only at the battery building.
                if any(any(b['pv_kw']) for b in scenario['buildings'] if b['id']!=scenario['battery']['building']):raise ValueError('Rolling adapter supports PV only at battery building')
                result=ENGINES['rolling'].control(scenario,request.forecast_pv_kw,request.actual_pv_kw,request.policy=='rolling')
            elif request.policy=='baseline':result=ENGINES['baseline'].simulate(scenario)
            elif request.policy=='optimised':result=ENGINES['optimised'].optimise(scenario)
            else:result=ENGINES['shared'].simulate(scenario,request.policy=='coordinated')
            record={'id':str(uuid4()),'policy':request.policy,'scenario':scenario,
                    'forecast_pv_kw':request.forecast_pv_kw,'actual_pv_kw':request.actual_pv_kw,
                    'warnings':['Synthetic network; not field-validated.', 'Lossless branch-capacity model; no voltage or protection guarantees.'], 'result':result}
            if request.policy=='optimised':record['warnings'].append('Perfect-information benchmark, not forecast-driven performance.')
            if request.policy in ('rolling','fixed'):record['warnings'].append('Execution assumes ideal interval-average PV feedback; solar clock alignment unresolved.')
            with self.storage_lock:
                self.runs[record['id']]=record
                while len(self.runs)>20:self.runs.popitem(last=False)
            return record
        finally:self.execution.release()
    def get(self,run_id):
        with self.storage_lock:return self.runs.get(run_id)
