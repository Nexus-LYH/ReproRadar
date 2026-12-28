"""arXiv collector with polite request spacing."""

from __future__ import annotations

import logging
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import httpx

from config import ARXIV_CATEGORIES, LLM_KEYWORDS
from ids import extract_github_urls, extract_hf_assets, normalize_arxiv_id
from schemas import Candidate

log = logging.getLogger(__name__)
ATOM = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
_LAST_CALL = 0.0


def _throttle() -> None:
    global _LAST_CALL
    wait = 3.0 - (time.monotonic() - _LAST_CALL)
    if wait > 0:
        time.sleep(wait)
    _LAST_CALL = time.monotonic()


def collect_arxiv(max_results: int = 40) -> list[Candidate]:
    cats = " OR ".join(f"cat:{cat}" for cat in ARXIV_CATEGORIES)
    query = f"({cats}) AND (abs:LLM OR abs:agent OR abs:\"language model\" OR abs:RAG OR ti:agent)"
    params = {
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    headers = {"User-Agent": "PaperRadar/1.0"}
    last_error: Exception | None = None
    xml_text = ""
    for attempt in range(3):
        _throttle()
        try:
            with httpx.Client(timeout=20.0, headers=headers) as client:
                response = client.get("https://export.arxiv.org/api/query", params=params)
                if response.status_code in {429, 503}:
                    raise httpx.HTTPStatusError("arxiv busy", request=response.request, response=response)
                response.raise_for_status()
                xml_text = response.text
                break
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            last_error = exc
            time.sleep(2 ** attempt)
    if not xml_text:
        log.warning("arXiv collection failed: %s", last_error)
        return []

    cutoff = datetime.now(timezone.utc) - timedelta(days=3)
    root = ET.fromstring(xml_text)
    candidates: list[Candidate] = []
    for entry in root.findall("atom:entry", ATOM):
        arxiv_id = normalize_arxiv_id(entry.findtext("atom:id", default="", namespaces=ATOM))
        if not arxiv_id:
            continue
        published_raw = entry.findtext("atom:published", default="", namespaces=ATOM) or ""
        try:
            published_dt = datetime.fromisoformat(published_raw.replace("Z", "+00:00"))
        except ValueError:
            published_dt = datetime.now(timezone.utc)
        if published_dt < cutoff:
            continue
        title = " ".join((entry.findtext("atom:title", default="", namespaces=ATOM) or "").split())
        abstract = " ".join((entry.findtext("atom:summary", default="", namespaces=ATOM) or "").split())
        blob = f"{title} {abstract}".lower()
        if not any(keyword in blob for keyword in LLM_KEYWORDS):
            continue
        authors = [
            (node.findtext("atom:name", default="", namespaces=ATOM) or "").strip()
            for node in entry.findall("atom:author", ATOM)
        ]
        comment = entry.findtext("arxiv:comment", default="", namespaces=ATOM) or ""
        models, datasets, spaces = extract_hf_assets(abstract, comment)
        candidates.append(
            Candidate(
                arxiv_id=arxiv_id,
                title=title,
                authors=[name for name in authors if name],
                abstract=abstract,
                published_date=published_dt.date().isoformat(),
                sources=["arxiv"],
                github_urls=extract_github_urls(abstract, comment),
                hf_models=models,
                hf_datasets=datasets,
                hf_spaces=spaces,
            )
        )
    return candidates


def merge_candidates(groups: list[list[Candidate]]) -> list[Candidate]:
    merged: dict[str, Candidate] = {}
    order: list[str] = []
    for group in groups:
        for item in group:
            current = merged.get(item.arxiv_id)
            if current is None:
                merged[item.arxiv_id] = item
                order.append(item.arxiv_id)
                continue
            if len(item.abstract) > len(current.abstract):
                current.abstract = item.abstract
            if len(item.title) > len(current.title):
                current.title = item.title
            if item.authors and len(item.authors) > len(current.authors):
                current.authors = item.authors
            current.hf_upvotes = max(current.hf_upvotes, item.hf_upvotes)
            if item.published_date and (not current.published_date or item.published_date < current.published_date):
                current.published_date = item.published_date or current.published_date
            for source in item.sources:
                if source not in current.sources:
                    current.sources.append(source)
            for field in ("github_urls", "hf_models", "hf_datasets", "hf_spaces"):
                values = list(getattr(current, field))
                for value in getattr(item, field):
                    if value not in values:
                        values.append(value)
                setattr(current, field, values)
    return [merged[key] for key in order]
