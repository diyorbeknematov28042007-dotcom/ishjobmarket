"""
main.py — Pipeline orkestratori.

Bosqichlar:  scrape -> store -> clean -> analyze -> visualize -> export

Ishlatish:
    python main.py                 # to'liq pipeline (real scraping)
    python main.py --seed          # internetsiz, namunaviy ma'lumot bilan
    python main.py --records 800   # nechta e'lon yig'ish
    python main.py --no-scrape     # bazadagi mavjud ma'lumotni qayta tahlil
"""
from __future__ import annotations

import argparse
import logging
import sys

import pandas as pd

import config
import cleaner
import storage
from analysis import analyzer, trend_model
from reports import exporter
from scrapers import seed_generator
from scrapers.hh_scraper import HHScraper
from scrapers.olx_scraper import OLXScraper
from visualizations import charts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("main")


def run_scrapers(store: storage.JobStore, max_records: int, use_seed: bool) -> int:
    """Manbalardan ma'lumot yig'ib bazaga saqlaydi. Yangi qatorlar sonini qaytaradi."""
    if use_seed:
        logger.info("SEED rejimi: namunaviy ma'lumot generatsiya qilinmoqda...")
        return store.save_many(seed_generator.generate(max_records))

    total_new = 0
    per_source = max_records // 2

    for ScraperCls, name in [(HHScraper, "HH.uz"), (OLXScraper, "OLX.uz")]:
        logger.info("=== %s dan yig'ish boshlandi ===", name)
        try:
            scraper = ScraperCls()
            new = store.save_many(scraper.scrape(per_source))
            total_new += new
            logger.info("%s dan %d ta yangi e'lon saqlandi", name, new)
        except Exception as exc:
            logger.error("%s scraper xatosi: %s", name, exc)

    # Agar real scraping yetarli ma'lumot bermasa — seed bilan to'ldiramiz
    if store.count() < config.TARGET_MIN_RECORDS:
        need = config.TARGET_MIN_RECORDS - store.count()
        logger.warning(
            "Yetarli ma'lumot yo'q (%d < %d). Seed bilan to'ldirilmoqda (+%d).",
            store.count(), config.TARGET_MIN_RECORDS, need,
        )
        total_new += store.save_many(seed_generator.generate(need + 50))

    return total_new


def main():
    parser = argparse.ArgumentParser(description="O'zbekiston mehnat bozori tahlili")
    parser.add_argument("--seed", action="store_true",
                        help="Internetsiz, namunaviy ma'lumot bilan ishlash")
    parser.add_argument("--no-scrape", action="store_true",
                        help="Yig'ishni o'tkazib, bazadagi ma'lumotni tahlil qilish")
    parser.add_argument("--records", type=int, default=600,
                        help="Yig'iladigan e'lonlar soni (default: 600)")
    args = parser.parse_args()

    store = storage.JobStore()

    # 1. Yig'ish
    if not args.no_scrape:
        run_scrapers(store, args.records, use_seed=args.seed)
    logger.info("Bazada jami: %d ta e'lon", store.count())

    if store.count() == 0:
        logger.error("Ma'lumot yo'q. --seed bilan urinib ko'ring.")
        sys.exit(1)

    # 2. Yuklash va tozalash
    df = pd.DataFrame(store.fetch_all())
    df = cleaner.clean_dataframe(df)

    # 3. Tahlil
    logger.info("Tahlil qilinmoqda...")
    summary = analyzer.full_summary(df)
    logger.info("Top ko'nikma: %s",
                summary["top_skills"][0] if summary["top_skills"] else "—")

    # 4. ML trend
    trends = trend_model.predict_skill_trends(df)

    # 5. Vizualizatsiya
    logger.info("Grafiklar yaratilmoqda...")
    chart_paths = charts.generate_all(df)

    # 6. Eksport
    exporter.export_csv(df)
    exporter.export_json(df)
    md = exporter.export_markdown_summary(df, chart_paths, trends)

    store.close()

    logger.info("=" * 55)
    logger.info("TAYYOR. Natijalar:")
    logger.info("  - CSV:    data/processed/jobs_clean.csv")
    logger.info("  - JSON:   data/processed/summary.json")
    logger.info("  - Hisobot: %s", md)
    logger.info("  - Grafiklar: %d ta (visualizations/output/)", len(chart_paths))
    logger.info("=" * 55)


if __name__ == "__main__":
    main()
