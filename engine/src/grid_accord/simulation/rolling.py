"""Retrospective rolling planning with explicit ideal interval safety feedback."""
import copy
import importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
spec=importlib.util.spec_from_file_location('solver',ROOT/'engine/src/grid_accord/optimization/scheduler.py')
solver=importlib.util.module_from_spec(spec);spec.loader.exec_module(solver)


def control(s, forecast, actual, rolling=True):
    n=s['intervals'];dt=s['interval_hours'];bat=s['battery'];bid=bat['building'];eta=bat['efficiency']
    if len(forecast)!=n or len(actual)!=n or min(forecast)<0 or min(actual)<0:
        raise ValueError('Invalid PV horizon')
    energy=bat['initial_kwh']; delivered={v['id']:0.0 for v in s['vehicles']};timeline=[];replans=0
    fixed=None
    for t in range(n):
        if rolling or fixed is None:
            plan=copy.deepcopy(s);plan['intervals']=n-t
            for b in plan['buildings']:b['pv_kw']=list(forecast[t:]) if b['id']==bid else [0.0]*(n-t)
            plan['battery']['initial_kwh']=energy;plan['battery']['terminal_kwh']=bat['initial_kwh']
            plan['vehicles']=[]
            for v in s['vehicles']:
                if v['departure_slot']<=t or delivered[v['id']]>=v['requested_battery_kwh']-1e-8:continue
                new=copy.deepcopy(v);new['arrival_slot']=max(0,v['arrival_slot']-t);new['departure_slot']=v['departure_slot']-t
                new['requested_battery_kwh']=max(0,v['requested_battery_kwh']-delivered[v['id']]);plan['vehicles'].append(new)
            fixed=solver.optimise(plan)['timeline'];replans+=1
        command=fixed[0 if rolling else t]
        powers={v['id']:min(max(0,command['charging_kw'].get(v['id'],0)),max(0,v['requested_battery_kwh']-delivered[v['id']])/(dt*v['efficiency'])) for v in s['vehicles']}
        charge=min(command['battery_charge_kw'],max(0,bat['capacity_kwh']-energy)/(eta*dt))
        discharge=min(command['battery_discharge_kw'],max(0,energy-bat['reserve_kwh'])*eta/dt)
        pv={b['id']:float(actual[t]) if b['id']==bid else 0.0 for b in s['buildings']}
        cut={b['id']:0.0 for b in s['buildings']}
        def nets():
            return {b['id']:b['base_load_kw']-pv[b['id']]+cut[b['id']]+sum(powers[v['id']] for v in s['vehicles'] if v['building']==b['id'])+(charge-discharge if b['id']==bid else 0) for b in s['buildings']}
        # Curtail charging first; preserve essential base loads and battery reserves.
        requested=sum(powers.values())
        for b in s['buildings']:
            excess=max(0,nets()[b['id']]-b['connection_kw'])
            if b['id']==bid:
                reduction=min(charge,excess);charge-=reduction;excess-=reduction
            for v in reversed(s['vehicles']):
                if v['building']==b['id']:
                    reduction=min(powers[v['id']],excess);powers[v['id']]-=reduction;excess-=reduction
            if excess>1e-6:raise ValueError('Essential load exceeds branch supply')
        excess=max(0,sum(nets().values())-s['grid_limit_kw'])
        reduction=min(charge,excess);charge-=reduction;excess-=reduction
        for v in reversed(s['vehicles']):
            reduction=min(powers[v['id']],excess);powers[v['id']]-=reduction;excess-=reduction
        if excess>1e-6:raise ValueError('Essential load exceeds site supply')
        for b in s['buildings']:cut[b['id']]+=max(0,-nets()[b['id']]-b['connection_kw'])
        excess=max(0,-sum(nets().values())-s['grid_export_limit_kw'])
        for b in s['buildings']:
            reduction=min(excess,max(0,pv[b['id']]-cut[b['id']]),max(0,b['connection_kw']-nets()[b['id']]))
            cut[b['id']]+=reduction;excess-=reduction
        if excess>1e-6:raise ValueError('Uncontrollable excess export')
        energy+=(charge*eta-discharge/eta)*dt
        for v in s['vehicles']:delivered[v['id']]+=powers[v['id']]*dt*v['efficiency']
        timeline.append({'slot':t,'charging_kw':powers,'building_net_kw':nets(),'grid_net_kw':sum(nets().values()),'pv_kw':pv,'curtailment_kw':cut,'battery_charge_kw':charge,'battery_discharge_kw':discharge,'battery_energy_kwh':energy,'safety_shed_ev_kw':max(0,requested-sum(powers.values()))})
    outcomes=[{'vehicle':v['id'],'delivered_kwh':delivered[v['id']],'unmet_kwh':max(0,v['requested_battery_kwh']-delivered[v['id']])} for v in s['vehicles']]
    return {'policy':'rolling' if rolling else 'fixed day-ahead','replans':replans,'vehicles_ready':sum(o['unmet_kwh']<1e-6 for o in outcomes),'unmet_kwh':sum(o['unmet_kwh'] for o in outcomes),'grid_import_kwh':sum(max(0,r['grid_net_kw'])*dt for r in timeline),'final_battery_kwh':energy,'safety_shed_ev_kwh':sum(r['safety_shed_ev_kw']*dt for r in timeline),'outcomes':outcomes,'timeline':timeline}
