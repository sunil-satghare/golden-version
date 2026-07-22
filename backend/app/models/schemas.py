from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Ecosystem(str, Enum):
    MAVEN = "maven"
    NPM = "npm"
    PYPI = "pypi"
    GO = "go"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


class PackageStatus(str, Enum):
    CANDIDATE = "candidate"
    SCANNING = "scanning"
    GOLDEN = "golden"
    SUPERSEDED = "superseded"
    BLOCKED = "blocked"


class Vulnerability(BaseModel):
    id: str
    cve: str
    severity: Severity
    summary: str
    fixed_in: Optional[str] = None
    published: Optional[str] = None


class PackageVersion(BaseModel):
    version: str
    published_at: str
    vulnerabilities: list[Vulnerability] = Field(default_factory=list)
    is_latest: bool = False
    risk_score: float = 0.0


class GoldenPackage(BaseModel):
    id: str
    name: str
    ecosystem: Ecosystem
    description: str
    golden_version: str
    previous_golden: Optional[str] = None
    status: PackageStatus
    risk_score: float
    vulnerability_count: int = 0
    last_scanned: datetime
    last_promoted: Optional[datetime] = None
    artifactory_path: Optional[str] = None
    subscribers: int = 0
    changelog: Optional[str] = None
    versions: list[PackageVersion] = Field(default_factory=list)


class Subscription(BaseModel):
    id: str
    app_name: str
    team: str
    ecosystem: Ecosystem
    packages: list[str]
    auto_update: bool = True
    last_synced: Optional[datetime] = None
    sync_status: str = "healthy"
    drift_count: int = 0


class ArtifactoryArtifact(BaseModel):
    path: str
    package_name: str
    version: str
    ecosystem: Ecosystem
    sha256: str
    size_bytes: int
    uploaded_at: datetime
    is_golden: bool = True
    download_url: str


class PipelineRun(BaseModel):
    id: str
    stage: str
    status: str
    package_name: Optional[str] = None
    message: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    duration_ms: Optional[int] = None


class MetricsSnapshot(BaseModel):
    golden_packages: int
    active_subscribers: int
    vulns_prevented_30d: int
    avg_time_to_golden_hours: float
    packages_updated_24h: int
    artifactory_artifacts: int
    shift_left_coverage_pct: float
    mttr_before_days: float
    mttr_after_hours: float


class SyncResult(BaseModel):
    app_name: str
    updated: list[dict]
    already_current: list[str]
    blocked: list[dict]
    artifactory_repo: str
    synced_at: datetime


class PromoteRequest(BaseModel):
    package_id: str
    target_version: Optional[str] = None
    force: bool = False


class SubscribeRequest(BaseModel):
    app_name: str
    team: str
    ecosystem: Ecosystem
    packages: list[str]
    auto_update: bool = True
