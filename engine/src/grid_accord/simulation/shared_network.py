"""Deterministic shared-bus planning model; all inputs are synthetic assumptions."""
import copy
import json
from pathlib import Path


def simulate(s, coordinated=False):
    dt = s['interval_hours']
    buildings = {b['id']: b for b in s['buildings']}
    battery = s['battery']
    energy = battery['initial_kwh']
    if not 0 <= battery['reserve_kwh'] <= energy <= battery['capacity_kwh']:
        raise ValueError('Invalid battery energy bounds')
    if battery['building'] not in buildings or not 0 < battery['efficiency'] <= 1:
        raise ValueError('Invalid battery connection/efficiency')
    delivered = {v['id']: 0.0 for v in s['vehicles']}
    timeline = []
    for slot in range(s['intervals']):
        pv = {key: b['pv_kw'][slot] for key, b in buildings.items()}
        net = {key: b['base_load_kw'] - pv[key] for key, b in buildings.items()}
        bid = battery['building']
        discharge = min(max(0, net[bid] if not coordinated else sum(net.values())),
                        battery['power_kw'], max(0, energy - battery['reserve_kwh']) * battery['efficiency'] / dt)
        energy -= discharge * dt / battery['efficiency']
        net[bid] -= discharge
        allocations = {}
        occupied = dict.fromkeys(buildings, 0)
        eligible = [v for v in s['vehicles'] if v['arrival_slot'] <= slot < v['departure_slot']
                    and delivered[v['id']] < v['requested_battery_kwh'] - 1e-9]
        eligible.sort(key=lambda v: (v['departure_slot'] if coordinated else v['arrival_slot'], v['id']))
        for v in eligible:
            key = v['building']; b = buildings[key]
            if occupied[key] >= b['chargers']: continue
            limit = b['connection_kw'] if coordinated else min(b['connection_kw'], b['import_budget_kw'])
            power = max(0, min(v['max_ac_kw'], b['charger_kw'],
                         (v['requested_battery_kwh'] - delivered[v['id']]) / (dt * v['efficiency']),
                         limit - net[key], s['grid_limit_kw'] - sum(net.values())))
            if power <= 1e-9: continue
            occupied[key] += 1
            allocations[v['id']] = power
            net[key] += power
            delivered[v['id']] += power * dt * v['efficiency']
        # Store only remaining local surplus. Never charge and discharge together.
        charge = 0.0
        if discharge == 0:
            charge = min(max(0, -net[bid]), battery['power_kw'],
                         (battery['capacity_kwh'] - energy) / (dt * battery['efficiency']))
            energy += charge * dt * battery['efficiency']
            net[bid] += charge
        curtailment = {}
        for key, b in buildings.items():
            curtailment[key] = max(0, -net[key] - b['connection_kw'])
            net[key] += curtailment[key]
        excess_export = max(0, -sum(net.values()) - s['grid_export_limit_kw'])
        for key in buildings:
            cut = min(excess_export, max(0, -net[key]))
            net[key] += cut; curtailment[key] += cut; excess_export -= cut
        for key, b in buildings.items():
            if abs(net[key]) > b['connection_kw'] + 1e-8:
                raise ValueError('Branch capacity exceeded')
        if sum(net.values()) > s['grid_limit_kw'] + 1e-8:
            raise ValueError('Grid capacity exceeded')
        timeline.append({'slot': slot, 'charging_kw': allocations, 'building_net_kw': net,
                         'pv_kw': pv, 'curtailment_kw': curtailment,
                         'battery_charge_kw': charge, 'battery_discharge_kw': discharge,
                         'battery_energy_kwh': energy, 'grid_net_kw': sum(net.values())})
    outcomes = [{'vehicle': v['id'], 'delivered_kwh': delivered[v['id']],
                 'unmet_kwh': max(0, v['requested_battery_kwh'] - delivered[v['id']])} for v in s['vehicles']]
    return {'policy': 'coordinated earliest-departure heuristic' if coordinated else 'fixed-budget first-come heuristic',
            'data_kind': s['data_kind'], 'vehicles_ready': sum(o['unmet_kwh'] < 1e-8 for o in outcomes),
            'grid_import_kwh': sum(max(0, t['grid_net_kw']) * dt for t in timeline),
            'grid_export_kwh': sum(max(0, -t['grid_net_kw']) * dt for t in timeline),
            'curtailed_kwh': sum(sum(t['curtailment_kw'].values()) * dt for t in timeline),
            'peak_import_kw': max(max(0, t['grid_net_kw']) for t in timeline),
            'final_battery_kwh': energy, 'outcomes': outcomes, 'timeline': timeline}


def run():
    root = Path(__file__).resolve().parents[4]
    s = json.loads((root / 'configs/scenarios/shared_network.json').read_text())
    results = {name: simulate(copy.deepcopy(s), flag) for name, flag in [('independent', False), ('coordinated', True)]}
    if abs(results['independent']['final_battery_kwh'] - results['coordinated']['final_battery_kwh']) > 1e-8:
        raise ValueError('Unequal terminal storage: comparison needs adjustment')
    (root / 'data/reports/shared_network_comparison.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps({k: {key: val for key, val in v.items() if key not in ['timeline', 'outcomes']} for k, v in results.items()}, indent=2))

if __name__ == '__main__': run()
