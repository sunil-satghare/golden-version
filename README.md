# Golden Version

**Shift vulnerability resolution left** — continuously curate golden package versions, publish them to Artifactory, and let business application teams subscribe so every app stays up to date.

```text
  Upstream packages
        │
        ▼
  ┌─────────────────┐     policy gate      ┌──────────────────────┐
  │ Golden Curation │ ───────────────────► │ Artifactory          │
  │ scan → promote  │   no crit/high       │ libs-golden-local    │
  └─────────────────┘                      │ npm-golden-local     │
                                           │ pypi-golden-local    │
                                           │ go-golden-local      │
                                           └──────────┬───────────┘
                                                      │ subscribe
                              ┌───────────────────────┼──────────────┐
                              ▼                       ▼              ▼
                        payments-api            checkout-web   risk-scoring
```

## Quick start

```bash
# Terminal 1 — API
cd backend
pip install -r requirements.txt
PYTHONPATH=. uvicorn app.main:app --reload --port 8000

# Terminal 2 — Dashboard
cd frontend
npm install
npm run dev
```

Or: `./scripts/start-demo.sh`

| Surface | URL |
|---|---|
| Dashboard | http://localhost:5173 |
| API | http://localhost:8000 |
| OpenAPI | http://localhost:8000/docs |
| CLI demo | `./demo/run-demo.sh` |

## Hackathon story

See [`demo/PITCH.md`](demo/PITCH.md) for the 90-second pitch.

**Problem:** App teams discover CVEs late and each remediates the same libraries in isolation (MTTR ≈ weeks).

**Solution:**
1. Platform team maintains a **golden catalog** of approved package versions.
2. A pipeline continuously **scans, gates, promotes, and publishes** to Artifactory.
3. Business apps **subscribe** to golden repos and **auto-sync** dependency pins.

**Impact (demo model):** vulns prevented before app CI · MTTR **21 days → 6.5 hours** · ~78% shift-left coverage.

## Live demo controls

On the dashboard:
- **Run live demo** — inject a CVE → promote patched golden → sync subscribers
- **Inject CVE / Promote** per package in the catalog
- **Sync all** subscribers from Artifactory golden versions

## Repository layout

```text
backend/           FastAPI curation engine + Artifactory mock + subscriptions
frontend/          Hackathon dashboard
consumer-apps/     Example business apps pointed at golden registries
demo/              Pitch + CLI walkthrough
scripts/           start-demo.sh, sync-consumer.sh
tests/             API & curation tests
```

## Consumer subscription examples

- Maven: `consumer-apps/payments-api/pom.xml` → `libs-golden-local`
- npm: `consumer-apps/checkout-web/.npmrc` → `npm-golden-local`
- PyPI: `consumer-apps/risk-scoring-service/requirements.golden.txt` → `pypi-golden-local`

Sync a consumer from the API:

```bash
./scripts/sync-consumer.sh checkout-web
```

## API highlights

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/packages` | Golden catalog |
| POST | `/api/pipeline/scan` | Re-score / find candidates |
| POST | `/api/pipeline/promote` | Promote + publish to Artifactory |
| POST | `/api/pipeline/inject-cve/{id}` | Demo: simulate new advisory |
| GET | `/api/artifactory/repos` | Golden repo layout + consume hints |
| POST | `/api/subscriptions/sync-all` | Push golden versions to apps |

## Tests

```bash
cd backend && pip install -r requirements.txt pytest
cd .. && PYTHONPATH=backend python -m pytest tests -q
```
