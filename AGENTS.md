# AGENTS.md

## Cursor Cloud specific instructions

Golden Version is a self-contained hackathon demo of a "shift-left" supply-chain
security platform. Two dev services, no database, no external network deps.

### Services
- Backend API — FastAPI/Uvicorn on port `8000`. All state is in-memory and
  seeded on boot (`backend/app/data/seed.py`); it resets on every restart. The
  Artifactory integration is fully mocked (`backend/app/services/artifactory.py`).
- Frontend dashboard — React 19 + Vite on port `5173`. Proxies `/api` →
  `http://127.0.0.1:8000` (`frontend/vite.config.js`), so the API must be running
  for the dashboard to show data.

Standard run/build/lint/test commands live in `README.md` and `frontend/package.json`.
Notes below cover only non-obvious caveats.

### Run (dev)
- API: `cd backend && PYTHONPATH=. python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
- UI: `cd frontend && npm run dev -- --host 127.0.0.1 --port 5173`
- `./scripts/start-demo.sh` boots both, but it also re-runs `pip install`; prefer
  starting the two services directly once deps are installed.

### Lint / test
- Frontend lint: `cd frontend && npm run lint` (oxlint).
- Backend tests: `PYTHONPATH=backend python3 -m pytest tests -q` (run from repo
  root; `PYTHONPATH=backend` is required or imports fail).

### Caveats
- pip installs to `~/.local` and its `bin` is not on `PATH`. Invoke tools via
  `python3 -m uvicorn` / `python3 -m pytest` rather than the bare `uvicorn` /
  `pytest` executables.
- Because backend state is in-memory, any demo action (inject CVE, promote, sync)
  is lost on API restart — restart the API to reset the demo to a clean state.
- The product code lives on the `cursor/golden-version-hackathon-demo-a8fa`
  branch; `main` currently contains only a placeholder `README.md`. The update
  script guards on file existence so it is a no-op on the bare `main` branch.
