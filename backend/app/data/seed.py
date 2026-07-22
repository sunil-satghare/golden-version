"""Seed catalog: popular packages with realistic CVE history for the demo."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.models.schemas import (
    Ecosystem,
    GoldenPackage,
    PackageStatus,
    PackageVersion,
    Severity,
    Subscription,
    Vulnerability,
)

NOW = datetime.now(timezone.utc)


def _v(
    version: str,
    days_ago: int,
    vulns: list[Vulnerability] | None = None,
    latest: bool = False,
) -> PackageVersion:
    vulns = vulns or []
    score = sum(
        {"critical": 10, "high": 7, "medium": 4, "low": 1, "none": 0}[v.severity.value]
        for v in vulns
    )
    return PackageVersion(
        version=version,
        published_at=(NOW - timedelta(days=days_ago)).isoformat(),
        vulnerabilities=vulns,
        is_latest=latest,
        risk_score=float(score),
    )


SEED_PACKAGES: list[GoldenPackage] = [
    GoldenPackage(
        id="pkg-log4j",
        name="org.apache.logging.log4j:log4j-core",
        ecosystem=Ecosystem.MAVEN,
        description="Apache Log4j 2 — enterprise Java logging (classic Log4Shell story)",
        golden_version="2.24.3",
        previous_golden="2.23.1",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(hours=2),
        last_promoted=NOW - timedelta(days=3),
        artifactory_path="libs-golden-local/org/apache/logging/log4j/log4j-core/2.24.3/",
        subscribers=14,
        changelog="Promoted 2.24.3 after CVE-2021-44228 lineage cleared; no open criticals.",
        versions=[
            _v(
                "2.14.1",
                1400,
                [
                    Vulnerability(
                        id="OSV-2021-44228",
                        cve="CVE-2021-44228",
                        severity=Severity.CRITICAL,
                        summary="Log4Shell remote code execution via JNDI lookup",
                        fixed_in="2.17.0",
                        published="2021-12-10",
                    ),
                    Vulnerability(
                        id="OSV-2021-45046",
                        cve="CVE-2021-45046",
                        severity=Severity.CRITICAL,
                        summary="Incomplete fix for Log4Shell in certain configs",
                        fixed_in="2.17.0",
                        published="2021-12-14",
                    ),
                ],
            ),
            _v("2.17.0", 1200, []),
            _v("2.23.1", 90, []),
            _v("2.24.3", 12, [], latest=True),
        ],
    ),
    GoldenPackage(
        id="pkg-spring",
        name="org.springframework:spring-core",
        ecosystem=Ecosystem.MAVEN,
        description="Spring Framework core — dependency injection & utilities",
        golden_version="6.2.3",
        previous_golden="6.1.14",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(hours=1),
        last_promoted=NOW - timedelta(days=5),
        artifactory_path="libs-golden-local/org/springframework/spring-core/6.2.3/",
        subscribers=22,
        changelog="Spring6 LTS golden line; Spring4Shell-class issues not present.",
        versions=[
            _v(
                "5.3.18",
                800,
                [
                    Vulnerability(
                        id="OSV-2022-22965",
                        cve="CVE-2022-22965",
                        severity=Severity.CRITICAL,
                        summary="Spring4Shell RCE via data binding",
                        fixed_in="5.3.18+",
                        published="2022-03-31",
                    )
                ],
            ),
            _v("6.1.14", 60, []),
            _v("6.2.3", 8, [], latest=True),
        ],
    ),
    GoldenPackage(
        id="pkg-lodash",
        name="lodash",
        ecosystem=Ecosystem.NPM,
        description="Lodash utility library — widely used across Node/frontend apps",
        golden_version="4.17.21",
        previous_golden="4.17.20",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(hours=4),
        last_promoted=NOW - timedelta(days=40),
        artifactory_path="npm-golden-local/lodash/-/lodash-4.17.21.tgz",
        subscribers=31,
        changelog="Prototype pollution fixes landed; 4.17.21 is golden.",
        versions=[
            _v(
                "4.17.15",
                1500,
                [
                    Vulnerability(
                        id="OSV-2020-8203",
                        cve="CVE-2020-8203",
                        severity=Severity.HIGH,
                        summary="Prototype pollution in zipObjectDeep",
                        fixed_in="4.17.16",
                        published="2020-07-15",
                    )
                ],
            ),
            _v(
                "4.17.20",
                900,
                [
                    Vulnerability(
                        id="OSV-2021-23337",
                        cve="CVE-2021-23337",
                        severity=Severity.HIGH,
                        summary="Command injection via template",
                        fixed_in="4.17.21",
                        published="2021-02-15",
                    )
                ],
            ),
            _v("4.17.21", 700, [], latest=True),
        ],
    ),
    GoldenPackage(
        id="pkg-axios",
        name="axios",
        ecosystem=Ecosystem.NPM,
        description="Promise-based HTTP client for browser and Node.js",
        golden_version="1.7.9",
        previous_golden="1.6.8",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(minutes=45),
        last_promoted=NOW - timedelta(days=2),
        artifactory_path="npm-golden-local/axios/-/axios-1.7.9.tgz",
        subscribers=28,
        changelog="SSRF / DoS advisories addressed in 1.7.x line.",
        versions=[
            _v(
                "1.6.0",
                400,
                [
                    Vulnerability(
                        id="OSV-2023-45857",
                        cve="CVE-2023-45857",
                        severity=Severity.MEDIUM,
                        summary="CSRF token exposure in cookies",
                        fixed_in="1.6.1",
                        published="2023-11-08",
                    )
                ],
            ),
            _v(
                "1.6.8",
                120,
                [
                    Vulnerability(
                        id="OSV-2024-39338",
                        cve="CVE-2024-39338",
                        severity=Severity.HIGH,
                        summary="SSRF due to absolute URL bypass",
                        fixed_in="1.7.4",
                        published="2024-08-12",
                    )
                ],
            ),
            _v("1.7.9", 20, [], latest=True),
        ],
    ),
    GoldenPackage(
        id="pkg-requests",
        name="requests",
        ecosystem=Ecosystem.PYPI,
        description="Python HTTP for Humans — default HTTP client for many services",
        golden_version="2.32.3",
        previous_golden="2.31.0",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(hours=3),
        last_promoted=NOW - timedelta(days=10),
        artifactory_path="pypi-golden-local/requests/2.32.3/",
        subscribers=19,
        changelog="Proxy-authorization leak fixed; 2.32.3 golden.",
        versions=[
            _v(
                "2.31.0",
                400,
                [
                    Vulnerability(
                        id="OSV-2023-32681",
                        cve="CVE-2023-32681",
                        severity=Severity.MEDIUM,
                        summary="Proxy-Authorization header leak to destination",
                        fixed_in="2.32.0",
                        published="2023-05-22",
                    )
                ],
            ),
            _v("2.32.3", 30, [], latest=True),
        ],
    ),
    GoldenPackage(
        id="pkg-urllib3",
        name="urllib3",
        ecosystem=Ecosystem.PYPI,
        description="HTTP client underpinning requests and many Python SDKs",
        golden_version="2.2.2",
        previous_golden="1.26.18",
        status=PackageStatus.SCANNING,
        risk_score=4.0,
        vulnerability_count=1,
        last_scanned=NOW - timedelta(minutes=10),
        last_promoted=NOW - timedelta(days=20),
        artifactory_path="pypi-golden-local/urllib3/2.2.2/",
        subscribers=19,
        changelog="Candidate 2.3.0 under golden gate — medium advisory under review; golden stays 2.2.2.",
        versions=[
            _v(
                "1.26.18",
                500,
                [
                    Vulnerability(
                        id="OSV-2023-45803",
                        cve="CVE-2023-45803",
                        severity=Severity.MEDIUM,
                        summary="Request body not stripped after redirect",
                        fixed_in="1.26.18 / 2.0.7",
                        published="2023-10-17",
                    )
                ],
            ),
            _v("2.2.2", 80, []),
            _v(
                "2.3.0",
                5,
                [
                    Vulnerability(
                        id="OSV-DEMO-2026-001",
                        cve="CVE-2026-DEMO01",
                        severity=Severity.MEDIUM,
                        summary="Demo advisory: redirect handling edge case (simulated)",
                        fixed_in=None,
                        published="2026-07-18",
                    )
                ],
                latest=True,
            ),
        ],
    ),
    GoldenPackage(
        id="pkg-jackson",
        name="com.fasterxml.jackson.core:jackson-databind",
        ecosystem=Ecosystem.MAVEN,
        description="Jackson databind — JSON serialization for Java services",
        golden_version="2.18.2",
        previous_golden="2.17.2",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(hours=6),
        last_promoted=NOW - timedelta(days=7),
        artifactory_path="libs-golden-local/com/fasterxml/jackson/core/jackson-databind/2.18.2/",
        subscribers=17,
        changelog="Polymorphic deserialization CVEs closed on current golden.",
        versions=[
            _v(
                "2.12.6",
                1000,
                [
                    Vulnerability(
                        id="OSV-2020-36518",
                        cve="CVE-2020-36518",
                        severity=Severity.HIGH,
                        summary="Java StackOverflow via deeply nested objects",
                        fixed_in="2.12.6.1",
                        published="2022-03-11",
                    )
                ],
            ),
            _v("2.17.2", 100, []),
            _v("2.18.2", 15, [], latest=True),
        ],
    ),
    GoldenPackage(
        id="pkg-golang-crypto",
        name="golang.org/x/crypto",
        ecosystem=Ecosystem.GO,
        description="Go extended crypto packages used across microservices",
        golden_version="v0.32.0",
        previous_golden="v0.28.0",
        status=PackageStatus.GOLDEN,
        risk_score=0.0,
        vulnerability_count=0,
        last_scanned=NOW - timedelta(hours=5),
        last_promoted=NOW - timedelta(days=4),
        artifactory_path="go-golden-local/golang.org/x/crypto/@v/v0.32.0.mod",
        subscribers=9,
        changelog="SSH / TLS advisories addressed; v0.32.0 golden.",
        versions=[
            _v(
                "v0.17.0",
                400,
                [
                    Vulnerability(
                        id="OSV-2023-48795",
                        cve="CVE-2023-48795",
                        severity=Severity.MEDIUM,
                        summary="Terrapin prefix truncation against SSH",
                        fixed_in="v0.17.0+",
                        published="2023-12-18",
                    )
                ],
            ),
            _v("v0.28.0", 90, []),
            _v("v0.32.0", 10, [], latest=True),
        ],
    ),
]


SEED_SUBSCRIPTIONS: list[Subscription] = [
    Subscription(
        id="sub-payments",
        app_name="payments-api",
        team="Payments Platform",
        ecosystem=Ecosystem.MAVEN,
        packages=[
            "org.apache.logging.log4j:log4j-core",
            "org.springframework:spring-core",
            "com.fasterxml.jackson.core:jackson-databind",
        ],
        auto_update=True,
        last_synced=NOW - timedelta(hours=6),
        sync_status="healthy",
        drift_count=0,
    ),
    Subscription(
        id="sub-checkout",
        app_name="checkout-web",
        team="Digital Experience",
        ecosystem=Ecosystem.NPM,
        packages=["lodash", "axios"],
        auto_update=True,
        last_synced=NOW - timedelta(hours=3),
        sync_status="healthy",
        drift_count=0,
    ),
    Subscription(
        id="sub-risk",
        app_name="risk-scoring-service",
        team="Risk & Fraud",
        ecosystem=Ecosystem.PYPI,
        packages=["requests", "urllib3"],
        auto_update=True,
        last_synced=NOW - timedelta(days=2),
        sync_status="drift",
        drift_count=1,
    ),
    Subscription(
        id="sub-gateway",
        app_name="edge-gateway",
        team="Platform SRE",
        ecosystem=Ecosystem.GO,
        packages=["golang.org/x/crypto"],
        auto_update=True,
        last_synced=NOW - timedelta(hours=12),
        sync_status="healthy",
        drift_count=0,
    ),
    Subscription(
        id="sub-legacy",
        app_name="legacy-billing-batch",
        team="Billing Ops",
        ecosystem=Ecosystem.MAVEN,
        packages=[
            "org.apache.logging.log4j:log4j-core",
            "com.fasterxml.jackson.core:jackson-databind",
        ],
        auto_update=False,
        last_synced=NOW - timedelta(days=45),
        sync_status="stale",
        drift_count=2,
    ),
]
