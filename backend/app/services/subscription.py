"""Subscription sync — app teams pull golden versions into their manifests."""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.models.schemas import SubscribeRequest, SyncResult
from app.services.store import store


# Simulated current pins in consumer apps (demo state)
APP_LOCKFILES: dict[str, dict[str, str]] = {
    "payments-api": {
        "org.apache.logging.log4j:log4j-core": "2.24.3",
        "org.springframework:spring-core": "6.2.3",
        "com.fasterxml.jackson.core:jackson-databind": "2.18.2",
    },
    "checkout-web": {
        "lodash": "4.17.21",
        "axios": "1.7.9",
    },
    "risk-scoring-service": {
        "requests": "2.32.3",
        "urllib3": "2.2.2",  # drift — golden scanning newer
    },
    "edge-gateway": {
        "golang.org/x/crypto": "v0.32.0",
    },
    "legacy-billing-batch": {
        "org.apache.logging.log4j:log4j-core": "2.17.0",
        "com.fasterxml.jackson.core:jackson-databind": "2.17.2",
    },
}


def sync_subscription(subscription_id: str) -> SyncResult:
    sub = store.subscriptions.get(subscription_id)
    if not sub:
        raise ValueError(f"Subscription not found: {subscription_id}")

    lock = APP_LOCKFILES.setdefault(sub.app_name, {})
    updated: list[dict] = []
    already: list[str] = []
    blocked: list[dict] = []
    now = datetime.now(timezone.utc)

    repo = {
        "maven": "libs-golden-local",
        "npm": "npm-golden-local",
        "pypi": "pypi-golden-local",
        "go": "go-golden-local",
    }[sub.ecosystem.value]

    for name in sub.packages:
        pkg = store.find_by_name(name)
        if not pkg:
            blocked.append({"package": name, "reason": "not in golden catalog"})
            continue

        current = lock.get(name)
        if pkg.status.value == "blocked" and not sub.auto_update:
            blocked.append(
                {
                    "package": name,
                    "reason": f"golden {pkg.golden_version} blocked — awaiting patched promote",
                    "current": current,
                }
            )
            continue

        if current == pkg.golden_version:
            already.append(name)
            continue

        if not sub.auto_update and current != pkg.golden_version:
            blocked.append(
                {
                    "package": name,
                    "reason": "auto_update disabled — manual approval required",
                    "current": current,
                    "golden": pkg.golden_version,
                }
            )
            continue

        # Only sync to GOLDEN status packages (not scanning candidates)
        if pkg.status.value not in ("golden", "superseded"):
            # If scanning, keep current unless forced via auto and previous still golden path
            if pkg.status.value == "scanning":
                already.append(f"{name} (held — candidate scanning)")
                continue

        updated.append(
            {
                "package": name,
                "from": current,
                "to": pkg.golden_version,
                "artifactory": pkg.artifactory_path,
            }
        )
        lock[name] = pkg.golden_version

    sub.last_synced = now
    sub.drift_count = len(blocked) + sum(
        1
        for name in sub.packages
        if lock.get(name) != (store.find_by_name(name).golden_version if store.find_by_name(name) else None)
    )
    # recompute drift simply
    drift = 0
    for name in sub.packages:
        pkg = store.find_by_name(name)
        if pkg and lock.get(name) != pkg.golden_version:
            drift += 1
    sub.drift_count = drift
    sub.sync_status = "healthy" if drift == 0 else ("stale" if not sub.auto_update else "drift")

    store.add_event(
        "sync",
        f"{sub.app_name} synced via {repo}: {len(updated)} updated, {len(already)} current, {len(blocked)} held",
    )

    return SyncResult(
        app_name=sub.app_name,
        updated=updated,
        already_current=already,
        blocked=blocked,
        artifactory_repo=repo,
        synced_at=now,
    )


def sync_all() -> list[SyncResult]:
    results = []
    for sid in list(store.subscriptions.keys()):
        sub = store.subscriptions[sid]
        if sub.auto_update:
            results.append(sync_subscription(sid))
    return results


def create_subscription(req: SubscribeRequest) -> dict:
    sid = f"sub-{uuid4().hex[:8]}"
    from app.models.schemas import Subscription

    sub = Subscription(
        id=sid,
        app_name=req.app_name,
        team=req.team,
        ecosystem=req.ecosystem,
        packages=req.packages,
        auto_update=req.auto_update,
        last_synced=None,
        sync_status="pending_sync",
        drift_count=len(req.packages),
    )
    store.subscriptions[sid] = sub
    APP_LOCKFILES.setdefault(req.app_name, {})
    for name in req.packages:
        pkg = store.find_by_name(name)
        if pkg:
            # start drifted until first sync
            APP_LOCKFILES[req.app_name].setdefault(name, "0.0.0-unpinned")
            pkg.subscribers += 1

    store.add_event("subscribe", f"{req.team} subscribed {req.app_name} → {', '.join(req.packages)}")
    return {"subscription": sub}


def lockfile_for(app_name: str) -> dict:
    return {
        "app": app_name,
        "dependencies": APP_LOCKFILES.get(app_name, {}),
        "source": "golden-artifactory-subscription",
    }
