# Contributing

Read [setup](docs/setup.md), [architecture](docs/architecture.md) and
[repository conventions](docs/repository.md) before changing component boundaries.

## Development workflow

1. Start from a clean checkout and inspect existing changes before editing.
2. Use a focused branch; automation-created branches use `codex/` unless requested otherwise.
3. Keep numerical models in the engine, validation/orchestration in the API and presentation in the frontend.
4. Update the relevant component README and documentation index when behaviour or commands change.
5. Run `make check`. For changes affecting the API/proxy/startup flow, also run the real demo smoke check on free ports.
6. For UI changes, consult Stitch and Impeccable as required by the user's workflow and verify desktop/mobile rendering and interaction states.
7. Review diffs, assumptions, generated outputs and attribution before committing.

## Verification commands

```sh
make check
python3 scripts/demo.py --api-port 8012 --web-port 3001 --smoke
```

Use meaningful behavioural tests for model or API changes. Documentation-only
changes need local link checks; do not add tests that only repeat prose. A build
and typecheck do not substitute for rendering a changed interface.

## Dependencies and outputs

Install frontend dependencies with `npm ci`. Dependency updates must include the
lockfile. Keep Python requirements pinned in their owning component; the root
development file composes them. Never commit credentials, environment files,
local caches, generated predictions or solver logs. `.env.example` may contain
non-secret defaults only.

Approved measurement snapshots belong in `data/datasets` with Git LFS,
licences and manifests. Compact reproducible reports belong in `data/reports`.
Review report changes separately from source edits. Do not regenerate datasets
as a side effect of documentation or UI work.

## Engineering claims

State units and whether values are measured, scaled or synthetic. Preserve
unfavourable results. Compare vehicle service and battery endpoints alongside
energy. A capacity-model check is not an electrical safety certification, and
independent datasets must not be described as one measured campus.
