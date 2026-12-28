"""Hugging Face model, dataset, and space checks."""

from __future__ import annotations

import logging

import httpx

from config import DATASET_SUFFIXES, WEIGHT_SUFFIXES
from ids import repo_id_from_url
from licenses import normalize_license
from schemas import HuggingFaceInfo

log = logging.getLogger(__name__)


def _headers(token: str) -> dict[str, str]:
    headers = {"User-Agent": "PaperRadar/1.0", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _weight_bytes(siblings: list[dict]) -> int:
    total = 0
    for item in siblings:
        name = str(item.get("rfilename") or item.get("path") or "")
        if name.endswith(WEIGHT_SUFFIXES):
            total += int(item.get("size") or 0)
    return total


def _space_related(payload: dict, hints: list[str]) -> bool:
    card = payload.get("cardData") or {}
    blob = " ".join(
        [
            str(payload.get("id") or ""),
            str(card.get("title") or "") if isinstance(card, dict) else "",
            str(card.get("short_description") or "") if isinstance(card, dict) else "",
        ]
    ).lower()
    return any(hint and hint.lower() in blob for hint in hints)


def verify_huggingface(
    models: list[str],
    datasets: list[str],
    spaces: list[str],
    token: str = "",
    relation_hints: list[str] | None = None,
) -> HuggingFaceInfo:
    info = HuggingFaceInfo(models=models, datasets=datasets, spaces=spaces)
    headers = _headers(token)
    with httpx.Client(timeout=20.0, headers=headers) as client:
        for url in models:
            model_id = repo_id_from_url(url)
            try:
                response = client.get(f"https://huggingface.co/api/models/{model_id}", params={"blobs": "true"})
            except httpx.HTTPError as exc:
                log.warning("HF model check failed for %s: %s", model_id, exc)
                continue
            if response.status_code != 200:
                continue
            payload = response.json()
            siblings = payload.get("siblings") or []
            if _weight_bytes(siblings) > 10 * 1024 * 1024:
                info.has_weights = True
            card = payload.get("cardData") or {}
            if isinstance(card, dict) and card.get("license") and not info.license:
                info.license = normalize_license(str(card.get("license")))
        for url in datasets:
            dataset_id = repo_id_from_url(url)
            try:
                response = client.get(f"https://huggingface.co/api/datasets/{dataset_id}", params={"blobs": "true"})
            except httpx.HTTPError:
                continue
            if response.status_code != 200:
                continue
            siblings = response.json().get("siblings") or []
            if any(str(item.get("rfilename") or "").endswith(DATASET_SUFFIXES) for item in siblings):
                info.verified = True
        for url in spaces:
            space_id = repo_id_from_url(url)
            try:
                response = client.get(f"https://huggingface.co/api/spaces/{space_id}")
            except httpx.HTTPError:
                continue
            if response.status_code != 200:
                continue
            payload = response.json() if isinstance(response.json(), dict) else {}
            runtime = payload.get("runtime") or {}
            stage = str(runtime.get("stage") or "").upper()
            if stage in {"RUNNING", "SLEEPING"} and _space_related(payload, relation_hints or []):
                info.has_demo = True
    info.verified = info.has_weights or info.has_demo or info.verified
    return info
