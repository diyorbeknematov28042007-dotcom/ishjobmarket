"""
scrapers/base_scraper.py — Barcha scraperlar uchun umumiy poydevor.

- JobPosting: yagona ma'lumot modeli (har xil manbalar bir formatga keladi).
- BaseScraper: abstrakt klass — retry, delay, xatolarni boshqarish shu yerda.
"""
from __future__ import annotations

import abc
import logging
import time
from dataclasses import dataclass, field, asdict
from typing import Iterable, Optional

import requests

import config

logger = logging.getLogger(__name__)


@dataclass
class JobPosting:
    """Yagona ish e'loni modeli. Har bir manba shu strukturaga keltiriladi."""
    source: str                      # "hh.uz" yoki "olx.uz"
    external_id: str                 # manbadagi ID (dublikatlarni topish uchun)
    title: str                       # lavozim
    company: str = ""                # kompaniya
    city: str = ""                   # shahar
    category: str = ""               # kategoriya
    salary_min: Optional[float] = None   # UZS
    salary_max: Optional[float] = None   # UZS
    currency: str = "UZS"
    skills: list[str] = field(default_factory=list)
    description: str = ""            # qisqa tavsif (ko'nikma ajratish uchun)
    url: str = ""
    published_at: str = ""          # ISO sana

    def to_dict(self) -> dict:
        d = asdict(self)
        d["skills"] = ",".join(self.skills)   # CSV uchun tekis matn
        return d


class BaseScraper(abc.ABC):
    """
    Abstrakt scraper. Konkret scraperlar fetch_page() va parse() ni
    amalga oshiradi; qolgan logika (retry, delay) shu yerda markazlashtirilgan.
    """

    SOURCE_NAME = "base"

    def __init__(self, session: Optional[requests.Session] = None):
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": config.USER_AGENT})

    # --- Tarmoq qatlami: barcha so'rovlar shu yerdan o'tadi ---------------
    def _request(self, url: str, params: dict | None = None) -> Optional[requests.Response]:
        """
        Xavfsiz GET so'rovi: retry + exponential backoff + timeout.
        Muvaffaqiyatsizlikda None qaytaradi (pipeline to'xtamaydi).
        """
        for attempt in range(1, config.MAX_RETRIES + 1):
            try:
                resp = self.session.get(
                    url, params=params, timeout=config.REQUEST_TIMEOUT
                )
                resp.raise_for_status()
                time.sleep(config.REQUEST_DELAY)   # saytga hurmat
                return resp
            except requests.exceptions.RequestException as exc:
                wait = config.REQUEST_DELAY * (2 ** (attempt - 1))
                logger.warning(
                    "[%s] So'rov xatosi (%d/%d): %s — %.1fs kutilmoqda",
                    self.SOURCE_NAME, attempt, config.MAX_RETRIES, exc, wait
                )
                time.sleep(wait)
        logger.error("[%s] So'rov butunlay muvaffaqiyatsiz: %s", self.SOURCE_NAME, url)
        return None

    # --- Konkret scraperlar amalga oshiradigan metodlar ------------------
    @abc.abstractmethod
    def scrape(self, max_records: int) -> Iterable[JobPosting]:
        """max_records gacha JobPosting larni yield qiladi."""
        raise NotImplementedError
