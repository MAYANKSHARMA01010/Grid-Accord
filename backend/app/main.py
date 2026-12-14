"""Research API with local and bounded hosted-demo modes. Run from repo root with uvicorn backend.app.main:app."""
from fastapi import FastAPI
from backend.app.api.v1.routes import router
from backend.app.services.simulation import RunService


def create_app():
    app=FastAPI(title='Grid Accord Research API',version='0.1.0')
    app.state.runs=RunService()
    app.include_router(router,prefix='/api/v1')
    return app

app=create_app()
