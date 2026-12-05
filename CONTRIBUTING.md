# Contributing

Application directories are scaffolded; dataset preparation scripts and versioned
Parquet snapshots are maintained under `scripts/data` and `data/datasets`.

1. Choose the relevant frontend, backend or engine directory.
2. Keep changes focused and document setup commands when adding runnable code.
3. Add dependencies and lockfiles with the implementation that needs them.
4. Validate changes using the relevant checks once tooling exists.
5. Keep dataset provenance and simulation assumptions explicit.
6. Never commit secrets, transient downloads, generated model files or local outputs.
   Approved dataset snapshots belong in `data/datasets`, with Git LFS tracking,
   upstream attribution and provenance manifests.

Small, reviewed audit reports may be committed under `data/reports`; transient
logs and large experiment outputs remain local.

Use notebooks for exploration and move reusable logic into the engine. Use
`data/sample` only for small, clearly labelled synthetic fixtures.
