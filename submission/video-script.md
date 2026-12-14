# Grid Accord five minute demo script

Target duration: 5:00 including transitions. Rehearse once and trim spoken wording to fit. This is a team recording plan; the organiser’s actual duration and format rules still need checking.

## Before recording

1. Install dependencies and run `python3 scripts/demo.py --smoke` on free ports.
2. Start `python3 scripts/demo.py` and open the dashboard.
3. Close unrelated tabs and notifications. Keep terminal logs, accounts and personal files out of frame.
4. Prepare the reference scenario, January solar replay and the four-date report. Precompute once to confirm responsiveness; do not imply a recording cut is live computation.
5. Use readable browser zoom. Record the application window with narration and captions if available.

## 0:00 to 0:35 Problem and scope

**Show:** Dashboard title and the three-building scenario controls.

**Say:** “Grid Accord coordinates EV charging, solar and stationary storage across electrically connected buildings. The question is whether available capacity across a complex can improve charging service. This is our working research prototype, demonstrated on a synthetic three-building campus. It is not a live campus installation.”

## 0:35 to 1:10 How it works

**Show:** Run the coordinated policy and point to the common bus, building B’s solar and battery, and the connected buildings.

**Say:** “The dashboard calls a FastAPI backend and Python scheduling engine. Each 15-minute interval respects charger capacity, vehicle departure windows, battery reserves and network limits. The buildings connect to a shared bus. These values show net power balances, not the path of individual electrons. Physical connections must already exist or be engineered.”

## 1:10 to 2:00 Working interaction

**Show:** Move the interval slider from 08:00 to 10:00; point to changing solar, battery and grid values. Expand exact interval values briefly, then show vehicle service.

**Say:** “At the start, building B has solar available. Later, generation falls and the schedule uses grid supply and storage within the constraints. The slider exposes each interval, and the table provides exact values. Vehicle service is measured by battery energy delivered before departure. We can download the complete run, including inputs and assumptions, for inspection.”

**Action:** Download the JSON without opening a personal Downloads folder.

## 2:00 to 2:45 Fair policy comparison

**Show:** Click Compare 3 policies in the reference scenario. Point to readiness, grid imports and final storage.

**Say:** “Both heuristics ready six vehicles with 249.56 kilowatt-hours of grid imports. The perfect-information optimiser uses 248.00 with the same service and five kilowatt-hours of final storage. This is a small 0.63 percent benchmark reduction, mainly avoiding battery conversion losses. We label perfect information explicitly; it is not a forecast-based saving.”

## 2:45 to 3:45 Forecast error and useful service

**Show:** Select Solar shape 2025-01-15, then Compare 2 policies. Point to the measured-shape explanation and the fixed/rolling rows.

**Say:** “For forecast-driven control, we use measured 2025 solar shapes with a forecast method selected on 2024 validation. The shape is scaled to a hypothetical installation; buildings, loads and bookings remain synthetic. Fixed control plans once; rolling control replans using remaining needs and realised storage. On this January case, readiness rises from four to six vehicles. Imports rise from 353.37 to 358.06 kilowatt-hours because more charging is delivered. That is a service improvement, not an energy saving.”

## 3:45 to 4:25 Evidence beyond the best example

**Show:** Four-date rolling report or the result table from the written submission. Display dataset provenance briefly.

**Say:** “The four-date evaluation also includes April, July and October. April reduces imports at equal service; July slightly increases them. October improves readiness with more imports. Four cases show the controller works, but do not prove annual savings. Our Parquet datasets retain provenance and quality reports. Feeder, solar and EV datasets are independent sources, not one measured campus.”

## 4:25 to 5:00 Limits and close

**Show:** Assumptions and evidence links; end on dashboard and repository link.

**Say:** “Our current network is capacity-based, with ideal interval-average feedback. It does not validate voltage, protection or real equipment safety. Next we will expand seasonal evaluation, resolve clock alignment, add fairness and realistic telemetry, and validate an authorised pilot site. Grid Accord’s contribution is an inspectable working comparison of energy coordination and charging service under explicit assumptions. The code and reproducible results are available in our repository.”

## Recording fallbacks

If a solve fails during recording, show the retry message honestly and restart the take after checking the backend. Keep a backup recording of a successful run. Do not replace computed results with invented readings. A public deployment is optional unless the official form requires it; the recording can demonstrate the local working application.


## Hosted recording access

Open [the live dashboard](https://grid-accord.vercel.app) before recording and
allow the Render backend to wake up. The [Hugging Face Space](https://huggingface.co/spaces/Manku69/grid-accord)
is a mirror of the same application. Follow the [judge guide](../docs/demo-guide.md)
for exact comparison steps. Record English subtitles even with English narration,
as required by the supplied form screenshot. The final MP4 and accessible video
link still need to be produced and verified by the team.
