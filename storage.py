"""
storage.py — Ma'lumotlarni SQLite bazasida saqlash qatlami.

Nega SQLite? O'rnatishsiz, faylga asoslangan, Python ichida bor.
Dublikatlar (source + external_id) UNIQUE constraint orqali oldini olinadi.
"""
from __future__ import annotations

import logging
import sqlite3
from typing import Iterable

import config
from scrapers.base_scraper import JobPosting

logger = logging.getLogger(__name__)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    source        TEXT NOT NULL,
    external_id   TEXT NOT NULL,
    title         TEXT,
    company       TEXT,
    city          TEXT,
    category      TEXT,
    salary_min    REAL,
    salary_max    REAL,
    currency      TEXT,
    skills        TEXT,
    description   TEXT,
    url           TEXT,
    published_at  TEXT,
    UNIQUE(source, external_id)
);
"""


class JobStore:
    def __init__(self, db_path: str = config.DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(_SCHEMA)
        self.conn.commit()

    def save_many(self, postings: Iterable[JobPosting]) -> int:
        """Bir nechta e'lonni saqlaydi, dublikatlarni o'tkazib yuboradi."""
        inserted = 0
        for p in postings:
            d = p.to_dict()
            try:
                self.conn.execute(
                    """INSERT OR IGNORE INTO jobs
                       (source, external_id, title, company, city, category,
                        salary_min, salary_max, currency, skills, description,
                        url, published_at)
                       VALUES (:source, :external_id, :title, :company, :city,
                               :category, :salary_min, :salary_max, :currency,
                               :skills, :description, :url, :published_at)""",
                    d,
                )
                inserted += self.conn.total_changes and 1 or 0
            except sqlite3.Error as exc:
                logger.warning("DB yozish xatosi: %s", exc)
        self.conn.commit()
        return inserted

    def count(self) -> int:
        cur = self.conn.execute("SELECT COUNT(*) AS c FROM jobs")
        return cur.fetchone()["c"]

    def fetch_all(self) -> list[dict]:
        cur = self.conn.execute("SELECT * FROM jobs")
        return [dict(row) for row in cur.fetchall()]

    def close(self):
        self.conn.close()
