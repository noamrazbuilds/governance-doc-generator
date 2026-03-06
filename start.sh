#!/bin/bash
set -e

# Governance Document Generator — One-command startup
# Usage: ./start.sh

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

API_PORT="${GDG_API_PORT:-8000}"
FRONTEND_PORT="${GDG_FRONTEND_PORT:-8501}"
PIDS=()

cleanup() {
    echo ""
    echo "Shutting down..."
    for pid in "${PIDS[@]}"; do
        kill "$pid" 2>/dev/null || true
    done
    wait 2>/dev/null
    echo "Done."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies if needed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -e . --quiet
fi

# Ensure data directories exist
mkdir -p data/generated

echo "Starting API server on port $API_PORT..."
uvicorn gdg_app.main:app --host 0.0.0.0 --port "$API_PORT" &
PIDS+=($!)

# Wait for API to be ready
echo "Waiting for API..."
for i in $(seq 1 30); do
    if curl -s "http://localhost:$API_PORT/api/health" >/dev/null 2>&1; then
        echo "API is ready."
        break
    fi
    sleep 1
done

echo "Starting frontend on port $FRONTEND_PORT..."
GDG_API_URL="http://localhost:$API_PORT" \
    streamlit run gdg_frontend/app.py \
    --server.port "$FRONTEND_PORT" \
    --server.headless true \
    --browser.gatherUsageStats false &
PIDS+=($!)

sleep 2

# Open browser
URL="http://localhost:$FRONTEND_PORT"
echo ""
echo "========================================="
echo "  Governance Document Generator"
echo "  Frontend: $URL"
echo "  API docs: http://localhost:$API_PORT/docs"
echo "========================================="
echo ""
echo "Press Ctrl+C to stop all services."

if command -v open >/dev/null 2>&1; then
    open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL"
fi

wait
