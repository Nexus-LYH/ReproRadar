from exporter import load_previous_count
from schemas import Candidate, HuggingFaceInfo
from summarizer import fallback_summary, summarize_paper
from config import Settings
from db import RadarDB


def test_fallback_does_not_invent_vram():
    summary = fallback_summary(
        Candidate(arxiv_id="2612.00009", title="A Verified Agent Harness", abstract="We release code for an agent harness."),
        None,
        HuggingFaceInfo(),
    )
    assert summary.param_vram == "论文未明确提及"
    assert summary.one_liner
    assert len(summary.one_liner) <= 60
    assert 1 <= len(summary.tags) <= 3


def test_cached_summary_skips_new_generation(tmp_path):
    db = RadarDB(tmp_path / "radar.db")
    candidate = Candidate(arxiv_id="2612.00010", title="Cached Paper", abstract="Agent benchmark with code.")
    first = summarize_paper(candidate, None, HuggingFaceInfo(), "", Settings(llm_api_key=""), db, skip_llm=True)
    second = summarize_paper(candidate, None, HuggingFaceInfo(), "", Settings(llm_api_key="secret"), db, skip_llm=False)
    db.close()
    assert first is not None and second is not None
    assert first.one_liner == second.one_liner


def test_previous_count_reads_existing_export(tmp_path):
    public = tmp_path / "public"
    data = public / "data"
    data.mkdir(parents=True)
    (data / "papers.json").write_text('[{"id":"1"},{"id":"2"}]', encoding="utf-8")
    assert load_previous_count(public) == 2
