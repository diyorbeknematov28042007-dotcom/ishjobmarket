"""
reports/exporter.py — Natijalarni eksport qilish.

Formatlar:
  - CSV: tozalangan to'liq dataset.
  - JSON: tahlil xulosasi (dashboardlar / API uchun).
  - Markdown: o'qish uchun qisqacha hisobot.
"""
from __future__ import annotations

import json
import logging
import os

import pandas as pd

import config
from analysis import analyzer

logger = logging.getLogger(__name__)


def export_csv(df: pd.DataFrame) -> str:
    path = os.path.join(config.PROCESSED_DIR, "jobs_clean.csv")
    cols = ["source", "title", "company", "city_norm", "category_norm",
            "salary_min_uzs", "salary_max_uzs", "salary_avg_uzs",
            "currency", "skills", "url", "published_at"]
    export = df[[c for c in cols if c in df.columns]].copy()
    export.to_csv(path, index=False, encoding="utf-8-sig")  # Excel uchun BOM
    logger.info("CSV eksport: %s (%d qator)", path, len(export))
    return path


def export_json(df: pd.DataFrame) -> str:
    path = os.path.join(config.PROCESSED_DIR, "summary.json")
    summary = analyzer.full_summary(df)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    logger.info("JSON eksport: %s", path)
    return path


def export_markdown_summary(df: pd.DataFrame, chart_paths: list[str],
                            trends: pd.DataFrame | None = None) -> str:
    """Inson o'qishi uchun qisqacha tahliliy xulosa."""
    s = analyzer.salary_stats(df)
    top = analyzer.top_skills(df, 10)
    cities = analyzer.jobs_by_city(df).head(5)
    cats = analyzer.jobs_by_category(df)

    lines = [
        "# O'zbekiston Mehnat Bozori — Tahlil Xulosasi\n",
        f"**Jami e'lonlar:** {len(df)}  ",
        f"**Manbalar:** {', '.join(f'{k} ({v})' for k, v in df['source'].value_counts().items())}\n",
        "## Maosh statistikasi (UZS)\n",
    ]
    if s.get("count"):
        lines += [
            f"- Maoshli e'lonlar: {s['count']} ({s['with_salary_pct']}%)",
            f"- Minimal: {s['min']:,.0f} so'm",
            f"- Maksimal: {s['max']:,.0f} so'm",
            f"- O'rtacha: {s['mean']:,.0f} so'm",
            f"- Mediana: {s['median']:,.0f} so'm\n",
        ]
    else:
        lines.append("- Maosh ma'lumoti yetarli emas\n")

    lines.append("## Top 10 ko'nikma\n")
    lines += [f"{i+1}. **{r['skill']}** — {r['count']} e'lon"
              for i, r in top.iterrows()]
    lines.append("")

    lines.append("## Top 5 shahar\n")
    lines += [f"- {r['city']}: {r['count']} e'lon" for _, r in cities.iterrows()]
    lines.append("")

    lines.append("## Kategoriyalar\n")
    lines += [f"- {r['category']}: {r['count']} e'lon" for _, r in cats.iterrows()]
    lines.append("")

    if trends is not None and not trends.empty:
        lines.append("## Trend bashorati (ML) — o'suvchi ko'nikmalar\n")
        growing = trends[trends["direction"] == "o'sish"].head(7)
        lines += [f"- {r['skill']} (slope={r['slope']})"
                  for _, r in growing.iterrows()]
        lines.append("")

    lines.append("## Grafiklar\n")
    for p in chart_paths:
        rel = os.path.relpath(p, config.BASE_DIR)
        name = os.path.basename(p)
        lines.append(f"![{name}]({rel})")
    lines.append("")

    path = os.path.join(config.REPORTS_DIR, "ANALYSIS.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    logger.info("Markdown hisobot: %s", path)
    return path
