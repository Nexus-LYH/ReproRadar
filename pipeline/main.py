"""PaperRadar pipeline CLI."""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from collectors.arxiv import collect_arxiv, merge_candidates
from collectors.hf_daily import collect_hf_daily
from config import get_settings
from db import RadarDB
from exporter import export_artifacts, load_previous_count
from licenses import classify_commercial_use, license_summary
from notifier import notify_top_papers
from schemas import Candidate, Metrics, Paper, Reproducibility
from summarizer import summarize_paper
from verifiers.github_verifier import verify_github
from verifiers.hf_verifier import verify_huggingface

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("paperradar")


def _readme(url: str, token: str) -> str:
    parts = url.rstrip("/").split("github.com/")[-1].split("/")
    if len(parts) < 2:
        return ""
    headers = {"Accept": "application/vnd.github.raw", "User-Agent": "PaperRadar/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = httpx.get(
            f"https://api.github.com/repos/{parts[0]}/{parts[1]}/readme",
            headers=headers,
            timeout=20.0,
        )
        return response.text if response.status_code == 200 else ""
    except httpx.HTTPError:
        return ""


def _search_hf_models(arxiv_id: str, token: str) -> list[str]:
    headers = {"User-Agent": "PaperRadar/1.0", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = httpx.get(
            "https://huggingface.co/api/models",
            params={"filter": f"arxiv:{arxiv_id}", "limit": 5},
            headers=headers,
            timeout=20.0,
        )
        if response.status_code != 200:
            return []
        return [f"https://huggingface.co/{item['id']}" for item in response.json() if item.get("id")]
    except httpx.HTTPError:
        return []


def build_paper(candidate: Candidate, settings, db: RadarDB, skip_llm: bool) -> Paper | None:
    github = None
    for url in candidate.github_urls:
        github = verify_github(url, settings.github_token)
        if github and github.verified:
            db.record_stars(github.repo_full_name, github.stars)
            break
    models = list(candidate.hf_models)
    if not models:
        models = _search_hf_models(candidate.arxiv_id, settings.hf_token)
    hints = [candidate.arxiv_id, candidate.title]
    if github:
        hints.append(github.repo_full_name.split("/")[-1])
    hf = verify_huggingface(
        models,
        candidate.hf_datasets,
        candidate.hf_spaces,
        settings.hf_token,
        relation_hints=hints,
    )
    code_ok = bool(github and github.verified)
    hf_ok = bool(hf.verified)
    if not code_ok and not hf_ok:
        log.info("拦截未通过可复现闸门: %s", candidate.arxiv_id)
        return None
    if code_ok and hf_ok:
        status = "verified_both"
    elif code_ok:
        status = "verified_code"
    else:
        status = "verified_weights"
    commercial = classify_commercial_use(
        github.license_spdx if github else None,
        hf.license,
    )
    readme = _readme(github.url, settings.github_token) if github else ""
    summary = summarize_paper(candidate, github if code_ok else None, hf, readme, settings, db, skip_llm=skip_llm)
    if summary is None:
        return None
    paper = Paper(
        id=candidate.arxiv_id,
        title=candidate.title,
        authors=candidate.authors,
        published_date=candidate.published_date or datetime.now(timezone.utc).date().isoformat(),
        fetched_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        sources=candidate.sources,
        arxiv_url=f"https://arxiv.org/abs/{candidate.arxiv_id}",
        hf_paper_url=f"https://huggingface.co/papers/{candidate.arxiv_id}",
        github=github if code_ok else None,
        huggingface=hf,
        reproducibility=Reproducibility(
            status=status,  # type: ignore[arg-type]
            commercial_use=commercial,  # type: ignore[arg-type]
            license_summary=license_summary(
                commercial,
                [github.license_spdx if github else None, hf.license],
            ),
        ),
        summary=summary,
        metrics=Metrics(hf_upvotes=candidate.hf_upvotes),
        abstract=candidate.abstract,
    )
    db.upsert_paper(candidate.arxiv_id, paper.model_dump(), summary.model_dump())
    return paper


def run(limit: int, skip_llm: bool, dry_run: bool) -> int:
    settings = get_settings()
    db = RadarDB(settings.radar_db)
    papers: list[Paper] = []
    try:
        hf_items: list[Candidate] = []
        arxiv_items: list[Candidate] = []
        try:
            hf_items = collect_hf_daily(limit=max(limit * 2, 40), token=settings.hf_token)
        except Exception as exc:  # noqa: BLE001
            log.warning("HF Daily Papers 采集失败: %s", exc)
        try:
            arxiv_items = collect_arxiv(max_results=max(limit, 20))
        except Exception as exc:  # noqa: BLE001
            log.warning("arXiv 采集失败: %s", exc)
        candidates = merge_candidates([hf_items, arxiv_items])
        log.info("去重后候选 %s 篇", len(candidates))
        llm_budget = settings.max_new_llm_per_run
        llm_calls = 0
        for candidate in candidates:
            cached = db.get_summary(candidate.arxiv_id)
            use_skip = skip_llm or (cached is None and llm_budget <= 0)
            paper = build_paper(candidate, settings, db, skip_llm=use_skip or skip_llm)
            if paper is None:
                continue
            if cached is None and not skip_llm and settings.llm_api_key:
                llm_budget -= 1
                llm_calls += 1
            papers.append(paper)
            if len(papers) >= limit:
                break
        previous = load_previous_count(settings.frontend_public)
        if previous and len(papers) < previous * 0.5:
            log.error("本次仅 %s 篇，低于历史数量的 50%%，拒绝覆盖", len(papers))
            return 1
        if dry_run:
            log.info("dry-run: 通过校验 %s 篇，不写静态产物", len(papers))
            return 0
        if not papers and previous:
            log.error("本次无有效论文，保留上次静态产物")
            return 1
        export_artifacts(papers, settings.frontend_public)
        notify_top_papers(papers, settings.webhook_url)
        log.info("已导出 %s 篇论文，llm_calls=%s", len(papers), llm_calls)
        return 0
    finally:
        db.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="PaperRadar 数据采集与静态导出")
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--skip-llm", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    return run(args.limit, args.skip_llm, args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
