"""Perfect-information MILP benchmark, not a live forecast-based controller."""
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix


def optimise(s):
    n = s['intervals']; dt = s['interval_hours']; bs = s['buildings']; vs = s['vehicles']; bat = s['battery']
    if dt <= 0 or n < 1 or s['grid_limit_kw'] < 0 or s['grid_export_limit_kw'] < 0:
        raise ValueError('Invalid horizon or grid limits')
    if not 0 <= bat['reserve_kwh'] <= bat['initial_kwh'] <= bat['capacity_kwh'] or not 0 < bat['efficiency'] <= 1 or bat['power_kw'] < 0:
        raise ValueError('Invalid battery')
    ids = {b['id'] for b in bs}
    if len(ids) != len(bs) or bat['building'] not in ids or len({v['id'] for v in vs}) != len(vs):
        raise ValueError('Invalid identifiers')
    for b in bs:
        if len(b['pv_kw']) != n or min(b['pv_kw']) < 0 or b['base_load_kw'] < 0 or b['connection_kw'] <= 0 or b['chargers'] < 1 or b['charger_kw'] <= 0:
            raise ValueError('Invalid building inputs')
    for v in vs:
        if v['building'] not in ids or not 0 <= v['arrival_slot'] < v['departure_slot'] <= n or not 0 < v['efficiency'] <= 1 or v['requested_battery_kwh'] < 0 or v['max_ac_kw'] <= 0:
            raise ValueError('Invalid vehicle')
    names = {}; lower = []; upper = []; integral = []
    def var(key, lo=0, hi=np.inf, binary=False):
        i = len(lower); names[key] = i; lower.append(lo); upper.append(hi); integral.append(int(binary)); return i
    for v in vs:
        b = next(b for b in bs if b['id'] == v['building'])
        for t in range(n):
            cap = min(v['max_ac_kw'], b['charger_kw']) if v['arrival_slot'] <= t < v['departure_slot'] else 0
            var(('p',v['id'],t),hi=cap); var(('on',v['id'],t),hi=1,binary=True)
    for t in range(n):
        for key in ('charge','discharge'): var((key,t),hi=bat['power_kw'])
        for key in ('battery_mode','grid_mode'): var((key,t),hi=1,binary=True)
        var(('import',t),hi=s['grid_limit_kw']); var(('export',t),hi=s['grid_export_limit_kw'])
        for b in bs: var(('curtail',b['id'],t),hi=b['pv_kw'][t])
    for t in range(n+1): var(('energy',t),lo=bat['reserve_kwh'],hi=bat['capacity_kwh'])
    rows=[]; lows=[]; highs=[]
    def add(row,lo=-np.inf,hi=np.inf): rows.append(row); lows.append(lo); highs.append(hi)
    def idx(*key): return names[key]
    add({idx('energy',0):1},bat['initial_kwh'],bat['initial_kwh'])
    terminal=bat.get('terminal_kwh',bat['initial_kwh'])
    add({idx('energy',n):1},terminal,terminal)
    service = np.zeros(len(lower))
    for v in vs:
        row = {idx('p',v['id'],t):dt*v['efficiency'] for t in range(n)}
        add(row,hi=v['requested_battery_kwh'])
        for i,c in row.items(): service[i] = -c
        b = next(b for b in bs if b['id']==v['building'])
        cap=min(v['max_ac_kw'],b['charger_kw'])
        for t in range(n): add({idx('p',v['id'],t):1,idx('on',v['id'],t):-cap},hi=0)
    for t in range(n):
        add({idx('charge',t):1,idx('battery_mode',t):-bat['power_kw']},hi=0)
        add({idx('discharge',t):1,idx('battery_mode',t):bat['power_kw']},hi=bat['power_kw'])
        add({idx('import',t):1,idx('grid_mode',t):-s['grid_limit_kw']},hi=0)
        add({idx('export',t):1,idx('grid_mode',t):s['grid_export_limit_kw']},hi=s['grid_export_limit_kw'])
        add({idx('energy',t+1):1,idx('energy',t):-1,idx('charge',t):-dt*bat['efficiency'],idx('discharge',t):dt/bat['efficiency']},0,0)
        balance={idx('import',t):-1,idx('export',t):1}
        constant=0
        for b in bs:
            local={idx('curtail',b['id'],t):1}
            for v in vs:
                if v['building']==b['id']: local[idx('p',v['id'],t)]=1
            add({idx('on',v['id'],t):1 for v in vs if v['building']==b['id']},hi=b['chargers'])
            if b['id']==bat['building']: local.update({idx('charge',t):1,idx('discharge',t):-1})
            base=b['base_load_kw']-b['pv_kw'][t]
            add(local,-b['connection_kw']-base,b['connection_kw']-base)
            for i,c in local.items(): balance[i]=balance.get(i,0)+c
            constant+=base
        add(balance,-constant,-constant)
    def solve(objective):
        rr=[];cc=[];dd=[]
        for r,row in enumerate(rows):
            for col,value in row.items(): rr.append(r);cc.append(col);dd.append(value)
        matrix=coo_matrix((dd,(rr,cc)),shape=(len(rows),len(lower))).tocsc()
        result=milp(objective,integrality=np.array(integral),bounds=Bounds(lower,upper),constraints=LinearConstraint(matrix,lows,highs),options={'time_limit':60,'mip_rel_gap':0})
        if not result.success: raise ValueError(f'Solver failed: {result.message}')
        return result
    first=solve(service)
    add({i:c for i,c in enumerate(service) if c},hi=first.fun+1e-7)
    objective=np.zeros(len(lower))
    for t in range(n): objective[idx('import',t)]=dt
    final=solve(objective); x=final.x
    timeline=[]
    for t in range(n):
        power={v['id']:float(x[idx('p',v['id'],t)]) for v in vs}
        nets={b['id']:b['base_load_kw']-b['pv_kw'][t]+x[idx('curtail',b['id'],t)]+sum(power[v['id']] for v in vs if v['building']==b['id'])+(x[idx('charge',t)]-x[idx('discharge',t)] if b['id']==bat['building'] else 0) for b in bs}
        timeline.append({'slot':t,'charging_kw':power,'building_net_kw':nets,'battery_charge_kw':float(x[idx('charge',t)]),'battery_discharge_kw':float(x[idx('discharge',t)]),'battery_energy_kwh':float(x[idx('energy',t+1)]),'curtailment_kw':{b['id']:float(x[idx('curtail',b['id'],t)]) for b in bs},'grid_net_kw':float(x[idx('import',t)]-x[idx('export',t)])})
    outcomes=[]
    for v in vs:
        amount=sum(row['charging_kw'][v['id']]*dt*v['efficiency'] for row in timeline)
        outcomes.append({'vehicle':v['id'],'delivered_kwh':amount,'unmet_kwh':max(0,v['requested_battery_kwh']-amount)})
    return {'policy':'perfect-information MILP: minimum total unmet energy, then grid imports', 'data_kind':s['data_kind'], 'vehicles_ready':sum(o['unmet_kwh']<1e-6 for o in outcomes),'unmet_kwh':sum(o['unmet_kwh'] for o in outcomes),'grid_import_kwh':float(final.fun),'final_battery_kwh':float(x[idx('energy',n)]),'outcomes':outcomes,'timeline':timeline}
