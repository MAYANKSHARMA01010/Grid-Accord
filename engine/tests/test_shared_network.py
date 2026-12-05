import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('shared', ROOT / 'engine/src/grid_accord/simulation/shared_network.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class SharedTests(unittest.TestCase):
    def test_balance_limits_and_equal_terminal_energy(self):
        s = json.loads((ROOT / 'configs/scenarios/shared_network.json').read_text())
        vehicles = {v['id']: v for v in s['vehicles']}
        terminal = []
        for mode in (False, True):
            r = module.simulate(s, mode)
            energy = s['battery']['initial_kwh']; dt = s['interval_hours']; eta = s['battery']['efficiency']
            for t in r['timeline']:
                demand = sum(b['base_load_kw'] for b in s['buildings']) + sum(t['charging_kw'].values()) + t['battery_charge_kw']
                supply = sum(t['pv_kw'].values()) - sum(t['curtailment_kw'].values()) + t['battery_discharge_kw'] + t['grid_net_kw']
                self.assertAlmostEqual(demand, supply)
                energy += (t['battery_charge_kw'] * eta - t['battery_discharge_kw'] / eta) * dt
                self.assertAlmostEqual(energy, t['battery_energy_kwh'])
                self.assertGreaterEqual(energy, s['battery']['reserve_kwh'] - 1e-8)
                self.assertLessEqual(energy, s['battery']['capacity_kwh'] + 1e-8)
                self.assertEqual(t['battery_charge_kw'] * t['battery_discharge_kw'], 0)
                self.assertLessEqual(t['grid_net_kw'], s['grid_limit_kw'] + 1e-8)
                self.assertGreaterEqual(t['grid_net_kw'], -s['grid_export_limit_kw'] - 1e-8)
                for key, power in t['charging_kw'].items():
                    v = vehicles[key]
                    self.assertTrue(v['arrival_slot'] <= t['slot'] < v['departure_slot'])
                    self.assertLessEqual(power, v['max_ac_kw'] + 1e-8)
                for b in s['buildings']:
                    self.assertLessEqual(abs(t['building_net_kw'][b['id']]), b['connection_kw'] + 1e-8)
                    self.assertLessEqual(sum(vehicles[k]['building'] == b['id'] for k in t['charging_kw']), b['chargers'])
            terminal.append(energy)
        self.assertAlmostEqual(terminal[0], terminal[1])
