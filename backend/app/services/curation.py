"""Golden curation engine — scan, score, promote, and gate package versions."""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.models.schemas import (
    ArtifactoryArtifact,
    PackageStatus,
    PipelineRun,
    PromoteRequest,
    Severity,
)
from app.services.store import store

SEVERITY_WEIGHT = {
    Severity.CRITICAL: 10.0,
    Severity.HIGH: 7.0,
    Severity.MEDIUM: 4.0,
    Severity.LOW: 1.0,
    Severity.NONE: 0.0,
}


def score_version(vulns) -> float:
    return float(sum(SEVERITY_WEIGHT[v.severity] for v in vulns))


def select_golden_candidate(pkg) -> str | None:
    """Pick the newest version with no critical/high vulns."""
    ranked = sorted(pkg.versions, key=lambda v: v.published_at, reverse=True)
    for ver in ranked:
        has_blocking = any(
            v.severity in (Severity.CRITICAL, Severity.HIGH) for v in ver.vulnerabilities
        )
        if not has_blocking:
            return ver.version
    return None


def run_scan(package_id: str | None = None) -> list[dict]:
    """Re-score packages and update status (demo scan cycle)."""
    targets = (
        [store.packages[package_id]]
        if package_id and package_id in store.packages
        else list(store.packages.values())
    )
    results = []
    now = datetime.now(timezone.utc)

    for pkg in targets:
        for ver in pkg.versions:
            ver.risk_score = score_version(ver.vulnerabilities)

        candidate = select_golden_candidate(pkg)
        golden_ver = next((v for v in pkg.versions if v.version == pkg.golden_version), None)
        candidate_ver = next((v for v in pkg.versions if v.version == candidate), None)

        pkg.last_scanned = now
        if candidate_ver:
            pkg.vulnerability_count = len(candidate_ver.vulnerabilities)
            pkg.risk_score = candidate_ver.risk_score

        if candidate and candidate != pkg.golden_version:
            # Newer safe version available → mark scanning / ready to promote
            blocking = any(
                v.severity in (Severity.CRITICAL, Severity.HIGH)
                for v in (candidate_ver.vulnerabilities if candidate_ver else [])
            )
            if blocking:
                pkg.status = PackageStatus.BLOCKED
            elif candidate_ver and candidate_ver.vulnerabilities:
                pkg.status = PackageStatus.SCANNING
            else:
                pkg.status = PackageStatus.CANDIDATE
            msg = f"Scan {pkg.name}: candidate {candidate} (current golden {pkg.golden_version})"
        else:
            if golden_ver and not golden_ver.vulnerabilities:
                pkg.status = PackageStatus.GOLDEN
            msg = f"Scan {pkg.name}: golden {pkg.golden_version} still best safe version"

        store.add_event("scan", msg)
        results.append(
            {
                "package_id": pkg.id,
                "name": pkg.name,
                "golden_version": pkg.golden_version,
                "candidate": candidate,
                "status": pkg.status.value,
                "risk_score": pkg.risk_score,
            }
        )

    store.pipeline.insert(
        0,
        PipelineRun(
            id=f"scan-{uuid4().hex[:8]}",
            stage="OSV + NVD vulnerability scan",
            status="completed",
            message=f"Scanned {len(results)} packages",
            started_at=now,
            finished_at=now,
            duration_ms=1800,
        ),
    )
    return results


