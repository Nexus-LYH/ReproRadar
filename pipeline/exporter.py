"""Export papers.json, index.json, and RSS."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

from config import TAGS
from schemas import IndexFile, IndexTag, Paper


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def compute_hot_score(paper: Paper, now: datetime | None = None) -> float:
    current = now or datetime.now(timezone.utc)
    stars = paper.github.stars if paper.github else 0
    velocity = paper.github.star_velocity_daily if paper.github else 0.0
    days = 0
    if paper.published_date:
        try:
            published = datetime.fromisoformat(paper.published_date).replace(tzinfo=timezone.utc)
            days = max((current - published).days, 0)
        except ValueError:
            days = 0
    decay = 1 / (1 + 0.08 * days)
    score = (
        0.35 * math.log10(stars + 1) * 25
        + 0.25 * math.log10(velocity + 1) * 30
        + 0.20 * math.log10(paper.metrics.hf_upvotes + 1) * 25
        + 0.20 * (paper.summary.score * 20)
    ) * decay
    return round(score, 3)


def build_index(papers: list[Paper], generated_at: str) -> IndexFile:
    counts = {item["slug"]: 0 for item in TAGS}
    for paper in papers:
        for tag in paper.summary.tags:
            if tag in counts:
                counts[tag] += 1
    return IndexFile(
        generated_at=generated_at,
        total_papers=len(papers),
        verified_weights_count=sum(1 for paper in papers if paper.huggingface.has_weights),
        commercial_ok_count=sum(1 for paper in papers if paper.reproducibility.commercial_use == "yes"),
        tags=[IndexTag(slug=item["slug"], label=item["label"], count=counts[item["slug"]]) for item in TAGS],
    )


def build_rss(papers: list[Paper], site_url: str) -> str:
    items = []
    for paper in papers[:50]:
        description = (
            f"{paper.summary.one_liner} | {paper.reproducibility.status} | "
            f"{paper.arxiv_url}"
        )
        items.append(
            "\n".join(
                [
                    "    <item>",
                    f"      <title>{escape(paper.title)}</title>",
                    f"      <link>{escape(paper.arxiv_url)}</link>",
                    f"      <guid isPermaLink=\"false\">{escape(paper.id)}</guid>",
                    f"      <pubDate>{format_datetime(datetime.fromisoformat(paper.published_date).replace(tzinfo=timezone.utc))}</pubDate>",
                    f"      <description>{escape(description)}</description>",
                    "    </item>",
                ]
            )
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        "    <title>PaperRadar · LLM &amp; Agent 可复现论文与开源权重雷达</title>\n"
        f"    <link>{escape(site_url)}</link>\n"
        "    <description>过滤空壳仓库，追踪可复现的 LLM 与 Agent 论文。</description>\n"
        f"{chr(10).join(items)}\n"
        "  </channel>\n"
        "</rss>\n"
    )


def export_artifacts(papers: list[Paper], public_dir: str | Path, site_url: str = "https://nexus-lyh.github.io/ReproRadar/") -> None:
    public = Path(public_dir)
    data_dir = public / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    generated_at = utc_now()
    for paper in papers:
        paper.metrics.hot_score = compute_hot_score(paper)
    papers = sorted(papers, key=lambda item: item.metrics.hot_score, reverse=True)
    payload = [paper.model_dump() for paper in papers]
    index = build_index(papers, generated_at)
    (data_dir / "papers.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (data_dir / "index.json").write_text(index.model_dump_json(indent=2) + "\n", encoding="utf-8")
    (public / "feed.xml").write_text(build_rss(papers, site_url), encoding="utf-8")


def load_previous_count(public_dir: str | Path) -> int:
    path = Path(public_dir) / "data" / "papers.json"
    if not path.exists():
        return 0
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return 0
    return len(payload) if isinstance(payload, list) else 0
