"""In-memory store for the hackathon demo (resets on restart)."""
from __future__ import annotations

import copy
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.data.seed import SEED_PACKAGES, SEED_SUBSCRIPTIONS
from app.models.schemas import (
    ArtifactoryArtifact,
    Ecosystem,
    GoldenPackage,
    MetricsSnapshot,
    PackageStatus,
    PipelineRun,
    Subscription,
)


class Store:
    def __init__(self) -> None:
        self.packages: dict[str, GoldenPackage] = {
            p.id: copy.deepcopy(p) for p in SEED_PACKAGES
        }
        self.subscriptions: dict[str, Subscription] = {
            s.id: copy.deepcopy(s) for s in SEED_SUBSCRIPTIONS
        }
        self.artifacts: list[ArtifactoryArtifact] = []
        self.pipeline: list[PipelineRun] = []
        self.events: list[dict] = []
        self._seed_artifacts()
        self._seed_pipeline()
        self._seed_events()

    def _seed_artifacts(self) -> None:
        now = datetime.now(timezone.utc)
        for pkg in self.packages.values():
            if pkg.status == PackageStatus.GOLDEN and pkg.artifactory_path:
                self.artifacts.append(
                    ArtifactoryArtifact(
                        path=pkg.artifactory_path,
                        package_name=pkg.name,
                        version=pkg.golden_version,
                        ecosystem=pkg.ecosystem,
                        sha256=f"sha256:{uuid4().hex}",
                        size_bytes=120_000 + abs(hash(pkg.name)) % 900_000,
                        uploaded_at=pkg.last_promoted or now,
                        is_golden=True,
                        download_url=f"https://artifactory.example.local/{pkg.artifactory_path}",
                    )
                )

    def _seed_pipeline(self) -> None:
        now = datetime.now(timezone.utc)
        stages = [
            ("Discover upstream releases", "completed", "Found 3 new versions across Maven/npm/PyPI"),
            ("OSV + NVD vulnerability scan", "completed", "Scanned 8 golden candidates — 1 medium advisory"),
            ("Policy gate (no critical/high)", "completed", "urllib3@2.3.0 held for review"),
            ("Promote & sign golden build", "running", "Promoting axios@1.7.9 metadata refresh"),
            ("Publish to Artifactory golden repos", "queued", "Awaiting promote stage"),
            ("Notify subscribers / open sync PRs", "queued", "5 apps subscribed to affected packages"),
        ]
        for i, (stage, status, message) in enumerate(stages):
            self.pipeline.append(
                PipelineRun(
                    id=f"pipe-{i+1}",
                    stage=stage,
                    status=status,
                    package_name="axios" if "axios" in message.lower() else None,
                    message=message,
                    started_at=now,
                    finished_at=now if status == "completed" else None,
                    duration_ms=1200 + i * 800 if status == "completed" else None,
                )
            )

    def _seed_events(self) -> None:
        now = datetime.now(timezone.utc).isoformat()
        self.events = [
            {
                "ts": now,
                "type": "promote",
                "message": "Promoted org.springframework:spring-core@6.2.3 → golden",
            },
            {
                "ts": now,
                "type": "publish",
                "message": "Published lodash@4.17.21 to npm-golden-local",
            },
            {
                "ts": now,
                "type": "sync",
                "message": "checkout-web synced axios → 1.7.9 (0 drift)",
            },
            {
                "ts": now,
                "type": "alert",
                "message": "risk-scoring-service drifted: urllib3 still on 2.2.2 while candidate scanning",
            },
            {
                "ts": now,
                "type": "block",
                "message": "Blocked log4j-core@2.14.1 — CRITICAL CVE-2021-44228",
            },
        ]

    def metrics(self) -> MetricsSnapshot:
        golden = sum(1 for p in self.packages.values() if p.status == PackageStatus.GOLDEN)
        return MetricsSnapshot(
            golden_packages=golden,
            active_subscribers=len(self.subscriptions),
            vulns_prevented_30d=47,
            avg_time_to_golden_hours=6.5,
            packages_updated_24h=3,
            artifactory_artifacts=len(self.artifacts),
            shift_left_coverage_pct=78.0,
            mttr_before_days=21.0,
            mttr_after_hours=6.5,
        )

    def get_package(self, package_id: str) -> Optional[GoldenPackage]:
        return self.packages.get(package_id)

    def find_by_name(self, name: str) -> Optional[GoldenPackage]:
        for p in self.packages.values():
            if p.name == name:
                return p
        return None

    def packages_by_ecosystem(self, ecosystem: Optional[Ecosystem] = None) -> list[GoldenPackage]:
        items = list(self.packages.values())
        if ecosystem:
            items = [p for p in items if p.ecosystem == ecosystem]
        return sorted(items, key=lambda p: p.name)

    def add_event(self, event_type: str, message: str) -> None:
        self.events.insert(
            0,
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "type": event_type,
                "message": message,
            },
        )
        self.events = self.events[:50]


store = Store()
