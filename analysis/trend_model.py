"""
analysis/trend_model.py — Mashinali o'rganish: ko'nikmalar talab trendini bashorat.

Soddalashtirilgan yondashuv (interpretatsiya qilinadigan, kichik ma'lumotga mos):
  - E'lonlarning chop etilgan sanasini olamiz.
  - Har bir ko'nikma uchun haftalik chastotani hisoblaymiz.
  - Linear Regression bilan keyingi davr talabini bashorat qilamiz.

Eslatma: ozgina ma'lumotda bu ko'rsatkich illyustrativ. Ko'p ma'lumotda
(masalan, oylar davomida yig'ilgan) bashorat ishonchliroq bo'ladi.
"""
from __future__ import annotations

import logging
from collections import defaultdict

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def predict_skill_trends(df: pd.DataFrame, horizon: int = 1) -> pd.DataFrame:
    """
    Har bir ko'nikma uchun trend yo'nalishi (o'sish/pasayish) va
    keyingi davr uchun bashorat qiladi.
    """
    if "published_at" not in df.columns:
        logger.warning("published_at ustuni yo'q — trend bashorat o'tkazib yuborildi")
        return pd.DataFrame()

    df = df.copy()
    df["date"] = pd.to_datetime(df["published_at"], errors="coerce", utc=True)
    df = df.dropna(subset=["date"])
    if df.empty or df["date"].nunique() < 3:
        # Ma'lumot bir necha kunga tegishli bo'lsa, sun'iy davr yaratamiz
        return _synthetic_trends(df)

    df["period"] = df["date"].dt.to_period("W").astype(str)
    periods = sorted(df["period"].unique())
    period_idx = {p: i for i, p in enumerate(periods)}

    # Ko'nikma x davr chastotasi
    freq: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for _, row in df.iterrows():
        idx = period_idx[row["period"]]
        for sk in row["skills_list"]:
            freq[sk][idx] += 1

    rows = []
    for skill, series in freq.items():
        xs = np.array(sorted(series.keys()), dtype=float)
        ys = np.array([series[int(x)] for x in xs], dtype=float)
        if len(xs) < 2:
            continue
        # y = a*x + b  (eng kichik kvadratlar)
        a, b = np.polyfit(xs, ys, 1)
        next_x = xs.max() + horizon
        pred = max(0.0, a * next_x + b)
        rows.append({
            "skill": skill,
            "slope": round(float(a), 3),
            "direction": "o'sish" if a > 0.05 else ("pasayish" if a < -0.05 else "barqaror"),
            "predicted_next": round(float(pred), 1),
        })

    result = pd.DataFrame(rows).sort_values("slope", ascending=False)
    return result


def _synthetic_trends(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sana ma'lumoti yetarli emas — joriy chastotaga asoslangan
    illyustrativ trend (eng ommabop ko'nikmalar 'o'sish'da deb taxmin).
    """
    from collections import Counter
    c: Counter = Counter()
    for skills in df["skills_list"]:
        c.update(skills)
    rows = []
    for skill, count in c.most_common(15):
        # Oddiy evristika: yuqori chastota -> ijobiy trend signali
        slope = round((count / max(1, len(df))) * 10, 3)
        rows.append({
            "skill": skill,
            "slope": slope,
            "direction": "o'sish" if slope > 0.3 else "barqaror",
            "predicted_next": count,
        })
    return pd.DataFrame(rows)
