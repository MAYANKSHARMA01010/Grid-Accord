export type Policy =
  "independent" | "coordinated" | "optimised" | "fixed" | "rolling";
export interface Building {
  id: string;
  base_load_kw: number;
  pv_kw: number[];
  connection_kw: number;
  import_budget_kw: number;
  chargers: number;
  charger_kw: number;
}
export interface Vehicle {
  id: string;
  building: string;
  arrival_slot: number;
  departure_slot: number;
  requested_battery_kwh: number;
  max_ac_kw: number;
  efficiency: number;
}
export interface Scenario {
  name: string;
  data_kind: string;
  intervals: number;
  interval_hours: number;
  grid_limit_kw: number;
  grid_export_limit_kw: number;
  buildings: Building[];
  vehicles: Vehicle[];
  battery: {
    building: string;
    capacity_kwh: number;
    initial_kwh: number;
    reserve_kwh: number;
    power_kw: number;
    efficiency: number;
  };
}
export interface Interval {
  slot: number;
  charging_kw: Record<string, number>;
  building_net_kw: Record<string, number>;
  pv_kw?: Record<string, number>;
  curtailment_kw: Record<string, number>;
  battery_charge_kw: number;
  battery_discharge_kw: number;
  battery_energy_kwh: number;
  grid_net_kw: number;
}
export interface Result {
  vehicles_ready: number;
  grid_import_kwh: number;
  final_battery_kwh: number;
  outcomes: { vehicle: string; delivered_kwh: number; unmet_kwh: number }[];
  timeline: Interval[];
}
export interface Run {
  id: string;
  policy: Policy;
  scenario: Scenario;
  actual_pv_kw: number[] | null;
  forecast_pv_kw: number[] | null;
  warnings: string[];
  result: Result;
}
export interface SolarReport {
  cases: Record<string, { actual_pv_kw: number[]; forecast_pv_kw: number[] }>;
}
