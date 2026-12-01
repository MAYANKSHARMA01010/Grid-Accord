# Backend

Reserved for the FastAPI application. This is a directory scaffold, not a runnable
API yet.

- `app/api/v1`: HTTP route handlers.
- `app/core`: settings and application infrastructure.
- `app/schemas`: validated request/response models.
- `app/services`: scenario and experiment use cases calling the engine.
- `tests`: API and service validation.

The future backend should validate inputs, call `../engine`, and return structured
schedules, warnings and evaluation results.
