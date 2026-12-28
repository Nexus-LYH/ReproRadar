"""Identifier and URL helpers."""

from __future__ import annotations

import re

ARXIV_RE = re.compile(
    r"(?:arxiv\.org/(?:abs|pdf|html)/|arxiv:)?(?P<id>(?:\d{4}\.\d{4,5}|[a-z\-]+/\d{7}))(?:v\d+)?",
    re.I,
)
GITHUB_RE = re.compile(r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)
HF_RE = re.compile(
    r"https?://(?:www\.)?huggingface\.co/(?:(spaces|datasets)/)?([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)",
    re.I,
)


def normalize_arxiv_id(value: str | None) -> str | None:
    if not value:
        return None
    match = ARXIV_RE.search(value.strip())
    return match.group("id") if match else None


def extract_github_urls(*texts: str | None) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    skip_owners = {"topics", "settings", "orgs", "features", "about", "marketplace"}
    for text in texts:
        if not text:
            continue
        for owner, repo in GITHUB_RE.findall(text):
            repo = repo[:-4] if repo.endswith(".git") else repo
            if owner.lower() in skip_owners:
                continue
            url = f"https://github.com/{owner}/{repo}"
            if url.lower() not in seen:
                seen.add(url.lower())
                found.append(url)
    return found


def extract_hf_assets(*texts: str | None) -> tuple[list[str], list[str], list[str]]:
    models: list[str] = []
    datasets: list[str] = []
    spaces: list[str] = []
    seen: set[str] = set()
    skip = {"papers", "docs", "blog", "learn", "collections", "models", "datasets", "spaces"}
    for text in texts:
        if not text:
            continue
        for kind, repo_id in HF_RE.findall(text):
            root = repo_id.split("/", 1)[0].lower()
            if root in skip:
                continue
            key = f"{kind}:{repo_id}".lower()
            if key in seen:
                continue
            seen.add(key)
            if kind == "spaces":
                spaces.append(f"https://huggingface.co/spaces/{repo_id}")
            elif kind == "datasets":
                datasets.append(f"https://huggingface.co/datasets/{repo_id}")
            else:
                models.append(f"https://huggingface.co/{repo_id}")
    return models, datasets, spaces


def repo_id_from_url(url: str) -> str:
    return url.rstrip("/").split("huggingface.co/")[-1].removeprefix("spaces/").removeprefix("datasets/")
