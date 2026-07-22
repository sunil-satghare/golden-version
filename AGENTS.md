# Golden Version

Hackathon demo for shift-left vulnerability resolution: a FastAPI curation engine
(with an Artifactory mock + subscription sync) plus a Vite/React dashboard.

## Cursor Cloud specific instructions

### Repo layout / branch note
- The product code lives under `backend/` (FastAPI) and `frontend/` (Vite + React 19).
  `consumer-apps/`, `demo/`, `scripts/`, and `tests/` support the demo.
- Standard run/test commands are documented in `README.md`; the notes below only
  capture the non-obvious Cursor Cloud caveats.

### Services
| Service | Dir | Dev command | Port |
|---|---|---|---|
| API (FastAPI) | `backend/` | `PYTHONPATH=. python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload` | 8000 |
| Dashboard (Vite) | `frontend/` | `npm run dev -- --host 127.0.0.1 --port 5173` | 5173 |

Both can be started together with `./scripts/start-demo.sh`.

### Non-obvious caveats
- Python deps install to the user site (`~/.local`), and `~/.local/bin` is **not on
  PATH**. Invoke console tools via the module form (`python3 -m uvicorn ...`,
  `python3 -m pytest ...`) instead of the bare `uvicorn` / `pytest` executables.
- The backend must be run with `PYTHONPATH` pointing at `backend/` (the app uses
  absolute `app.*` imports). Run uvicorn from inside `backend/` with `PYTHONPATH=.`,
  or from the repo root with `PYTHONPATH=backend`.
- Tests live at repo root, not under `backend/`: `PYTHONPATH=backend python3 -m pytest tests -q`.
- The Vite dev server proxies `/api` to `http://127.0.0.1:8000`, so start the API
  before (or alongside) the dashboard or API calls from the UI will fail.
- State is in-memory (see `backend/app/services/store.py` + `data/seed.py`); it resets
  on API restart, and demo actions (inject CVE / promote) mutate it in place.

### Lint / build (frontend)
- Lint: `cd frontend && npm run lint` (oxlint).
- Build: `cd frontend && npm run build`.
