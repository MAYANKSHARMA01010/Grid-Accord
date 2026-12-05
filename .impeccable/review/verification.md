# Verification evidence

Production build passed. Engine 12 tests and backend 5 tests passed.
Browser exercised initial empty/loading state, same-scenario sequential comparison,
keyboard interval change, exact-value disclosure, JSON download, scenario change,
forecast-driven comparison and backend unavailable error. Retry is checked after
backend restoration. Reference independent/coordinated imports 249.56 kWh;
perfect-information benchmark 248.00 kWh, all 6/6 ready and 5 kWh final storage.
January replay fixed: 4/6 and 353.37 kWh; rolling: 6/6 and 358.06 kWh.

One detector finding concerns a 2px line in .building:before. This is a functional
branch connector from the bus, not a side accent on a card; inspect visually.
The bottom rule on the bus is the common connection and uses the same geometry.
No production raster assets; font assets come from the Fontsource package with
its included licence. Stitch reference and browser captures are development-only.

The browser viewport override is affected by display scaling: requesting 312x675
produces a measured CSS viewport of 390x844. Browser DOM measurements confirm
no document overflow at that width. Desktop final capture similarly targets a
measured CSS viewport of 1440px. Full-page exports have height caps, so bottom
sections are captured separately. Review all required files, not a clipped export
as though it were the entire page.

## Final correction

Independent finish reviewer requested mobile chart legibility. The plot now has
180px height at every width; HTML axis labels remain 14px and geometry strokes
use non-scaling-stroke. At measured 390px CSS viewport, DOM confirms 200px total
chart height, 14px labels and document width 390px. Recaptured desktop.jpg,
mobile.jpg and mobile-chart.jpg; the close-up makes the correction inspectable.
Production build passed again after this correction. The reviewer role ran in a
fresh generic subagent using the shipped review contract because this harness
has no custom-role selector. No second detector was run.

## Review verdict

Fresh independent review: disposition fix for mobile chart legibility only.
Verdict pass after recapture: disposition ship; mobile chart fix resolved,
desktop still legible, no regressions observed from the fix. This is a verdict
on the scored correction, not a new whole-surface audit.
