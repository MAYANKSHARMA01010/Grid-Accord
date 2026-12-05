"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Policy, Run, Scenario, SolarReport } from "@/types/simulation";

const names: Record<Policy, string> = {
  independent: "Independent · fixed budgets",
  coordinated: "Coordinated · earliest departure",
  optimised: "Optimised · perfect information",
  fixed: "Fixed day-ahead forecast",
  rolling: "Rolling forecast control",
};
const n = (x: number) => (Math.abs(x) < 0.005 ? "0.00" : x.toFixed(2));
const sum = (x: Record<string, number>) =>
  Object.values(x).reduce((a, b) => a + b, 0);
const time = (slot: number) =>
  `${String(8 + Math.floor(slot / 4)).padStart(2, "0")}:${String((slot % 4) * 15).padStart(2, "0")}`;
const solar = (run: Run, i: number) =>
  sum(
    run.result.timeline[i].pv_kw ||
      Object.fromEntries(run.scenario.buildings.map((b) => [b.id, b.pv_kw[i]])),
  );
function Timeline({ run, slot }: { run: Run; slot: number }) {
  const rows = run.result.timeline,
    max = Math.max(
      1,
      ...rows.map((r, i) =>
        Math.max(r.grid_net_kw, solar(run, i), sum(r.charging_kw)),
      ),
    );
  const points = (f: (i: number) => number) =>
    rows
      .map(
        (_, i) =>
          `${40 + (i * 700) / Math.max(1, rows.length - 1)},${160 - (f(i) / max) * 140}`,
      )
      .join(" ");
  return (
    <div className="power-chart">
      <div className="chart-scale" aria-hidden="true">
        <span>{n(max)}</span>
        <span>0</span>
      </div>
      <svg
        viewBox="0 0 760 180"
        preserveAspectRatio="none"
        role="img"
        aria-label="Power timeline in kilowatts; exact values available in the interval table"
      >
        <line x1="40" x2="740" y1="160" y2="160" className="axis" />
        <line x1="40" x2="740" y1="20" y2="20" className="axis" />
        <polyline
          points={points((i) => Math.max(0, rows[i].grid_net_kw))}
          className="series grid-series"
        />
        <polyline
          points={points((i) => solar(run, i))}
          className="series solar-series"
        />
        <polyline
          points={points((i) => sum(rows[i].charging_kw))}
          className="series ev-series"
        />
        <line
          x1={40 + (slot * 700) / Math.max(1, rows.length - 1)}
          x2={40 + (slot * 700) / Math.max(1, rows.length - 1)}
          y1="12"
          y2="166"
          className="cursor"
        />
      </svg>
      <div className="chart-times" aria-hidden="true">
        <span>08:00</span>
        <span>{time(rows.length - 1)}</span>
      </div>
    </div>
  );
}
export default function Dashboard() {
  const [base, setBase] = useState<Scenario | null>(null),
    [report, setReport] = useState<SolarReport | null>(null);
  const [scenarioId, setScenarioId] = useState("reference"),
    [policy, setPolicy] = useState<Policy>("coordinated");
  const [run, setRun] = useState<Run | null>(null),
    [runs, setRuns] = useState<Run[]>([]),
    [slot, setSlot] = useState(0);
  const [busy, setBusy] = useState(false),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [notice, setNotice] = useState("");
  const measured = scenarioId.startsWith("solar:");
  const policies: Policy[] = measured
    ? ["fixed", "rolling"]
    : ["independent", "coordinated", "optimised"];
  async function load() {
    setLoading(true);
    setError("");
    try {
      const [s, r] = await Promise.all([
        api<Record<string, Scenario>>("/scenarios"),
        api<SolarReport>("/reports/rolling"),
      ]);
      setBase(s.shared_network);
      setReport(r);
    } catch (e) {
      setError(
        e instanceof Error ? e.message : "Unable to load scenarios. Retry.",
      );
    } finally {
      setLoading(false);
    }
  }
  useEffect(() => {
    void load();
  }, []);
  function changeScenario(id: string) {
    setScenarioId(id);
    setPolicy(id.startsWith("solar:") ? "rolling" : "coordinated");
    setRun(null);
    setRuns([]);
    setSlot(0);
    setNotice("Scenario changed. Run a simulation to see results.");
    setError("");
  }
  function payload(p: Policy) {
    const scenario = structuredClone(base!);
    if (scenarioId === "early") {
      scenario.name = "Early EV3 departure";
      scenario.vehicles.find((v) => v.id === "EV3")!.departure_slot = 8;
    }
    if (scenarioId === "low") {
      scenario.name = "Low solar · 20%";
      scenario.buildings.forEach(
        (b) => (b.pv_kw = b.pv_kw.map((x) => x * 0.2)),
      );
    }
    const solarCase = measured ? report!.cases[scenarioId.slice(6)] : null;
    return {
      scenario_id: "shared_network",
      policy: p,
      scenario,
      ...(solarCase
        ? {
            forecast_pv_kw: solarCase.forecast_pv_kw,
            actual_pv_kw: solarCase.actual_pv_kw,
          }
        : {}),
    };
  }
  async function execute(compare = false) {
    if (!base) return;
    setBusy(true);
    setError("");
    setNotice(
      compare
        ? "Running policies sequentially for the same scenario…"
        : "Running simulation…",
    );
    try {
      const completed: Run[] = [];
      for (const p of compare ? policies : [policy]) {
        const result = await api<Run>("/runs", payload(p));
        completed.push(result);
        if (p === policy) {
          setRun(result);
          setSlot(0);
        }
      }
      setRuns((old) => {
        const next = compare
          ? completed
          : [
              ...old.filter((r) => r.policy !== completed[0].policy),
              ...completed,
            ];
        return next.sort(
          (a, b) => policies.indexOf(a.policy) - policies.indexOf(b.policy),
        );
      });
      setNotice(
        compare
          ? "Comparison complete. All policies use the same scenario."
          : "Simulation complete. Results below are computed by the backend.",
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Simulation failed. Retry.");
      setNotice(
        "The run did not complete. Any earlier results remain labelled below.",
      );
    } finally {
      setBusy(false);
    }
  }
  function download() {
    if (!run) return;
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(run, null, 2)], { type: "application/json" }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = `grid-accord-${run.policy}-${run.id}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const t = run?.result.timeline[slot];
  return (
    <>
      <a className="skip" href="#simulation">
        Skip to simulation
      </a>
      <header>
        <a className="brand" href="#simulation">
          Grid Accord
        </a>
        <nav aria-label="Main navigation">
          <a href="#simulation">Simulation</a>
          <a href="#evidence">Evidence</a>
          <a href="#assumptions">Assumptions</a>
        </nav>
        <span className="prototype">Research prototype</span>
      </header>
      <main id="simulation">
        <h1>Connected buildings. Comparable outcomes.</h1>
        <p className="intro">
          Run a synthetic campus experiment. Inspect energy sharing and EV
          readiness under the same physical constraints.
        </p>
        <form
          className="controls"
          onSubmit={(e) => {
            e.preventDefault();
            void execute();
          }}
          aria-label="Simulation controls"
        >
          <div>
            <label htmlFor="scenario">Scenario</label>
            <select
              id="scenario"
              value={scenarioId}
              disabled={loading || busy || !base}
              onChange={(e) => changeScenario(e.target.value)}
            >
              <option value="reference">Three-building shared network</option>
              <option value="early">Early EV departure</option>
              <option value="low">Low solar · 20% generation</option>
              {report &&
                Object.keys(report.cases).map((date) => (
                  <option key={date} value={`solar:${date}`}>
                    Solar shape · {date}
                  </option>
                ))}
            </select>
          </div>
          <div>
            <label htmlFor="policy">Control policy</label>
            <select
              id="policy"
              value={policy}
              disabled={busy || loading || !base}
              onChange={(e) => {
                setPolicy(e.target.value as Policy);
                setNotice(
                  "Policy changed. Run to update the displayed result.",
                );
              }}
            >
              {policies.map((p) => (
                <option key={p} value={p}>
                  {names[p]}
                </option>
              ))}
            </select>
          </div>
          <button disabled={busy || loading || !base} type="submit">
            {busy ? "Computing…" : "Run simulation"}
          </button>
          <span className="interval-note">
            32 intervals · 15 min · 08:00–16:00
          </span>
        </form>
        <div className="status" role="status" aria-live="polite">
          {loading
            ? "Loading available scenarios…"
            : notice ||
              "Ready. Choose a scenario and run your first simulation."}
        </div>
        {error && (
          <div className="error" role="alert">
            <strong>Unable to complete the request.</strong> {error}{" "}
            <button
              className="secondary"
              disabled={busy}
              onClick={() => (base ? void execute() : void load())}
            >
              Retry
            </button>
          </div>
        )}
        {measured && (
          <p className="context">
            Measured 2025 solar shape scaled to an assumed 60 kW array. Bookings
            and loads remain synthetic; source clock alignment is unresolved.
            Forecast model: yesterday, selected using 2024 validation.
          </p>
        )}
        <div className="workspace" aria-busy={busy}>
          <section className="panel energy" aria-labelledby="energy-title">
            <div className="section-head">
              <h2 id="energy-title">Building energy flow</h2>
              <span className="tag">Synthetic network</span>
            </div>
            {run && t ? (
              <>
                <p className="result-label">
                  {names[run.policy]} · interval {time(slot)}–{time(slot + 1)}
                </p>
                <div className="bus">
                  <span>Shared bus</span>
                  <strong>
                    Grid {t.grid_net_kw >= -1e-7 ? "import" : "export"}:{" "}
                    {n(Math.abs(t.grid_net_kw))} kW
                  </strong>
                  <span>Site import limit {run.scenario.grid_limit_kw} kW</span>
                </div>
                <div className="buildings">
                  {run.scenario.buildings.map((b) => {
                    const ev = sum(
                        Object.fromEntries(
                          run.scenario.vehicles
                            .filter((v) => v.building === b.id)
                            .map((v) => [v.id, t.charging_kw[v.id] || 0]),
                        ),
                      ),
                      pv = t.pv_kw?.[b.id] ?? b.pv_kw[slot];
                    return (
                      <article className="building" key={b.id}>
                        <h3>Building {b.id}</h3>
                        <dl>
                          <div>
                            <dt>Base load</dt>
                            <dd>{n(b.base_load_kw)} kW</dd>
                          </div>
                          <div>
                            <dt>Solar available</dt>
                            <dd className="solar">{n(pv)} kW</dd>
                          </div>
                          <div>
                            <dt>EV charging</dt>
                            <dd>{n(ev)} kW</dd>
                          </div>
                          <div>
                            <dt>
                              Bus{" "}
                              {t.building_net_kw[b.id] >= -1e-7
                                ? "import"
                                : "export"}
                            </dt>
                            <dd>{n(Math.abs(t.building_net_kw[b.id]))} kW</dd>
                          </div>
                        </dl>
                        {b.id === run.scenario.battery.building && (
                          <p className="battery">
                            Battery: {n(t.battery_energy_kwh)} kWh
                            <br />
                            Charge {n(t.battery_charge_kw)} / discharge{" "}
                            {n(t.battery_discharge_kw)} kW
                          </p>
                        )}
                      </article>
                    );
                  })}
                </div>
                <p className="small">
                  Branch arrows indicate connection to the shared bus; they do
                  not trace the source of individual electrons. Solar available
                  includes curtailed power.
                </p>
                <h3 className="timeline-title">
                  Power timeline <span>(kW)</span>
                </h3>
                <Timeline run={run} slot={slot} />
                <div className="legend">
                  <span className="grid-key">Grid import — solid</span>
                  <span className="solar-key">Solar available — dashed</span>
                  <span className="ev-key">EV charging — dotted</span>
                </div>
                <label htmlFor="slot">
                  Inspect interval: {time(slot)}–{time(slot + 1)}
                </label>
                <input
                  id="slot"
                  type="range"
                  min="0"
                  max={run.result.timeline.length - 1}
                  value={slot}
                  onChange={(e) => setSlot(Number(e.target.value))}
                />
                <details>
                  <summary>Exact interval values</summary>
                  <div className="table-scroll">
                    <table>
                      <caption>
                        Power at each interval start (kW), battery at interval
                        end (kWh)
                      </caption>
                      <thead>
                        <tr>
                          <th>Time</th>
                          <th>Grid net¹</th>
                          <th>Solar available</th>
                          <th>EV</th>
                          <th>Battery</th>
                        </tr>
                      </thead>
                      <tbody>
                        {run.result.timeline.map((r, i) => (
                          <tr key={i} className={i === slot ? "selected" : ""}>
                            <th scope="row">{time(i)}</th>
                            <td>{n(r.grid_net_kw)}</td>
                            <td>{n(solar(run, i))}</td>
                            <td>{n(sum(r.charging_kw))}</td>
                            <td>{n(r.battery_energy_kwh)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <p className="small">¹ Positive imports, negative exports.</p>
                </details>
              </>
            ) : (
              <div className="empty">
                <h3>
                  {loading
                    ? "Preparing the workspace"
                    : "See the network at work"}
                </h3>
                <p>
                  Run a simulation to see the three building balances, battery
                  state and interval-by-interval power.
                </p>
                <p className="small">
                  No simulated readings are displayed before a successful API
                  run.
                </p>
              </div>
            )}
          </section>
          <section className="panel comparison" aria-labelledby="compare-title">
            <h2 id="compare-title">Policy comparison</h2>
            <p>Compare EV service alongside grid energy.</p>
            <button
              className="secondary"
              disabled={busy || loading || !base}
              onClick={() => void execute(true)}
            >
              Compare {policies.length} policies
            </button>
            {runs.length ? (
              <>
                <div className="table-scroll">
                  <table>
                    <caption>
                      Computed results for the selected scenario
                    </caption>
                    <thead>
                      <tr>
                        <th>Policy</th>
                        <th>Ready</th>
                        <th>
                          Grid import
                          <br />
                          (kWh)
                        </th>
                        <th>
                          Battery end
                          <br />
                          (kWh)
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {runs.map((r) => (
                        <tr key={r.id}>
                          <th scope="row">{names[r.policy]}</th>
                          <td>
                            {r.result.vehicles_ready}/
                            {r.scenario.vehicles.length}
                          </td>
                          <td>{n(r.result.grid_import_kwh)}</td>
                          <td>{n(r.result.final_battery_kwh)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className="small">
                  Ready means the requested battery energy was delivered by
                  departure. Increased imports can reflect more EVs charged.
                </p>
              </>
            ) : (
              <p className="empty-small">
                Run a policy or compare all compatible policies. Results will
                appear here.
              </p>
            )}
            <div className="comparison-note">
              <h3>Read a fair comparison</h3>
              <p>
                Check EV readiness and final battery energy before interpreting
                lower grid imports as an improvement.
              </p>
              <p>
                Optimised runs use perfect future information. Fixed and rolling
                runs use frozen forecasts with ideal interval-average feedback.
              </p>
            </div>
          </section>
        </div>
        {run && (
          <section className="panel service">
            <div className="section-head">
              <h2>Vehicle service</h2>
              <strong>
                {run.result.vehicles_ready}/{run.scenario.vehicles.length} ready
              </strong>
            </div>
            <p className="result-label">Displayed run: {names[run.policy]}</p>
            <div className="table-scroll">
              <table>
                <caption>Energy added to EV batteries by departure</caption>
                <thead>
                  <tr>
                    <th>Vehicle</th>
                    <th>Building</th>
                    <th>Departure</th>
                    <th>Requested (kWh)</th>
                    <th>Delivered (kWh)</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {run.result.outcomes.map((o) => {
                    const v = run.scenario.vehicles.find(
                      (v) => v.id === o.vehicle,
                    )!;
                    return (
                      <tr key={o.vehicle}>
                        <th scope="row">{o.vehicle}</th>
                        <td>{v.building}</td>
                        <td>{time(v.departure_slot)}</td>
                        <td>{n(v.requested_battery_kwh)}</td>
                        <td>{n(o.delivered_kwh)}</td>
                        <td>
                          {o.unmet_kwh < 1e-6
                            ? "Ready"
                            : `${n(o.unmet_kwh)} kWh short`}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <div className="run-footer">
              <button className="secondary" onClick={download}>
                Download run JSON
              </button>
              <span className="small">Run {run.id}</span>
            </div>
            {run.warnings.map((w) => (
              <p className="small" key={w}>
                {w}
              </p>
            ))}
          </section>
        )}
        <div className="bottom-grid">
          <section className="panel" id="assumptions">
            <h2>Model assumptions</h2>
            <ul>
              <li>
                Synthetic three-building campus, known bookings and fixed base
                loads.
              </li>
              <li>
                Lossless shared bus with branch and site capacity limits; no
                voltage or protection analysis.
              </li>
              <li>Battery and EV conversion efficiencies are modelled.</li>
              <li>
                Independent measured datasets do not form a measured campus.
              </li>
              <li>
                Solar replay uses scaled measured shapes, with unresolved
                cross-source clock alignment.
              </li>
            </ul>
          </section>
          <section className="panel" id="evidence">
            <h2>Evidence you can inspect</h2>
            <p>
              These reports include mixed outcomes and explicit limitations.
            </p>
            <ul className="links">
              <li>
                <a
                  href="/api/v1/reports/audit"
                  target="_blank"
                  rel="noreferrer"
                >
                  Dataset quality audit (JSON)
                </a>
              </li>
              <li>
                <a
                  href="/api/v1/reports/forecasting"
                  target="_blank"
                  rel="noreferrer"
                >
                  Held-out forecasting benchmark (JSON)
                </a>
              </li>
              <li>
                <a
                  href="/api/v1/reports/rolling"
                  target="_blank"
                  rel="noreferrer"
                >
                  Four-date rolling control evaluation (JSON)
                </a>
              </li>
              <li>
                <a
                  href="https://github.com/MAYANKSHARMA01010/Grid-Accord/tree/main/docs"
                  target="_blank"
                  rel="noreferrer"
                >
                  Methodology and dataset provenance
                </a>
              </li>
            </ul>
          </section>
        </div>
        <footer>
          Grid Accord · Local research demo · Results describe modelled
          scenarios, not field deployment.
        </footer>
      </main>
    </>
  );
}
