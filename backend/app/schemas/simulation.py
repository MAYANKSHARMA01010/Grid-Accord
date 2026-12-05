"""Bounded, finite API inputs for the synthetic shared-network model."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Nonnegative=Annotated[float,Field(ge=0,le=1000000,allow_inf_nan=False)]
Positive=Annotated[float,Field(gt=0,le=1000000,allow_inf_nan=False)]

class StrictModel(BaseModel):
    model_config=ConfigDict(extra='forbid')

class Building(StrictModel):
    id: str=Field(min_length=1,max_length=40)
    import_budget_kw: Nonnegative
    base_load_kw: Nonnegative
    chargers: int=Field(ge=1,le=24,strict=True)
    charger_kw: Positive
    connection_kw: Positive
    pv_kw: list[Nonnegative]=Field(min_length=1,max_length=96)

class Vehicle(StrictModel):
    id: str=Field(min_length=1,max_length=40)
    building: str
    arrival_slot: int=Field(ge=0,strict=True)
    departure_slot: int=Field(gt=0,strict=True)
    requested_battery_kwh: Nonnegative
    max_ac_kw: Positive
    efficiency: Annotated[float,Field(gt=0,le=1,allow_inf_nan=False)]

class Battery(StrictModel):
    building: str
    capacity_kwh: Positive
    initial_kwh: Nonnegative
    reserve_kwh: Nonnegative
    power_kw: Nonnegative
    efficiency: Annotated[float,Field(gt=0,le=1,allow_inf_nan=False)]

class Scenario(StrictModel):
    name: str=Field(min_length=1,max_length=120)
    data_kind: Literal['synthetic assumptions, not a measured campus']
    interval_hours: Literal[0.25]
    intervals: int=Field(ge=1,le=96,strict=True)
    grid_limit_kw: Nonnegative
    grid_export_limit_kw: Nonnegative
    buildings: list[Building]=Field(min_length=1,max_length=6)
    vehicles: list[Vehicle]=Field(max_length=24)
    battery: Battery

    @model_validator(mode='after')
    def relationships(self):
        ids={b.id for b in self.buildings}
        if len(ids)!=len(self.buildings) or len({v.id for v in self.vehicles})!=len(self.vehicles):raise ValueError('IDs must be unique')
        if self.battery.building not in ids:raise ValueError('Unknown battery building')
        if not self.battery.reserve_kwh<=self.battery.initial_kwh<=self.battery.capacity_kwh:raise ValueError('Invalid battery energy bounds')
        for b in self.buildings:
            if len(b.pv_kw)!=self.intervals:raise ValueError('PV array must match horizon')
            if b.base_load_kw>min(b.import_budget_kw,b.connection_kw):raise ValueError('Essential demand exceeds local supply budget')
        if sum(b.import_budget_kw for b in self.buildings)>self.grid_limit_kw:raise ValueError('Local budgets exceed site limit')
        for v in self.vehicles:
            if v.building not in ids or not v.arrival_slot<v.departure_slot<=self.intervals:raise ValueError('Invalid vehicle connection or booking')
        return self

class RunRequest(StrictModel):
    scenario_id: Literal['shared_network','three_buildings']='shared_network'
    policy: Literal['baseline','independent','coordinated','optimised','rolling','fixed']='optimised'
    scenario: Scenario | None=None
    forecast_pv_kw: list[Nonnegative] | None=Field(default=None,max_length=96)
    actual_pv_kw: list[Nonnegative] | None=Field(default=None,max_length=96)

    @model_validator(mode='after')
    def compatible(self):
        if self.policy=='baseline':
            if self.scenario_id!='three_buildings' or self.scenario is not None:raise ValueError('Baseline requires built-in three_buildings')
        elif self.scenario_id!='shared_network':raise ValueError('Policy requires shared_network')
        if self.policy not in ('rolling','fixed') and (self.forecast_pv_kw is not None or self.actual_pv_kw is not None):raise ValueError('PV feedback arrays require rolling/fixed policy')
        if self.policy in ('rolling','fixed') and (self.forecast_pv_kw is None or self.actual_pv_kw is None):raise ValueError('Both PV arrays required')
        return self
