FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY gdg_app/ gdg_app/
COPY gdg_frontend/ gdg_frontend/

RUN pip install --no-cache-dir .

RUN mkdir -p data/generated

EXPOSE 8000

CMD ["uvicorn", "gdg_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
