from collectors.arxiv import merge_candidates
from ids import normalize_arxiv_id
from schemas import Candidate


def test_normalize_arxiv_id_strips_version():
    assert normalize_arxiv_id("https://arxiv.org/abs/2612.01234v2") == "2612.01234"


def test_merge_keeps_both_sources_and_links():
    left = Candidate(
        arxiv_id="2612.01234",
        title="FastAgent",
        sources=["hf_daily"],
        github_urls=["https://github.com/example/fastagent"],
        hf_upvotes=9,
    )
    right = Candidate(
        arxiv_id="2612.01234",
        title="FastAgent Tool Use",
        abstract="longer abstract",
        sources=["arxiv"],
        hf_models=["https://huggingface.co/example/FastAgent"],
    )
    merged = merge_candidates([[left], [right]])
    assert len(merged) == 1
    assert merged[0].sources == ["hf_daily", "arxiv"]
    assert merged[0].github_urls == ["https://github.com/example/fastagent"]
    assert merged[0].hf_models == ["https://huggingface.co/example/FastAgent"]
