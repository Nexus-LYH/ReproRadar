from xml.etree import ElementTree as ET

from exporter import build_index, build_rss, compute_hot_score
from schemas import GithubInfo, HuggingFaceInfo, Metrics, Paper, Reproducibility, Summary


def sample_paper() -> Paper:
    return Paper(
        id="2612.01234",
        title="FastAgent-7B",
        authors=["Alice Chen"],
        published_date="2026-12-27",
        fetched_at="2026-12-28T01:02:18Z",
        sources=["hf_daily", "arxiv"],
        arxiv_url="https://arxiv.org/abs/2612.01234",
        hf_paper_url="https://huggingface.co/papers/2612.01234",
        github=GithubInfo(
            url="https://github.com/example-org/fastagent",
            repo_full_name="example-org/fastagent",
            stars=842,
            forks=67,
            star_velocity_daily=120.3,
            license_spdx="Apache-2.0",
            has_inference_script=True,
            code_files_count=38,
            verified=True,
        ),
        huggingface=HuggingFaceInfo(
            models=["https://huggingface.co/example-org/FastAgent-7B-Instruct"],
            has_weights=True,
            verified=True,
        ),
        reproducibility=Reproducibility(
            status="verified_both",
            commercial_use="yes",
            license_summary="Apache-2.0（允许商用）",
        ),
        summary=Summary(
            one_liner="面向工具调用场景的 7B 投机规划 Agent。",
            pain_point="串行规划延迟高。",
            core_method=["并行预取工具结果", "提供推理脚本"],
            param_vram="论文未明确提及",
            inference_readiness="ready_script",
            tags=["agent-framework", "small-local-llm"],
            score=5,
            score_reason="代码与权重齐全",
        ),
        metrics=Metrics(hf_upvotes=96),
    )


def test_index_and_hot_score():
    paper = sample_paper()
    paper.metrics.hot_score = compute_hot_score(paper)
    index = build_index([paper], "2026-12-28T01:05:12Z")
    assert index.total_papers == 1
    assert index.verified_weights_count == 1
    assert index.commercial_ok_count == 1
    assert any(tag.slug == "agent-framework" and tag.count == 1 for tag in index.tags)


def test_rss_parses():
    rss = build_rss([sample_paper()], "https://example.test")
    root = ET.fromstring(rss)
    assert root.find("./channel/item/guid").text == "2612.01234"
