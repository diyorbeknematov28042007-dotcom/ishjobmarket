"""
analysis/analyzer.py — Asosiy tahlil moduli.

Har bir funksiya pandas DataFrame qabul qiladi va strukturalangan
natija (dict yoki DataFrame) qaytaradi. Vizualizatsiya alohida modulda.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations

import pandas as pd


def top_skills(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Eng ko'p talab qilinadigan n ta ko'nikma."""
    counter: Counter = Counter()
    for skills in df["skills_list"]:
        counter.update(skills)
    data = counter.most_common(n)
    return pd.DataFrame(data, columns=["skill", "count"])


def skills_cooccurrence(df: pd.DataFrame, top_n: int = 12) -> pd.DataFrame:
    """
    Ko'nikmalarning birga uchrashi: "X bilan birga ko'pincha Y so'raladi".
    Network grafik uchun chekka (edge) ro'yxatini qaytaradi.
    """
    pair_counter: Counter = Counter()
    for skills in df["skills_list"]:
        unique = sorted(set(skills))
        for a, b in combinations(unique, 2):
            pair_counter[(a, b)] += 1
    rows = [(a, b, c) for (a, b), c in pair_counter.most_common(top_n)]
    return pd.DataFrame(rows, columns=["skill_a", "skill_b", "weight"])


def jobs_by_city(df: pd.DataFrame) -> pd.DataFrame:
    """Shaharlar bo'yicha ish o'rinlari taqsimoti."""
    counts = df["city_norm"].value_counts().reset_index()
    counts.columns = ["city", "count"]
    return counts


def jobs_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Kategoriyalar bo'yicha taqsimot."""
    counts = df["category_norm"].value_counts().reset_index()
    counts.columns = ["category", "count"]
    return counts


def salary_stats(df: pd.DataFrame) -> dict:
    """Umumiy maosh statistikasi (UZS)."""
    s = df["salary_avg_uzs"].dropna()
    if s.empty:
        return {"count": 0}
    return {
        "count": int(s.count()),
        "min": float(s.min()),
        "max": float(s.max()),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "with_salary_pct": round(100 * s.count() / len(df), 1),
    }


def salary_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Kategoriya bo'yicha o'rtacha maosh (UZS)."""
    grp = (
        df.dropna(subset=["salary_avg_uzs"])
        .groupby("category_norm")["salary_avg_uzs"]
        .agg(["count", "mean", "min", "max"])
        .reset_index()
        .sort_values("mean", ascending=False)
    )
    grp.columns = ["category", "count", "mean_uzs", "min_uzs", "max_uzs"]
    return grp


def salary_heatmap_data(df: pd.DataFrame, top_cities: int = 6,
                        top_cats: int = 6) -> pd.DataFrame:
    """Shahar × Kategoriya o'rtacha maosh matritsasi (heatmap uchun)."""
    valid = df.dropna(subset=["salary_avg_uzs"])
    cities = valid["city_norm"].value_counts().head(top_cities).index
    cats = valid["category_norm"].value_counts().head(top_cats).index
    sub = valid[valid["city_norm"].isin(cities) & valid["category_norm"].isin(cats)]
    pivot = sub.pivot_table(
        index="category_norm", columns="city_norm",
        values="salary_avg_uzs", aggfunc="mean",
    )
    return pivot


def full_summary(df: pd.DataFrame) -> dict:
    """Barcha tahlillarni bitta lug'atda yig'adi (hisobot uchun)."""
    return {
        "total_jobs": len(df),
        "sources": df["source"].value_counts().to_dict(),
        "top_skills": top_skills(df).to_dict("records"),
        "by_city": jobs_by_city(df).to_dict("records"),
        "by_category": jobs_by_category(df).to_dict("records"),
        "salary_stats": salary_stats(df),
        "salary_by_category": salary_by_category(df).to_dict("records"),
    }
