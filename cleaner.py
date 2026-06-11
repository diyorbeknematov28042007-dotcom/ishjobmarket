"""
cleaner.py — Xom ma'lumotni tahlilga tayyorlash.

Vazifalar:
  1. Maoshni yagona valyutaga (UZS) keltirish.
  2. Tavsif/sarlavhadan ko'nikmalarni ajratish (agar bo'sh bo'lsa).
  3. Kategoriyani normalizatsiya qilish.
  4. Shahar nomlarini standartlashtirish.
"""
from __future__ import annotations

import logging
import re
from typing import Optional

import pandas as pd

import config

logger = logging.getLogger(__name__)

# Shahar nomlari variantlari -> kanonik nom
_CITY_CANON = {
    "ташкент": "Toshkent", "tashkent": "Toshkent", "toshkent": "Toshkent",
    "самарканд": "Samarqand", "samarkand": "Samarqand", "samarqand": "Samarqand",
    "андижан": "Andijon", "andijan": "Andijon", "andijon": "Andijon",
    "наманган": "Namangan", "namangan": "Namangan",
    "фергана": "Farg'ona", "fergana": "Farg'ona", "farg'ona": "Farg'ona",
    "бухара": "Buxoro", "bukhara": "Buxoro", "buxoro": "Buxoro",
    "карши": "Qarshi", "qarshi": "Qarshi",
    "нукус": "Nukus", "nukus": "Nukus",
}


def normalize_salary(row: pd.Series) -> tuple[Optional[float], Optional[float]]:
    """Maoshni UZS ga aylantiradi."""
    cur = (row.get("currency") or "UZS").upper()
    rate = config.EXCHANGE_RATES.get(cur, 1.0)
    smin = row.get("salary_min")
    smax = row.get("salary_max")
    smin = float(smin) * rate if pd.notna(smin) and smin else None
    smax = float(smax) * rate if pd.notna(smax) and smax else None
    return smin, smax


def extract_skills(text: str) -> list[str]:
    """Matndan taksonomiya bo'yicha ko'nikmalarni topadi."""
    if not text:
        return []
    low = f" {text.lower()} "
    found = []
    for canon, variants in config.SKILLS_TAXONOMY.items():
        if any(v in low for v in variants):
            found.append(canon)
    return found


def normalize_category(row: pd.Series) -> str:
    """Lavozim + kategoriya matnidan kanonik kategoriyani aniqlaydi."""
    haystack = f"{row.get('title', '')} {row.get('category', '')}".lower()
    for canon, keywords in config.CATEGORY_KEYWORDS.items():
        if any(k in haystack for k in keywords):
            return canon
    return config.DEFAULT_CATEGORY


def canon_city(city: str) -> str:
    if not city:
        return "Noma'lum"
    return _CITY_CANON.get(city.strip().lower(), city.strip())


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Butun DataFrame ni tozalaydi va yangi ustunlar qo'shadi."""
    if df.empty:
        return df

    df = df.copy()

    # 1. Maosh UZS ga
    salaries = df.apply(normalize_salary, axis=1, result_type="expand")
    df["salary_min_uzs"] = salaries[0]
    df["salary_max_uzs"] = salaries[1]
    # O'rtacha maosh (oraliq markazi)
    df["salary_avg_uzs"] = df[["salary_min_uzs", "salary_max_uzs"]].mean(axis=1)

    # 2. Ko'nikmalar — agar bo'sh bo'lsa, tavsifdan ajratamiz
    def _skills(row):
        existing = (row.get("skills") or "").strip()
        if existing:
            return [s.strip() for s in existing.split(",") if s.strip()]
        return extract_skills(f"{row.get('title', '')} {row.get('description', '')}")

    df["skills_list"] = df.apply(_skills, axis=1)

    # 3. Kategoriya normalizatsiyasi
    df["category_norm"] = df.apply(normalize_category, axis=1)

    # 4. Shahar
    df["city_norm"] = df["city"].apply(canon_city)

    logger.info("Tozalandi: %d qator, %d ustun", len(df), len(df.columns))
    return df
