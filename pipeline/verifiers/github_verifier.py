"""GitHub repository reproducibility checks."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import PurePosixPath

import httpx

from config import CODE_EXTENSIONS, IMAGE_EXTENSIONS, INFERENCE_HINTS, PLACEHOLDER_PATTERNS
from licenses import normalize_license
from schemas import GithubInfo

log = logging.getLogger(__name__)


def _headers(token: str) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "PaperRadar/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _is_ignored(path: str) -> bool:
    name = PurePosixPath(path).name.lower()
    suffix = PurePosixPath(path).suffix.lower()
    if name.startswith("readme") or name.startswith("license") or name == ".gitignore":
        return True
    return suffix in IMAGE_EXTENSIONS


def evaluate_tree(files: list[dict], readme_text: str = "") -> tuple[bool, bool, int, bool]:
    """Return verified, placeholder, code_files_count, has_inference_script."""
    code_files = []
    effective = []
    inference = any(hint in (readme_text or "").lower() for hint in INFERENCE_HINTS)
    for item in files:
        path = str(item.get("path") or "")
        size = int(item.get("size") or 0)
        suffix = PurePosixPath(path).suffix.lower()
        lowered = path.lower()
        if any(hint in lowered for hint in INFERENCE_HINTS):
            inference = True
        if suffix in CODE_EXTENSIONS:
            code_files.append((path, size))
        if not _is_ignored(path):
            effective.append(path)
    code_bytes = sum(size for _, size in code_files)
    placeholder = (not code_files) and any(pattern in (readme_text or "").lower() for pattern in PLACEHOLDER_PATTERNS)
    verified = (bool(code_files) and code_bytes >= 1024) or len(effective) >= 2
    if placeholder:
        verified = False
    return verified, placeholder, len(code_files), inference


def verify_github(url: str, token: str = "") -> GithubInfo | None:
    parts = url.rstrip("/").split("github.com/")[-1].split("/")
    if len(parts) < 2:
        return None
    owner, repo = parts[0], parts[1]
    headers = _headers(token)
    try:
        with httpx.Client(timeout=20.0, headers=headers) as client:
            meta = client.get(f"https://api.github.com/repos/{owner}/{repo}")
            remaining = meta.headers.get("X-RateLimit-Remaining")
            if remaining is not None and remaining.isdigit() and int(remaining) < 50:
                log.warning("GitHub rate limit remaining=%s", remaining)
            if meta.status_code != 200:
                return GithubInfo(
                    url=url,
                    repo_full_name=f"{owner}/{repo}",
                    verified=False,
                )
            data = meta.json()
            branch = data.get("default_branch") or "main"
            tree = client.get(
                f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}",
                params={"recursive": "1"},
            )
            files = []
            if tree.status_code == 200:
                files = [item for item in tree.json().get("tree") or [] if item.get("type") == "blob"]
            readme = ""
            if not any(PurePosixPath(str(item.get("path"))).suffix.lower() in CODE_EXTENSIONS for item in files):
                raw = client.get(
                    f"https://api.github.com/repos/{owner}/{repo}/readme",
                    headers={**headers, "Accept": "application/vnd.github.raw"},
                )
                if raw.status_code == 200:
                    readme = raw.text
            verified, placeholder, code_count, inference = evaluate_tree(files, readme)
            created = data.get("created_at") or ""
            age_days = 1
            if created:
                try:
                    created_dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    age_days = max((datetime.now(timezone.utc) - created_dt).days, 1)
                except ValueError:
                    age_days = 1
            stars = int(data.get("stargazers_count") or 0)
            license_info = data.get("license") or {}
            spdx = None
            if isinstance(license_info, dict):
                spdx = normalize_license(license_info.get("spdx_id") or license_info.get("key"))
            if not inference and readme:
                inference = any(hint in readme.lower() for hint in INFERENCE_HINTS)
            return GithubInfo(
                url=data.get("html_url") or url,
                repo_full_name=data.get("full_name") or f"{owner}/{repo}",
                stars=stars,
                forks=int(data.get("forks_count") or 0),
                star_velocity_daily=round(stars / age_days, 3),
                license_spdx=spdx,
                has_inference_script=inference,
                code_files_count=code_count,
                verified=verified and not data.get("private") and not data.get("archived"),
                placeholder=placeholder,
                pushed_at=data.get("pushed_at"),
            )
    except httpx.HTTPError as exc:
        log.warning("GitHub verify failed for %s: %s", url, exc)
        return None
