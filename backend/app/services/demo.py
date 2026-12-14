"""Exact published-scenario allowlist for the public research demo."""
import copy
import json
from collections import deque
from threading import Lock
import time
from backend.app.schemas.simulation import Scenario


class DemoGuard:
    def __init__(self, root):
        base = json.loads((root / 'configs/scenarios/shared_network.json').read_text())
        variants = [base]
        early = copy.deepcopy(base)
        early['name'] = 'Early EV3 departure'
        early['vehicles'][2]['departure_slot'] = 8
        variants.append(early)
        low = copy.deepcopy(base)
        low['name'] = 'Low solar · 20%'
        for building in low['buildings']:
            building['pv_kw'] = [p * 0.2 for p in building['pv_kw']]
        variants.append(low)
        self.variants = [Scenario.model_validate(s).model_dump() for s in variants]
        self.solar = json.loads((root / 'data/reports/rolling_control.json').read_text())['cases']
        self.requests = deque()
        self.lock = Lock()

    def validate(self, request):
        candidate = request.scenario.model_dump() if request.scenario else self.variants[0]
        if request.policy == 'baseline':
            return
        if request.policy in ('fixed', 'rolling'):
            valid = candidate == self.variants[0] and any(
                request.forecast_pv_kw == c['forecast_pv_kw'] and request.actual_pv_kw == c['actual_pv_kw']
                for c in self.solar.values())
        else:
            valid = candidate in self.variants
        if not valid:
            raise ValueError('Public demo supports only the published dashboard scenarios. Custom research inputs require local mode.')

    def allow(self):
        with self.lock:
            now = time.monotonic()
            while self.requests and self.requests[0] <= now - 60:
                self.requests.popleft()
            if len(self.requests) >= 40:
                return False
            self.requests.append(now)
            return True
