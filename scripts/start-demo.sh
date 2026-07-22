#!/usr/bin/env bash
# Start Golden Version demo (API + UI)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cleanup() {
  [[ -n "${API_PID:-}" ]] && kill "$API_PID" 2>/dev/null || true
  [[ -n "${UI_PID:-}" ]] && kill "$UI_PID" 2>/dev/null || true
}
trap cleanup EXIT

echo "▶ Installing backend deps..."
python3 -m pip install -q -r "$ROOT/backend/requirements.txt" pytest httpx

echo "▶ Starting API on :8000"
cd "$ROOT/backend"
PYTHONPATH=. uvicorn app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

echo "▶ Starting UI on :5173"
cd "$ROOT/frontend"
npm run dev -- --host 127.0.0.1 --port 5173 &
UI_PID=$!

sleep 2
echo
echo "════════════════════════════════════════"
echo "  Dashboard:  http://127.0.0.1:5173"
echo "  API:        http://127.0.0.1:8000"
echo "  API docs:   http://127.0.0.1:8000/docs"
echo "  Demo CLI:   ./demo/run-demo.sh"
echo "════════════════════════════════════════"
echo "Press Ctrl+C to stop"

wait
