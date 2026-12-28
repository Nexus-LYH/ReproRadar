"""Pydantic models for collected papers, verification, and LLM summaries."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from config import TAG_SLUGS

CommercialUse = Literal["yes", "restricted", "unknown"]
ReproStatus = Literal["verified_both", "verified_code", "verified_weights"]
InferenceReadiness = Literal["ready_script", "demo_only", "code_only", "weights_only"]


class GithubInfo(BaseModel):
    url: str
    repo_full_name: str
    stars: int = 0
    forks: int = 0
    star_velocity_daily: float = 0.0
    license_spdx: str | None = None
    has_inference_script: bool = False
    code_files_count: int = 0
    verified: bool = False
    placeholder: bool = False
    pushed_at: str | None = None


class HuggingFaceInfo(BaseModel):
    models: list[str] = Field(default_factory=list)
    datasets: list[str] = Field(default_factory=list)
    spaces: list[str] = Field(default_factory=list)
    has_weights: bool = False
    has_demo: bool = False
    verified: bool = False
    license: str | None = None


class Reproducibility(BaseModel):
    status: ReproStatus
    commercial_use: CommercialUse
    license_summary: str


class Summary(BaseModel):
    one_liner: str = Field(min_length=1, max_length=60)
    pain_point: str = Field(min_length=1)
    core_method: list[str] = Field(min_length=1, max_length=3)
    param_vram: str
    inference_readiness: InferenceReadiness
    tags: list[str] = Field(min_length=1, max_length=3)
    score: int = Field(ge=1, le=5)
    score_reason: str = Field(min_length=1, max_length=40)

    @field_validator("tags")
    @classmethod
    def tags_must_be_known(cls, value: list[str]) -> list[str]:
        unknown = [item for item in value if item not in TAG_SLUGS]
        if unknown:
            raise ValueError(f"unknown tags: {unknown}")
        return value


class Metrics(BaseModel):
    hf_upvotes: int = 0
    hot_score: float = 0.0


class Paper(BaseModel):
    id: str
    title: str
    authors: list[str] = Field(default_factory=list)
    published_date: str
    fetched_at: str
    sources: list[str] = Field(default_factory=list)
    arxiv_url: str
    hf_paper_url: str
    github: GithubInfo | None = None
    huggingface: HuggingFaceInfo = Field(default_factory=HuggingFaceInfo)
    reproducibility: Reproducibility
    summary: Summary
    metrics: Metrics = Field(default_factory=Metrics)
    abstract: str = ""


class IndexTag(BaseModel):
    slug: str
    label: str
    count: int


class IndexFile(BaseModel):
    generated_at: str
    total_papers: int
    verified_weights_count: int
    commercial_ok_count: int
    tags: list[IndexTag]


class Candidate(BaseModel):
    arxiv_id: str
    title: str
    authors: list[str] = Field(default_factory=list)
    abstract: str = ""
    published_date: str = ""
    hf_upvotes: int = 0
    sources: list[str] = Field(default_factory=list)
    github_urls: list[str] = Field(default_factory=list)
    hf_models: list[str] = Field(default_factory=list)
    hf_datasets: list[str] = Field(default_factory=list)
    hf_spaces: list[str] = Field(default_factory=list)
