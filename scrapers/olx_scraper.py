"""
scrapers/olx_scraper.py — OLX.uz ish e'lonlari uchun scraper.

OLX rasmiy ochiq API bermaydi, shuning uchun HTML ni parse qilamiz.
OLX Next.js ishlatadi: ma'lumotlar ko'pincha sahifadagi
<script id="__NEXT_DATA__"> JSON ichida bo'ladi — buni o'qish
HTML selektorlardan ko'ra mustahkamroq.

ESLATMA (yuridik): scraping'dan oldin OLX foydalanish shartlari (ToS)
va robots.txt ni tekshiring. Bu kod o'quv/tahlil maqsadida,
rate-limit bilan, server yukini oshirmaslik uchun yozilgan.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Iterable, Optional

from bs4 import BeautifulSoup

import config
from scrapers.base_scraper import BaseScraper, JobPosting

logger = logging.getLogger(__name__)


class OLXScraper(BaseScraper):
    SOURCE_NAME = "olx.uz"

    def scrape(self, max_records: int) -> Iterable[JobPosting]:
        collected = 0
        page = 1
        while collected < max_records:
            url = config.OLX_BASE + config.OLX_JOBS_PATH
            resp = self._request(url, params={"page": page})
            if resp is None:
                break

            postings = list(self._parse_html(resp.text))
            if not postings:
                logger.info("[olx.uz] Sahifa %d da e'lon topilmadi, to'xtatildi", page)
                break

            for posting in postings:
                collected += 1
                yield posting
                if collected >= max_records:
                    break

            page += 1
            if page > 50:   # cheksiz tsikldan himoya
                break

        logger.info("[olx.uz] Jami yig'ildi: %d ta e'lon", collected)

    # --- HTML ichidagi __NEXT_DATA__ JSON ni o'qish ----------------------
    def _parse_html(self, html: str) -> Iterable[JobPosting]:
        soup = BeautifulSoup(html, "html.parser")
        script = soup.find("script", id="__NEXT_DATA__")
        if script and script.string:
            try:
                data = json.loads(script.string)
                ads = (
                    data.get("props", {})
                    .get("pageProps", {})
                    .get("ads", [])
                )
                for ad in ads:
                    posting = self._parse_ad(ad)
                    if posting:
                        yield posting
                return
            except (ValueError, KeyError) as exc:
                logger.warning("[olx.uz] __NEXT_DATA__ parse xatosi: %s", exc)

        # Zaxira yo'l: oddiy HTML kartochkalar (selektorlar o'zgarishi mumkin)
        for card in soup.select("[data-cy='l-card']"):
            link = card.find("a", href=True)
            title_el = card.find("h6") or card.find("h4")
            if not (link and title_el):
                continue
            yield JobPosting(
                source=self.SOURCE_NAME,
                external_id=link["href"].rstrip("/").split("/")[-1],
                title=title_el.get_text(strip=True),
                url=config.OLX_BASE + link["href"] if link["href"].startswith("/") else link["href"],
            )

    def _parse_ad(self, ad: dict) -> Optional[JobPosting]:
        try:
            params = {p.get("key"): p for p in ad.get("params", [])}
            salary_param = params.get("salary", {}).get("value", {})
            salary_min = salary_param.get("from")
            salary_max = salary_param.get("to")
            currency = (salary_param.get("currency") or "UZS").upper()

            location = ad.get("location", {})
            city = (location.get("city") or {}).get("name", "")

            return JobPosting(
                source=self.SOURCE_NAME,
                external_id=str(ad.get("id", "")),
                title=(ad.get("title") or "").strip(),
                company="",
                city=city,
                category=(ad.get("category") or {}).get("type", ""),
                salary_min=float(salary_min) if salary_min else None,
                salary_max=float(salary_max) if salary_max else None,
                currency=currency if currency in config.EXCHANGE_RATES else "UZS",
                description=(ad.get("description") or "")[:1000],
                url=ad.get("url", ""),
                published_at=ad.get("created_time", ""),
            )
        except (KeyError, TypeError, ValueError) as exc:
            logger.warning("[olx.uz] E'lon parse xatosi: %s", exc)
            return None
