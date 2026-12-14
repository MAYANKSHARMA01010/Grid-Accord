# Judge and presenter guide

## Access

| Link | Purpose |
| --- | --- |
| [Live dashboard](https://grid-accord.vercel.app) | Primary interactive demonstration |
| [API reference](https://grid-accord-api.onrender.com/docs) | Endpoint schemas and requests |
| [Hugging Face Space](https://huggingface.co/spaces/Manku69/grid-accord) | Mirror of the same dashboard |
| [Source repository](https://github.com/MAYANKSHARMA01010/Grid-Accord) | Code, methods and data provenance |

No account is required for the dashboard. The free backend may take 50 seconds
or more to wake up. If the iframe is blocked, use the primary dashboard.

## Three-minute walkthrough

1. Select **Three-building shared network** and **Compare 3 policies**.
   All three serve 6/6 vehicles. Grid imports are 249.56 kWh for independent and
   coordinated heuristics, and 248.00 kWh for the perfect-information benchmark.
   Every policy ends with 5 kWh in the stationary battery.
2. Move the interval slider. Inspect building B's solar and bus export alongside
   imports at A/C. The arrows show bus connections, not traced electricity sources.
3. Select **Solar shape · 2025-01-15** and compare fixed and rolling control.
   Fixed serves 4/6 vehicles at 353.366 kWh; rolling serves 6/6 at 358.064 kWh.
   Higher imports accompany more delivered charging energy.
4. Show April and July in the committed rolling report: April improves imports
   at equal service; July has a small regression. Do not claim uniform savings.
5. Download the displayed run JSON and inspect evidence links and assumptions.

Comparisons execute sequentially. If another visitor is solving, wait and retry.
The public instance accepts only the published cases; use local research mode
for custom inputs. Downloaded records include scenario inputs and warnings.

## Explain the scope

Grid Accord coordinates simulated charging across three electrically connected
buildings with solar and storage. Its lossless bus has site and branch capacity
limits, and EV/battery conversion losses are modelled. It does not establish
voltage safety, protection coordination or control real chargers. Independent
measured datasets are not one measured campus; EV bookings and loads are
synthetic. The optimiser knows the future, while forecast controllers use frozen
forecasts and ideal interval-average feedback. Four solar dates do not establish
annual energy, cost or emissions benefits.

## Recording and fallback

Use the [video script](../submission/video-script.md) for a five-minute narrative.
The final video file/link and submission acceptance still require team verification.
Keep a successful local recording and downloaded JSON in case free hosting is
unavailable. See [setup](setup.md) to run locally and [troubleshooting](troubleshooting.md)
for startup, input rejection and retention issues.
