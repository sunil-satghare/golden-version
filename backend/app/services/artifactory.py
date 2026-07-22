"""Artifactory integration — golden repo layout + publish helpers (demo mock)."""
from __future__ import annotations

from app.models.schemas import Ecosystem
from app.services.store import store

REPO_MAP = {
    Ecosystem.MAVEN: "libs-golden-local",
    Ecosystem.NPM: "npm-golden-local",
    Ecosystem.PYPI: "pypi-golden-local",
    Ecosystem.GO: "go-golden-local",
}


def list_repos() -> list[dict]:
    repos = []
    for eco, name in REPO_MAP.items():
        arts = [a for a in store.artifacts if a.ecosystem == eco]
        golden = [a for a in arts if a.is_golden]
        repos.append(
            {
                "name": name,
                "ecosystem": eco.value,
                "description": f"Curated golden {eco.value} packages — continuously patched",
                "artifact_count": len(arts),
                "golden_count": len(golden),
                "url": f"https://artifactory.example.local/ui/repos/tree/General/{name}",
                "consume_hint": _consume_hint(eco, name),
            }
        )
    return repos


def _consume_hint(eco: Ecosystem, repo: str) -> str:
    if eco == Ecosystem.MAVEN:
        return (
            f"<repository><id>golden</id>"
            f"<url>https://artifactory.example.local/artifactory/{repo}</url></repository>"
        )
    if eco == Ecosystem.NPM:
        return f"npm config set registry https://artifactory.example.local/artifactory/api/npm/{repo}/"
    if eco == Ecosystem.PYPI:
        return f"pip install --index-url https://artifactory.example.local/artifactory/api/pypi/{repo}/simple/"
    return f"GOPROXY=https://artifactory.example.local/artifactory/{repo}"


def list_artifacts(golden_only: bool = False) -> list:
    arts = store.artifacts
    if golden_only:
        arts = [a for a in arts if a.is_golden]
    return arts


def repo_tree() -> dict:
    """Nested tree for dashboard visualization."""
    tree: dict = {}
    for art in store.artifacts:
        repo = REPO_MAP[art.ecosystem]
        tree.setdefault(repo, {"ecosystem": art.ecosystem.value, "packages": {}})
        tree[repo]["packages"].setdefault(art.package_name, [])
        tree[repo]["packages"][art.package_name].append(
            {
                "version": art.version,
                "is_golden": art.is_golden,
                "path": art.path,
                "sha256": art.sha256,
                "uploaded_at": art.uploaded_at.isoformat(),
                "download_url": art.download_url,
            }
        )
    return tree
