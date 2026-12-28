"""Hugging Face Daily Papers collector."""

from __future__ import annotations

import logging

import httpx

from config import LLM_KEYWORDS
from ids import extract_github_urls, extract_hf_assets, normalize_arxiv_id
from schemas import Candidate

log = logging.getLogger(__name__)


def _headers(token: str) -> dict[str, str]:
    headers = {"User-Agent": "PaperRadar/1.0", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def collect_hf_daily(limit: int = 50, token: str = "") -> list[Candidate]:
    url = "https://huggingface.co/api/daily_papers"
    with httpx.Client(timeout=20.0, headers=_headers(token)) as client:
        response = client.get(url, params={"limit": limit})
        response.raise_for_status()
        payload = response.json()
        candidates: list[Candidate] = []
        for item in payload if isinstance(payload, list) else []:
            paper = item.get("paper") or item
            arxiv_id = normalize_arxiv_id(str(paper.get("id") or ""))
            if not arxiv_id:
                continue
            authors = [
                author.get("name")
                for author in paper.get("authors") or []
                if isinstance(author, dict) and author.get("name")
            ]
            abstract = str(paper.get("summary") or item.get("summary") or "")
            github_urls = extract_github_urls(paper.get("githubRepo"), abstract)
            models, datasets, spaces = extract_hf_assets(abstract, paper.get("projectPage"))
            try:
                detail = client.get(f"https://huggingface.co/api/papers/{arxiv_id}")
                if detail.status_code == 200:
                    info = detail.json()
                    github_urls = extract_github_urls(info.get("githubRepo"), abstract) or github_urls
                    for model in info.get("linkedModels") or []:
                        model_id = model.get("id") if isinstance(model, dict) else str(model)
                        if model_id:
                            models.append(f"https://huggingface.co/{model_id}")
                    for dataset in info.get("linkedDatasets") or []:
                        dataset_id = dataset.get("id") if isinstance(dataset, dict) else str(dataset)
                        if dataset_id:
                            datasets.append(f"https://huggingface.co/datasets/{dataset_id}")
                    for space in info.get("linkedSpaces") or []:
                        space_id = space.get("id") if isinstance(space, dict) else str(space)
                        if space_id:
                            spaces.append(f"https://huggingface.co/spaces/{space_id}")
            except httpx.HTTPError as exc:
                log.warning("HF paper detail failed for %s: %s", arxiv_id, exc)
            published = str(paper.get("publishedAt") or item.get("publishedAt") or "")[:10]
            blob = f"{paper.get('title') or ''} {abstract}".lower()
            if not any(keyword in blob for keyword in LLM_KEYWORDS):
                continue
            candidates.append(
                Candidate(
                    arxiv_id=arxiv_id,
                    title=str(paper.get("title") or item.get("title") or "").strip(),
                    authors=authors,
                    abstract=abstract,
                    published_date=published,
                    hf_upvotes=int(paper.get("upvotes") or item.get("upvotes") or 0),
                    sources=["hf_daily"],
                    github_urls=list(dict.fromkeys(github_urls)),
                    hf_models=list(dict.fromkeys(models)),
                    hf_datasets=list(dict.fromkeys(datasets)),
                    hf_spaces=list(dict.fromkeys(spaces)),
                )
            )
        return candidates
