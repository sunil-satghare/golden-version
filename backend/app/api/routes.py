from fastapi import APIRouter, HTTPException

from app.models.schemas import PromoteRequest, SubscribeRequest
from app.services import artifactory, curation, subscription
from app.services.store import store

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "service": "golden-version"}


@router.get("/metrics")
def metrics():
    return store.metrics()


@router.get("/packages")
def list_packages(ecosystem: str | None = None):
    from app.models.schemas import Ecosystem

    eco = Ecosystem(ecosystem) if ecosystem else None
    return store.packages_by_ecosystem(eco)


@router.get("/packages/{package_id}")
def get_package(package_id: str):
    pkg = store.get_package(package_id)
    if not pkg:
        raise HTTPException(404, "Package not found")
    return pkg


@router.post("/pipeline/scan")
def scan(package_id: str | None = None):
    return {"results": curation.run_scan(package_id)}


@router.post("/pipeline/promote")
def promote(req: PromoteRequest):
    try:
        return curation.promote_package(req)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@router.post("/pipeline/inject-cve/{package_id}")
def inject_cve(package_id: str):
    """Demo dramatization: inject CVE → show promote path."""
    try:
        return curation.simulate_new_cve(package_id)
    except ValueError as e:
        raise HTTPException(404, str(e)) from e


@router.get("/pipeline")
def pipeline():
    return store.pipeline[:20]


@router.get("/events")
def events():
    return store.events


@router.get("/artifactory/repos")
def repos():
    return artifactory.list_repos()


@router.get("/artifactory/artifacts")
def artifacts(golden_only: bool = False):
    return artifactory.list_artifacts(golden_only)


@router.get("/artifactory/tree")
def tree():
    return artifactory.repo_tree()


@router.get("/subscriptions")
def list_subscriptions():
    return list(store.subscriptions.values())


@router.post("/subscriptions")
def subscribe(req: SubscribeRequest):
    return subscription.create_subscription(req)


@router.post("/subscriptions/{subscription_id}/sync")
def sync_one(subscription_id: str):
    try:
        return subscription.sync_subscription(subscription_id)
    except ValueError as e:
        raise HTTPException(404, str(e)) from e


@router.post("/subscriptions/sync-all")
def sync_all():
    return subscription.sync_all()


@router.get("/apps/{app_name}/lockfile")
def lockfile(app_name: str):
    return subscription.lockfile_for(app_name)


@router.get("/story")
def story():
    """Narrative payload for the hackathon demo pitch."""
    m = store.metrics()
    return {
        "title": "Golden Version — Shift Vulnerability Resolution Left",
        "problem": [
            "App teams discover CVEs late — in production scanners or after incidents.",
            "Each team independently races to patch the same libraries.",
            "Mean time to remediate often measured in weeks.",
        ],
        "solution": [
            "A central platform team continuously curates golden package versions.",
            "Every golden build is scanned, policy-gated, signed, and published to Artifactory.",
            "Business apps subscribe to golden repos and stay continuously up to date.",
        ],
        "flow": [
            "1. Discover new upstream releases",
            "2. Scan with OSV / NVD / SCA",
            "3. Policy gate — no critical/high allowed into golden",
            "4. Promote & sign → publish to Artifactory golden-* repos",
            "5. Subscribers auto-sync manifests from golden catalog",
        ],
        "impact": {
            "vulns_prevented_30d": m.vulns_prevented_30d,
            "mttr_before_days": m.mttr_before_days,
            "mttr_after_hours": m.mttr_after_hours,
            "shift_left_coverage_pct": m.shift_left_coverage_pct,
            "golden_packages": m.golden_packages,
            "active_subscribers": m.active_subscribers,
        },
    }
