FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 GRID_ACCORD_DEMO_MODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
COPY engine/requirements.txt engine/requirements.txt
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt && useradd -m -u 1000 app
COPY --chown=app:app backend/app backend/app
COPY --chown=app:app engine/src engine/src
COPY --chown=app:app configs/scenarios configs/scenarios
COPY --chown=app:app data/reports data/reports
USER app
EXPOSE 7860
CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-7860} --workers 1"]
