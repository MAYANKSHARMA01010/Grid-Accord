"""Synthetic first-come charging under fixed building import budgets.

Run: python engine/src/grid_accord/simulation/baseline.py
No solar, storage, transfers, forecasts or tariff savings are claimed yet.
"""
import json
from pathlib import Path


def simulate(scenario):
    dt = scenario['interval_hours']
    slots = scenario['intervals']
    buildings = scenario['buildings']
    vehicles = scenario['vehicles']
    if dt <= 0 or slots <= 0:
        raise ValueError('Positive simulation duration required')
    if len({b['id'] for b in buildings}) != len(buildings) or len({v['id'] for v in vehicles}) != len(vehicles):
        raise ValueError('Identifiers must be unique')
    ids = {b['id'] for b in buildings}
    for b in buildings:
        if not 0 <= b['base_load_kw'] <= b['import_budget_kw'] or b['charger_kw'] <= 0 or b['chargers'] < 1:
            raise ValueError('Invalid building limits')
    if sum(b['import_budget_kw'] for b in buildings) > scenario['grid_limit_kw']:
        raise ValueError('Building budgets exceed shared supply')
    for v in vehicles:
        if v['building'] not in ids or not 0 <= v['arrival_slot'] < v['departure_slot'] <= slots:
            raise ValueError('Invalid booking window or building')
        if not 0 < v['efficiency'] <= 1 or v['max_ac_kw'] <= 0 or v['requested_battery_kwh'] < 0:
            raise ValueError('Invalid vehicle parameters')
    delivered = {v['id']: 0.0 for v in vehicles}
    timeline = []
    for slot in range(slots):
        allocations = {}
        imports = {}
        for b in buildings:
            available = b['import_budget_kw'] - b['base_load_kw']
            queue = sorted((v for v in vehicles if v['building'] == b['id']
                            and v['arrival_slot'] <= slot < v['departure_slot']
                            and delivered[v['id']] < v['requested_battery_kwh'] - 1e-9),
                           key=lambda v: (v['arrival_slot'], v['id']))
            for v in queue[:b['chargers']]:
                remaining = v['requested_battery_kwh'] - delivered[v['id']]
                power = min(available, b['charger_kw'], v['max_ac_kw'], remaining / (dt * v['efficiency']))
                allocations[v['id']] = power
                delivered[v['id']] += power * dt * v['efficiency']
                available -= power
            imports[b['id']] = b['import_budget_kw'] - available
        timeline.append({'slot': slot, 'charging_kw': allocations, 'building_import_kw': imports,
                         'grid_import_kw': sum(imports.values())})
    outcomes = [{'vehicle': v['id'], 'requested_battery_kwh': v['requested_battery_kwh'],
                 'delivered_battery_kwh': delivered[v['id']],
                 'unmet_battery_kwh': max(0, v['requested_battery_kwh'] - delivered[v['id']])} for v in vehicles]
    return {'scenario': scenario['name'], 'data_kind': scenario['data_kind'],
            'policy': 'First come, vehicle ID breaks ties; fixed building budgets; slots cannot be subdivided.',
            'vehicles_ready': sum(o['unmet_battery_kwh'] < 1e-8 for o in outcomes),
            'vehicle_count': len(vehicles), 'grid_energy_kwh': sum(t['grid_import_kw'] * dt for t in timeline),
            'peak_grid_kw': max(t['grid_import_kw'] for t in timeline),
            'outcomes': outcomes, 'timeline': timeline}


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[4]
    scenario = json.loads((root / 'configs/scenarios/three_buildings.json').read_text())
    result = simulate(scenario)
    output = root / 'data/reports/independent_baseline.json'
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'timeline'}, indent=2))
