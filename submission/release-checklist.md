# Grid Accord submission release checklist

## Verified hosted demo — 14 December 2026

- [x] Vercel dashboard and same-origin Render API proxy deployed.
- [x] Render health reports published-scenario demo mode and Postgres storage.
- [x] Neon `grid_accord_runs` table contains synthetic results.
- [x] Hugging Face static mirror loads the Vercel dashboard.
- [x] Public inputs restricted to published cases; custom inputs return 422.
- [x] Live smoke check covers three policies, fixed/rolling replay, retrieval and energy balance.
- [x] Backend tests cover the shared 40-request/minute limit, caching and allowlisting.

See [deployment evidence and limits](../docs/deployment.md). The API allows one
solve at a time; its limiter and cache are process-local. Persistence is bounded
to the latest 200 completed records. This is a research demo with no equipment
control or per-user authentication. All selected plans are free.

## Team packaging still to confirm

- [ ] Confirm exact challenge, eligibility, deadline and current organiser form requirements.
- [ ] Fit the written draft to the actual fields and length; remove preparation notes.
- [ ] Confirm team names, roles and consent for public contact details.
- [ ] Record the five-minute video with English subtitles, including English narration.
- [ ] Check the final MP4 duration, audio, subtitles and judge access.
- [ ] Include required team photograph and team member details.
- [ ] Include repository, live dashboard and dataset attribution links.
- [ ] Verify all submitted links from another device immediately before submission.
- [ ] Retain a local video and downloaded run JSON as presentation fallbacks.
- [ ] Verify the organiser's final submission acknowledgement.

The previously supplied form screenshot required a five-minute MP4 with English
subtitles and accompanying text. Recheck the actual form for final limits and
requirements. A draft or deployed project does not establish submission acceptance.

## Before another release

Run `python3 scripts/check_docs.py` for documentation changes. For application
changes, run the relevant checks and the hosted smoke test after deployment:

```sh
python3 scripts/smoke_demo.py --url https://grid-accord.vercel.app
```

Check startup and failure recovery on the actual host. Free Render cold starts
may take 50 seconds or more; keep the local recording ready. Do not expand to
arbitrary public solves or multiple workers without revisiting resource limits,
shared coordination, authentication and isolation.
