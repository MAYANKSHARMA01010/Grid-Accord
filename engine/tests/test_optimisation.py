import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('runner',ROOT/'scripts/run_optimisation.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)

class OptimisationTests(unittest.TestCase):
    def test_stress_cases_physics_and_service(self):
        for name,s in runner.scenarios():
            with self.subTest(name=name):
                r=runner.solver.optimise(s); energy=s['battery']['initial_kwh']; dt=s['interval_hours']; eta=s['battery']['efficiency']
                vehicles={v['id']:v for v in s['vehicles']}
                for row in r['timeline']:
                    self.assertLessEqual(row['grid_net_kw'],s['grid_limit_kw']+1e-6)
                    self.assertGreaterEqual(row['grid_net_kw'],-s['grid_export_limit_kw']-1e-6)
                    energy+=(row['battery_charge_kw']*eta-row['battery_discharge_kw']/eta)*dt
                    self.assertAlmostEqual(energy,row['battery_energy_kwh'],places=5)
                    self.assertGreaterEqual(energy,s['battery']['reserve_kwh']-1e-6)
                    self.assertLessEqual(energy,s['battery']['capacity_kwh']+1e-6)
                    self.assertLessEqual(row['battery_charge_kw']*row['battery_discharge_kw'],1e-6)
                    demand=sum(b['base_load_kw'] for b in s['buildings'])+sum(row['charging_kw'].values())+row['battery_charge_kw']
                    supply=sum(b['pv_kw'][row['slot']] for b in s['buildings'])-sum(row['curtailment_kw'].values())+row['battery_discharge_kw']+row['grid_net_kw']
                    self.assertAlmostEqual(demand,supply,places=5)
                    for b in s['buildings']:
                        self.assertLessEqual(abs(row['building_net_kw'][b['id']]),b['connection_kw']+1e-6)
                        active=[v for v in s['vehicles'] if v['building']==b['id'] and row['charging_kw'][v['id']]>1e-6]
                        self.assertLessEqual(len(active),b['chargers'])
                        self.assertTrue(-1e-6 <= row['curtailment_kw'][b['id']] <= b['pv_kw'][row['slot']]+1e-6)
                    for key,power in row['charging_kw'].items():
                        v=vehicles[key]
                        self.assertGreaterEqual(power,-1e-6)
                        self.assertLessEqual(power,v['max_ac_kw']+1e-6)
                        if not v['arrival_slot']<=row['slot']<v['departure_slot']:self.assertLessEqual(abs(power),1e-6)
                self.assertAlmostEqual(energy,s['battery']['initial_kwh'],places=5)
                for v,o in zip(s['vehicles'],r['outcomes']):
                    actual=sum(t['charging_kw'][v['id']]*dt*v['efficiency'] for t in r['timeline'])
                    self.assertAlmostEqual(actual,o['delivered_kwh'],places=5)
                    self.assertLessEqual(actual,v['requested_battery_kwh']+1e-6)
                for flag in (False,True):
                    baseline=runner.heuristic.simulate(s,flag)
                    if abs(baseline['final_battery_kwh']-energy)<1e-6:
                        self.assertLessEqual(r['unmet_kwh'],sum(o['unmet_kwh'] for o in baseline['outcomes'])+1e-5)

    def test_impossible_base_load_fails(self):
        _,s=next(runner.scenarios())
        for b in s['buildings']:b['base_load_kw']=1000
        with self.assertRaises(ValueError):runner.solver.optimise(s)
