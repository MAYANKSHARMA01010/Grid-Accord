import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('rolling',ROOT/'engine/src/grid_accord/simulation/rolling.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class RollingTests(unittest.TestCase):
    def scenario(self):return json.loads((ROOT/'configs/scenarios/shared_network.json').read_text())

    def test_safety_after_forecast_miss(self):
        s=self.scenario();forecast=[60.0]*8+[0.0]*24;actual=[0.0]*32
        for flag in (False,True):
            r=m.control(s,forecast,actual,flag);energy=s['battery']['initial_kwh'];eta=s['battery']['efficiency'];dt=s['interval_hours']
            for t in r['timeline']:
                self.assertLessEqual(t['grid_net_kw'],s['grid_limit_kw']+1e-6)
                self.assertGreaterEqual(t['grid_net_kw'],-s['grid_export_limit_kw']-1e-6)
                energy+=(t['battery_charge_kw']*eta-t['battery_discharge_kw']/eta)*dt
                self.assertAlmostEqual(energy,t['battery_energy_kwh'],places=5)
                self.assertGreaterEqual(energy,s['battery']['reserve_kwh']-1e-6)
                self.assertLessEqual(energy,s['battery']['capacity_kwh']+1e-6)
                self.assertLessEqual(t['battery_charge_kw']*t['battery_discharge_kw'],1e-6)
                demand=sum(b['base_load_kw'] for b in s['buildings'])+sum(t['charging_kw'].values())+t['battery_charge_kw']
                supply=sum(t['pv_kw'].values())-sum(t['curtailment_kw'].values())+t['battery_discharge_kw']+t['grid_net_kw']
                self.assertAlmostEqual(demand,supply,places=5)
                for b in s['buildings']:self.assertLessEqual(abs(t['building_net_kw'][b['id']]),b['connection_kw']+1e-6)
            self.assertAlmostEqual(energy,s['battery']['initial_kwh'],places=5)
            for v,o in zip(s['vehicles'],r['outcomes']):
                delivered=0
                for t in r['timeline']:
                    p=t['charging_kw'][v['id']]
                    self.assertGreaterEqual(p,-1e-6)
                    if not v['arrival_slot']<=t['slot']<v['departure_slot']:self.assertLessEqual(abs(p),1e-6)
                    delivered+=p*dt*v['efficiency']
                self.assertAlmostEqual(delivered,o['delivered_kwh'],places=5)
                self.assertLessEqual(delivered,v['requested_battery_kwh']+1e-6)

    def test_unseen_future_actual_does_not_change_first_action(self):
        s=self.scenario();forecast=[10.0]*32
        a=m.control(s,forecast,[10.0]*32)
        b=m.control(s,forecast,[10.0]+[0.0]*31)
        self.assertEqual(a['timeline'][0],b['timeline'][0])