def promote_package(req: PromoteRequest) -> dict:
    """Promote a version to golden and publish to Artifactory."""
    pkg = store.get_package(req.package_id)
    if not pkg:
        raise ValueError(f"Package not found: {req.package_id}")

    target = req.target_version or select_golden_candidate(pkg)
    if not target:
        raise ValueError("No safe candidate version available")

    ver = next((v for v in pkg.versions if v.version == target), None)
    if not ver:
        raise ValueError(f"Version {target} not found for {pkg.name}")

    blocking = [
        v for v in ver.vulnerabilities if v.severity in (Severity.CRITICAL, Severity.HIGH)
    ]
    if blocking and not req.force:
        raise ValueError(
            f"Cannot promote {pkg.name}@{target}: blocking vulns {[b.cve for b in blocking]}"
        )

    previous = pkg.golden_version
    now = datetime.now(timezone.utc)

    # Supersede previous golden artifact tracking
    for art in store.artifacts:
        if art.package_name == pkg.name and art.is_golden:
            art.is_golden = False

    repo = {
        "maven": "libs-golden-local",
        "npm": "npm-golden-local",
        "pypi": "pypi-golden-local",
        "go": "go-golden-local",
    }[pkg.ecosystem.value]

    if pkg.ecosystem.value == "maven":
        path = f"{repo}/{pkg.name.replace(':', '/').replace('.', '/')}/{target}/"
    elif pkg.ecosystem.value == "npm":
        path = f"{repo}/{pkg.name}/-/{pkg.name}-{target}.tgz"
    elif pkg.ecosystem.value == "pypi":
        path = f"{repo}/{pkg.name}/{target}/"
    else:
        path = f"{repo}/{pkg.name}/@v/{target}.mod"

    artifact = ArtifactoryArtifact(
        path=path,
        package_name=pkg.name,
        version=target,
        ecosystem=pkg.ecosystem,
        sha256=f"sha256:{uuid4().hex}",
        size_bytes=150_000 + abs(hash(target)) % 800_000,
        uploaded_at=now,
        is_golden=True,
        download_url=f"https://artifactory.example.local/{path}",
    )
    store.artifacts.insert(0, artifact)

    pkg.previous_golden = previous
    pkg.golden_version = target
    pkg.status = PackageStatus.GOLDEN
    pkg.last_promoted = now
    pkg.last_scanned = now
    pkg.artifactory_path = path
    pkg.vulnerability_count = len(ver.vulnerabilities)
    pkg.risk_score = ver.risk_score
    pkg.changelog = f"Promoted {target} (was {previous}) → published to {repo}"

    # Mark older versions superseded conceptually via status on package
    for other in pkg.versions:
        if other.version != target and other.version == previous:
            pass  # keep history

    # Update subscriber counts already on package; bump sync drift for auto subscribers
    for sub in store.subscriptions.values():
        if pkg.name in sub.packages:
            if sub.auto_update:
                sub.sync_status = "pending_sync"
                sub.drift_count = max(sub.drift_count, 1)
            else:
                sub.sync_status = "stale"
                sub.drift_count += 1

    store.add_event(
        "promote",
        f"Promoted {pkg.name}@{target} → golden (was {previous}) · Artifactory {repo}",
    )
    store.add_event("publish", f"Uploaded {pkg.name}@{target} to {path}")

    store.pipeline.insert(
        0,
        PipelineRun(
            id=f"promote-{uuid4().hex[:8]}",
            stage="Promote & publish to Artifactory",
            status="completed",
            package_name=pkg.name,
            message=f"{pkg.name}@{target} published to {repo}",
            started_at=now,
            finished_at=now,
            duration_ms=2400,
        ),
    )

    return {
        "package": pkg,
        "artifact": artifact,
        "previous_golden": previous,
        "message": f"{pkg.name} is now golden at {target}",
    }


def simulate_new_cve(package_id: str) -> dict:
    """Demo helper: inject a high CVE on current golden to show shift-left response."""
    from app.models.schemas import Vulnerability

    pkg = store.get_package(package_id)
    if not pkg:
        raise ValueError("Package not found")

    ver = next(v for v in pkg.versions if v.version == pkg.golden_version)
    cve = Vulnerability(
        id=f"OSV-DEMO-{uuid4().hex[:6].upper()}",
        cve=f"CVE-2026-{uuid4().hex[:4].upper()}",
        severity=Severity.HIGH,
        summary=f"Demo-injected advisory on {pkg.name}@{pkg.golden_version}",
        fixed_in=None,
        published=datetime.now(timezone.utc).date().isoformat(),
    )
    # Prefer marking an older version; if latest is golden, add vuln and find newer candidate
    # For demo drama: add vuln to golden and ensure a newer clean version exists
    ver.vulnerabilities.append(cve)
    ver.risk_score = score_version(ver.vulnerabilities)
    pkg.status = PackageStatus.BLOCKED
    pkg.risk_score = ver.risk_score
    pkg.vulnerability_count = len(ver.vulnerabilities)
    pkg.last_scanned = datetime.now(timezone.utc)

    # Create a patched candidate if none newer
    newer = [v for v in pkg.versions if v.published_at > ver.published_at]
    if not newer:
        from app.models.schemas import PackageVersion

        bump = pkg.golden_version
        # naive semver-ish bump of last segment
        parts = bump.replace("v", "").split(".")
        try:
            parts[-1] = str(int(parts[-1]) + 1)
            new_ver = ("v" if bump.startswith("v") else "") + ".".join(parts)
        except ValueError:
            new_ver = f"{bump}-golden.1"

        pkg.versions.append(
            PackageVersion(
                version=new_ver,
                published_at=datetime.now(timezone.utc).isoformat(),
                vulnerabilities=[],
                is_latest=True,
                risk_score=0.0,
            )
        )
        for v in pkg.versions:
            if v.version != new_ver:
                v.is_latest = False
        store.add_event("alert", f"New HIGH {cve.cve} on {pkg.name}@{pkg.golden_version} — patched candidate {new_ver} available")
        return {"cve": cve, "package": pkg, "candidate": new_ver}

    store.add_event("alert", f"New HIGH {cve.cve} on {pkg.name}@{pkg.golden_version}")
    return {"cve": cve, "package": pkg, "candidate": select_golden_candidate(pkg)}
