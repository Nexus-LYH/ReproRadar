from db import RadarDB
from summarizer import fallback_summary
from schemas import Candidate, HuggingFaceInfo


def test_summary_cache_roundtrip(tmp_path):
    db = RadarDB(tmp_path / "radar.db")
    candidate = Candidate(arxiv_id="2612.00001", title="Cache Test Agent", abstract="An agent framework.")
    summary = fallback_summary(candidate, None, HuggingFaceInfo())
    db.upsert_paper(candidate.arxiv_id, {"id": candidate.arxiv_id}, summary.model_dump())
    cached = db.get_summary(candidate.arxiv_id)
    db.close()
    assert cached["param_vram"] == "论文未明确提及"
    assert cached["tags"]
