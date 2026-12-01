# Contributing

This repository currently contains a structural scaffold only.

1. Choose the relevant frontend, backend or engine directory.
2. Keep changes focused and document setup commands when adding runnable code.
3. Add dependencies and lockfiles with the implementation that needs them.
4. Validate changes using the relevant checks once tooling exists.
5. Keep dataset provenance and simulation assumptions explicit.
6. Never commit secrets, raw datasets, generated model files or local outputs.

Use notebooks for exploration and move reusable logic into the engine. Use
`data/sample` only for small, clearly labelled synthetic fixtures.
