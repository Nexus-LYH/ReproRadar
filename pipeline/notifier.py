"""Optional webhook digest. P1: skip silently when WEBHOOK_URL is unset."""

from __future__ import annotations

import logging

import httpx

from schemas import Paper

log = logging.getLogger(__name__)


def notify_top_papers(papers: list[Paper], webhook_url: str) -> None:
    if not webhook_url:
        log.info("WEBHOOK_URL 未配置，跳过日报推送")
        return
    selected = [paper for paper in papers if paper.summary.score >= 4][:5]
    lines = ["PaperRadar 今日精选"]
    for paper in selected:
        lines.append(f"- {paper.title} ({paper.summary.score}/5) {paper.arxiv_url}")
    try:
        httpx.post(webhook_url, json={"text": "\n".join(lines)}, timeout=15.0)
    except httpx.HTTPError as exc:
        log.warning("Webhook 推送失败: %s", exc)
