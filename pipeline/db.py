"""SQLite cache for processed papers, LLM summaries, and star snapshots."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class RadarDB:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self._init()

    def _init(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS papers (
                arxiv_id TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                summary_json TEXT,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS star_snapshots (
                repo_full_name TEXT NOT NULL,
                stars INTEGER NOT NULL,
                observed_on TEXT NOT NULL,
                PRIMARY KEY (repo_full_name, observed_on)
            );
            """
        )
        self.conn.commit()

    def get_summary(self, arxiv_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT summary_json FROM papers WHERE arxiv_id = ?",
            (arxiv_id,),
        ).fetchone()
        if not row or not row["summary_json"]:
            return None
        return json.loads(row["summary_json"])

    def get_paper(self, arxiv_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT payload FROM papers WHERE arxiv_id = ?",
            (arxiv_id,),
        ).fetchone()
        return json.loads(row["payload"]) if row else None

    def upsert_paper(self, arxiv_id: str, payload: dict[str, Any], summary: dict[str, Any] | None) -> None:
        now = datetime.now(timezone.utc).isoformat()
        self.conn.execute(
            """
            INSERT INTO papers (arxiv_id, payload, summary_json, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(arxiv_id) DO UPDATE SET
                payload = excluded.payload,
                summary_json = COALESCE(excluded.summary_json, papers.summary_json),
                updated_at = excluded.updated_at
            """,
            (
                arxiv_id,
                json.dumps(payload, ensure_ascii=False),
                json.dumps(summary, ensure_ascii=False) if summary else None,
                now,
            ),
        )
        self.conn.commit()

    def record_stars(self, repo_full_name: str, stars: int) -> None:
        today = datetime.now(timezone.utc).date().isoformat()
        self.conn.execute(
            """
            INSERT OR REPLACE INTO star_snapshots (repo_full_name, stars, observed_on)
            VALUES (?, ?, ?)
            """,
            (repo_full_name, stars, today),
        )
        self.conn.commit()

    def stars_days_ago(self, repo_full_name: str, days: int = 7) -> int | None:
        row = self.conn.execute(
            """
            SELECT stars FROM star_snapshots
            WHERE repo_full_name = ? AND observed_on <= date('now', ?)
            ORDER BY observed_on DESC LIMIT 1
            """,
            (repo_full_name, f"-{days} day"),
        ).fetchone()
        return int(row["stars"]) if row else None

    def close(self) -> None:
        self.conn.close()
