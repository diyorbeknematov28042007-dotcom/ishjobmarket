"""
scrapers/hh_scraper.py — HH.uz uchun scraper (rasmiy API orqali).

Nega HTML emas, API?
  - api.hh.ru bepul va rasmiy hujjatlangan.
  - Sayt dizayni o'zgarsa ham buzilmaydi (mustahkamlik).
  - Strukturalangan JSON — parse qilish ishonchli.
Hujjat: https://github.com/hhru/api
"""
from __future__ import annotations

import logging
from typing import Iterable, Optional

import config
from scrapers.base_scraper import BaseScraper, JobPosting

logger = logging.getLogger(__name__)


class HHScraper(BaseScraper):
    SOURCE_NAME = "hh.uz"

    def scrape(self, max_records: int) -> Iterable[JobPosting]:
        collected = 0
        for page in range(config.HH_MAX_PAGES):
            if collected >= max_records:
                break

            params = {
                "area": config.HH_AREA_UZBEKISTAN,
                "per_page": config.HH_PER_PAGE,
                "page": page,
            }
            resp = self._request(config.HH_API_BASE, params=params)
            if resp is None:
                break

            try:
                payload = resp.json()
            except ValueError:
                logger.error("[hh.uz] JSON parse xatosi, sahifa %d", page)
                break

            items = payload.get("items", [])
            if not items:
                logger.info("[hh.uz] Sahifa %d bo'sh, to'xtatildi", page)
                break

            for item in items:
                posting = self._parse_item(item)
                if posting is not None:
                    collected += 1
                    yield posting
                    if collected >= max_records:
                        break

            # Oxirgi sahifaga yetganda to'xtash
            if page >= payload.get("pages", 0) - 1:
                break

        logger.info("[hh.uz] Jami yig'ildi: %d ta e'lon", collected)

    # --- Bitta API obyektini JobPosting ga aylantirish -------------------
    def _parse_item(self, item: dict) -> Optional[JobPosting]:
        try:
            salary = item.get("salary") or {}
            currency = (salary.get("currency") or "UZS").upper()
            # HH ba'zan "UZS" o'rniga boshqa kod beradi; xaritalaymiz
            currency = {"USD": "USD", "RUR": "RUB", "EUR": "EUR"}.get(currency, "UZS")

            return JobPosting(
                source=self.SOURCE_NAME,
                external_id=str(item.get("id", "")),
                title=(item.get("name") or "").strip(),
                company=((item.get("employer") or {}).get("name") or "").strip(),
                city=((item.get("area") or {}).get("name") or "").strip(),
                category=((item.get("professional_roles") or [{}])[0].get("name", "")),
                salary_min=salary.get("from"),
                salary_max=salary.get("to"),
                currency=currency,
                skills=[s.get("name", "") for s in item.get("key_skills", [])],
                description=(item.get("snippet") or {}).get("requirement", "") or "",
                url=item.get("alternate_url", ""),
                published_at=item.get("published_at", ""),
            )
        except (KeyError, TypeError, IndexError) as exc:
            logger.warning("[hh.uz] Obyekt parse xatosi: %s", exc)
            return None
