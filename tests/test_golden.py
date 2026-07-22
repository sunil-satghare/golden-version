"""Tests for golden curation & subscription sync."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import PromoteRequest
from app.services import curation
from app.services.store import store


client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_packages_seeded():
    r = client.get("/api/packages")
    assert r.status_code == 200
    pkgs = r.json()
    assert len(pkgs) >= 5
    assert any(p["status"] == "golden" for p in pkgs)


def test_scan_and_metrics():
    r = client.post("/api/pipeline/scan")
    assert r.status_code == 200
    assert "results" in r.json()
    m = client.get("/api/metrics").json()
    assert m["golden_packages"] >= 1
    assert m["mttr_after_hours"] < m["mttr_before_days"] * 24


def test_promote_publishes_artifact():
    pkg = next(p for p in store.packages.values() if p.name == "axios")
    before = len(store.artifacts)
    result = curation.promote_package(PromoteRequest(package_id=pkg.id, target_version=pkg.golden_version))
    assert result["artifact"].is_golden
    assert len(store.artifacts) >= before
    assert "axios" in result["artifact"].path


def test_inject_cve_then_promote():
    pkg = next(p for p in store.packages.values() if p.name == "lodash")
    injected = curation.simulate_new_cve(pkg.id)
    assert injected["cve"].severity.value == "high"
    candidate = injected["candidate"]
    assert candidate
    promoted = curation.promote_package(PromoteRequest(package_id=pkg.id, target_version=candidate))
    assert promoted["package"].golden_version == candidate
    assert promoted["package"].status.value == "golden"


def test_subscription_sync():
    r = client.post("/api/subscriptions/sync-all")
    assert r.status_code == 200
    results = r.json()
    assert isinstance(results, list)
    assert all("app_name" in x for x in results)


def test_artifactory_repos():
    r = client.get("/api/artifactory/repos")
    assert r.status_code == 200
    repos = r.json()
    names = {x["name"] for x in repos}
    assert "libs-golden-local" in names
    assert "npm-golden-local" in names


def test_story_endpoint():
    r = client.get("/api/story")
    assert r.status_code == 200
    body = r.json()
    assert "Shift" in body["title"] or "shift" in body["title"].lower()
    assert len(body["flow"]) >= 5
