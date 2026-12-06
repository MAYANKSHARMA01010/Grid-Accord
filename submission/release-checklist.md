# Grid Accord submission release checklist

## Package

- [ ] Confirm exact challenge, eligibility, deadline and official form requirements.
- [ ] Fit written-submission.md to the required fields and length; remove team preparation notes.
- [ ] Confirm team names, roles and consent for public contact details.
- [ ] Record and rehearse video-script.md; verify actual runtime and audio.
- [ ] Upload video and check judge access in a signed-out session.
- [ ] Include repository link and dataset attribution.
- [ ] Run `python3 scripts/demo.py --smoke`; retain the result with the release commit.
- [ ] Check submitted links from another device; keep a local video backup.

## Deployment decision

For the current submission, prioritise a reliable local recording and the public
repository. A hosted read-only results preview is useful when judges need a
clickable link. Public live optimisation should wait until deployment controls
are implemented and tested. The current API has no authentication, persistent
job storage or production resource controls; arbitrary validated scenarios can
still cause substantial computation.

Recommended release order:

1. Record the verified local demo and preserve its commit.
2. If a public preview is needed, serve a snapshot of declared report results and
   label it as a precomputed preview. Implementing this mode is separate work;
   the current dashboard expects the live backend.
3. For live hosted runs, add authenticated or tightly bounded demo access,
   request throttling, solver/job limits, bounded queues and process-level
   resource isolation. Keep the single-worker storage/locking assumption or
   replace it with shared job storage. Add deployment health checks and logs.
4. Use HTTPS and a same-origin API proxy; keep datasets and credentials out of
   public frontend assets. Deploy only the data/reports and engine inputs needed
   by the demo, rather than uploading the full LFS dataset collection.
5. Test cold startup, failure recovery, concurrent requests and the video fallback
   on the actual host before distributing the link.

No hosting provider, paid plan or public deployment has been selected or enabled.
