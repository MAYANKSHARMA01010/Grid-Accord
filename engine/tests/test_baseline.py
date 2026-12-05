import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('baseline', ROOT / 'engine/src/grid_accord/simulation/baseline.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.scenario = json.loads((ROOT / 'configs/scenarios/three_buildings.json').read_text())

    def test_physical_accounting_and_deadlines(self):
        s = self.scenario
        r = module.simulate(s)
        vehicles = {v['id']: v for v in s['vehicles']}
        delivered = dict.fromkeys(vehicles, 0.0)
        for row in r['timeline']:
            self.assertLessEqual(row['grid_import_kw'], s['grid_limit_kw'] + 1e-9)
            for b in s['buildings']:
                powers = {key: power for key, power in row['charging_kw'].items() if vehicles[key]['building'] == b['id']}
                self.assertLessEqual(len(powers), b['chargers'])
                self.assertAlmostEqual(row['building_import_kw'][b['id']], b['base_load_kw'] + sum(powers.values()))
                self.assertLessEqual(row['building_import_kw'][b['id']], b['import_budget_kw'] + 1e-9)
                for key, power in powers.items():
                    v = vehicles[key]
                    self.assertTrue(v['arrival_slot'] <= row['slot'] < v['departure_slot'])
                    self.assertGreaterEqual(power, 0)
                    self.assertLessEqual(power, min(b['charger_kw'], v['max_ac_kw']) + 1e-9)
                    delivered[key] += power * s['interval_hours'] * v['efficiency']
        for outcome in r['outcomes']:
            self.assertAlmostEqual(outcome['delivered_battery_kwh'], delivered[outcome['vehicle']])
            self.assertLessEqual(outcome['delivered_battery_kwh'], outcome['requested_battery_kwh'] + 1e-9)
        ev_grid_energy = sum(sum(row['charging_kw'].values()) * s['interval_hours'] for row in r['timeline'])
        base_energy = sum(b['base_load_kw'] for b in s['buildings']) * s['intervals'] * s['interval_hours']
        self.assertAlmostEqual(r['grid_energy_kwh'], base_energy + ev_grid_energy)

    def test_short_window_reports_shortfall(self):
        self.scenario['vehicles'][0]['departure_slot'] = 1
        result = module.simulate(self.scenario)
        outcome = result['outcomes'][0]
        self.assertGreater(outcome['unmet_battery_kwh'], 0)
        self.assertLessEqual(outcome['delivered_battery_kwh'], 11 * 0.25 * 0.9)

    def test_reject_excess_supply_budgets(self):
        self.scenario['grid_limit_kw'] = 59
        with self.assertRaises(ValueError): module.simulate(self.scenario)

    def test_reject_impossible_booking(self):
        self.scenario['vehicles'][0]['arrival_slot'] = 16
        with self.assertRaises(ValueError): module.simulate(self.scenario)


if __name__ == '__main__': unittest.main()
