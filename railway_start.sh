#!/bin/bash
set -e

# Railway runs both API and frontend in a single container.
# The PORT env var is set by Railway.

API_PORT=8000
FRONTEND_PORT="${PORT:-8501}"

mkdir -p data/generated

# Start API in background
uvicorn gdg_app.main:app --host 0.0.0.0 --port "$API_PORT" &

# Wait for API to be ready
for i in $(seq 1 30); do
    if curl -s "http://localhost:$API_PORT/api/health" >/dev/null 2>&1; then
        break
    fi
    sleep 1
done

# Start frontend on the Railway-assigned port
GDG_API_URL="http://localhost:$API_PORT" \
    exec streamlit run gdg_frontend/app.py \
    --server.port "$FRONTEND_PORT" \
    --server.headless true \
    --server.address 0.0.0.0 \
    --browser.gatherUsageStats false
