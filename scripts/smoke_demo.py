#!/usr/bin/env python3
"""Check dashboard HTTP delivery, Next.js proxy and real engine results."""
import argparse
import json
import math
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def check(base):
    def request(path, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        req = Request(base.rstrip('/') + path, data=data, headers={'Content-Type': 'application/json'})
        with urlopen(req, timeout=180) as response:
            raw = response.read()
            return json.loads(raw) if path.startswith('/api/') else raw.decode()

    def require(condition, message):
        if not condition:
            raise RuntimeError(message)

    require('Grid Accord' in request('/'), 'Dashboard HTML missing')
    require(request('/api/v1/health')['status'] == 'ok', 'API health failed')
    scenario = request('/api/v1/scenarios')['shared_network']
    results = {}
    for policy in ('independent', 'coordinated', 'optimised'):
        run = request('/api/v1/runs', {'policy': policy})
        result = run['result']
        require(result['vehicles_ready'] == 6, f'{policy}: unexpected EV service')
        require(math.isclose(result['final_battery_kwh'], 5, abs_tol=1e-5), 'Terminal battery differs')
        require(len(result['timeline']) == scenario['intervals'], 'Incomplete timeline')
        for row in result['timeline']:
            require(math.isclose(sum(row['building_net_kw'].values()), row['grid_net_kw'], abs_tol=1e-5), 'Bus balance failed')
            require(row['grid_net_kw'] <= scenario['grid_limit_kw'] + 1e-5, 'Import limit exceeded')
        require(request('/api/v1/runs/' + run['id']) == run, 'Run retrieval differs')
        results[policy] = round(result['grid_import_kwh'], 3)
    require(results['optimised'] <= results['coordinated'] + 1e-5, 'Reference optimisation benchmark regressed')
    case = request('/api/v1/reports/rolling')['cases']['2025-01-15']
    for policy, expected in (('fixed', 4), ('rolling', 6)):
        result = request('/api/v1/runs', {'policy': policy, 'forecast_pv_kw': case['forecast_pv_kw'], 'actual_pv_kw': case['actual_pv_kw']})['result']
        require(result['vehicles_ready'] == expected, f'{policy}: January replay service changed')
    try:
        request('/api/v1/runs', {'policy': 'invalid'})
    except HTTPError as exc:
        require(exc.code == 422, 'Invalid request must return 422')
    else:
        raise RuntimeError('Invalid policy was accepted')
    print('PASS: dashboard, proxy, three policies, two forecast controllers, balance, retrieval and input rejection.')
    print('Reference grid imports (kWh):', json.dumps(results))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:3000')
    check(parser.parse_args().url)
