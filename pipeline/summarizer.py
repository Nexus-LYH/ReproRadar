"""OpenAI-compatible structured summarizer with cache, retry, and fallback."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from openai import OpenAI
from pydantic import ValidationError

from config import TAGS, Settings
from db import RadarDB
from schemas import Candidate, GithubInfo, HuggingFaceInfo, Summary

log = logging.getLogger(__name__)
PROMPT = (Path(__file__).resolve().parent / "prompts" / "summarize_v1.txt").read_text(encoding="utf-8")

KEYWORD_TAGS = {
    "agent-framework": ("agent", "tool", "mcp", "browser", "gui"),
    "reasoning-alignment": ("reason", "align", "dpo", "grpo", "cot", "safety"),
    "llm-architecture": ("architecture", "moe", "mamba", "foundation", "multimodal"),
    "long-context": ("long context", "kv cache", "million token", "rope"),
    "rag-memory": ("rag", "retriev", "memory", "graphrag"),
    "inference-opt": ("quant", "speculative", "vllm", "sglang", "distill"),
    "small-local-llm": ("small", "on-device", "mobile", "7b", "3b", "1b"),
    "eval-benchmark": ("benchmark", "evaluat", "leaderboard", "judge"),
}


def fallback_summary(candidate: Candidate, github: GithubInfo | None, hf: HuggingFaceInfo) -> Summary:
    text = f"{candidate.title} {candidate.abstract}".lower()
    scored = []
    for slug, words in KEYWORD_TAGS.items():
        score = sum(1 for word in words if word in text)
        if score:
            scored.append((score, slug))
    scored.sort(reverse=True)
    tags = [slug for _, slug in scored[:3]] or ["llm-architecture"]
    if github and github.has_inference_script:
        readiness = "ready_script"
    elif hf.has_demo:
        readiness = "demo_only"
    elif hf.has_weights and not (github and github.verified):
        readiness = "weights_only"
    else:
        readiness = "code_only"
    title = " ".join(candidate.title.split())
    short_title = title if len(title) <= 28 else (title[:28].rsplit(" ", 1)[0] or title[:28])
    abstract = " ".join((candidate.abstract or "").split())
    one_liner = f"{short_title}：已核验代码或权重可获取。"[:60]
    sentence = abstract.split(". ")[0].strip() or abstract
    pain = (sentence[:220] or "论文摘要未提供更多工程细节。")
    method = sentence[:140] or "摘要给出了方法概述"
    return Summary(
        one_liner=one_liner,
        pain_point=pain,
        core_method=[method, "代码或权重已通过可复现校验"],
        param_vram="论文未明确提及",
        inference_readiness=readiness,  # type: ignore[arg-type]
        tags=tags,
        score=3,
        score_reason="已通过真开源校验",
    )


def _client(settings: Settings) -> OpenAI:
    return OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)


def summarize_paper(
    candidate: Candidate,
    github: GithubInfo | None,
    hf: HuggingFaceInfo,
    readme: str,
    settings: Settings,
    db: RadarDB,
    skip_llm: bool = False,
) -> Summary | None:
    cached = db.get_summary(candidate.arxiv_id)
    if cached:
        try:
            return Summary.model_validate(cached)
        except ValidationError:
            pass
    if skip_llm or not settings.llm_api_key:
        summary = fallback_summary(candidate, github, hf)
        db.upsert_paper(candidate.arxiv_id, {"id": candidate.arxiv_id}, summary.model_dump())
        return summary

    user = (
        f"标题: {candidate.title}\n摘要: {candidate.abstract}\n"
        f"README:\n{readme[:3000]}\n"
        f"GitHub: {github.model_dump() if github else None}\n"
        f"HF: {hf.model_dump()}\n"
        f"可用标签: {[item['slug'] for item in TAGS]}"
    )
    last_error = None
    for _ in range(3):
        try:
            response = _client(settings).chat.completions.create(
                model=settings.llm_model,
                temperature=0.1,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": PROMPT},
                    {"role": "user", "content": user},
                ],
            )
            content = response.choices[0].message.content or ""
            summary = Summary.model_validate(json.loads(content))
            db.upsert_paper(candidate.arxiv_id, {"id": candidate.arxiv_id}, summary.model_dump())
            return summary
        except Exception as exc:  # noqa: BLE001
            last_error = exc
    log.error("LLM summary failed for %s: %s", candidate.arxiv_id, last_error)
    return None
