"""
scrapers/seed_generator.py — Realistik namunaviy ma'lumot generatori.

Maqsad:
  1. Internet/scraping bloklanganda ham butun pipeline ishlashi (fallback).
  2. Demonstratsiya va testlar uchun barqaror ma'lumot.

Bu SOXTA ma'lumot, lekin O'zbekiston bozori taqsimotlariga yaqin
qilib generatsiya qilingan (shaharlar, maoshlar, ko'nikmalar real nisbatlarda).
Real ishda scraperlar yetarli ma'lumot bersa, bu modul ishlatilmaydi.
"""
from __future__ import annotations

import random
from typing import Iterable

from scrapers.base_scraper import JobPosting

# Lavozim shablonlari: (lavozim, kategoriya, ko'nikmalar puli, maosh oralig'i USD)
_TEMPLATES = [
    ("Python Developer", "IT / Dasturlash",
     ["Python", "Django", "PostgreSQL", "Git", "REST API", "Docker", "SQL"], (600, 2500)),
    ("Frontend Developer", "IT / Dasturlash",
     ["JavaScript", "React", "TypeScript", "Vue", "Git", "Figma"], (500, 2200)),
    ("Backend Developer (PHP)", "IT / Dasturlash",
     ["PHP", "Laravel", "MySQL", "Git", "REST API"], (500, 2000)),
    ("Mobile Developer", "IT / Dasturlash",
     ["Flutter", "Kotlin", "Swift", "Git", "REST API"], (600, 2400)),
    ("DevOps Engineer", "IT / Dasturlash",
     ["Docker", "Kubernetes", "Python", "Git", "PostgreSQL"], (900, 3000)),
    ("Data Analyst", "IT / Dasturlash",
     ["SQL", "Python", "Excel", "Power BI", "Data Analysis"], (500, 1800)),
    ("QA Engineer", "IT / Dasturlash",
     ["SQL", "Git", "Python", "REST API"], (400, 1500)),
    ("UI/UX Designer", "Dizayn",
     ["Figma", "UI/UX", "Photoshop"], (400, 1600)),
    ("Graphic Designer", "Dizayn",
     ["Photoshop", "Figma", "UI/UX"], (300, 1000)),
    ("SMM Manager", "Marketing",
     ["SMM", "Targeting", "Photoshop", "Communication"], (300, 900)),
    ("SEO Specialist", "Marketing",
     ["SEO", "Google Ads", "Data Analysis"], (350, 1100)),
    ("Marketing Manager", "Marketing",
     ["SMM", "SEO", "Google Ads", "Project Management"], (500, 1600)),
    ("Sales Manager", "Sotuv / Savdo",
     ["Sales", "Communication", "Russian", "Excel"], (300, 1200)),
    ("Buxgalter", "Buxgalteriya / Moliya",
     ["1C", "Excel", "1C Accounting"], (300, 900)),
    ("Call Center Operator", "Mijozlar bilan ishlash",
     ["Communication", "Russian", "English"], (200, 500)),
    ("Project Manager", "Boshqaruv",
     ["Project Management", "Communication", "English", "Excel"], (700, 2500)),
    ("Loyiha rahbari (IT)", "Boshqaruv",
     ["Project Management", "English", "Git", "Communication"], (1000, 3500)),
    ("O'qituvchi (IT)", "Ta'lim",
     ["Python", "Communication", "English"], (300, 800)),
]

# Shaharlar va ularning real nisbatga yaqin og'irliklari (Toshkent dominant)
_CITIES = [
    ("Toshkent", 0.52), ("Samarqand", 0.11), ("Andijon", 0.07),
    ("Namangan", 0.06), ("Farg'ona", 0.06), ("Buxoro", 0.05),
    ("Qarshi", 0.04), ("Nukus", 0.03), ("Xiva", 0.02),
    ("Termiz", 0.02), ("Jizzax", 0.02),
]

_COMPANIES = [
    "EPAM Uzbekistan", "Uzum Tech", "MyTaxi", "Click", "Payme",
    "Artel", "UZTELECOM", "TBC Bank UZ", "Anorbank", "IT Park Resident",
    "Najot Ta'lim", "PDP Academy", "Beeline", "Ucell", "Hamkorbank",
    "EFFECT GROUP", "Davr Bank", "Alif Tech", "Workly", "Billz",
]


def _weighted_city() -> str:
    r = random.random()
    cum = 0.0
    for city, w in _CITIES:
        cum += w
        if r <= cum:
            return city
    return _CITIES[0][0]


def generate(n: int = 600, seed: int = 42) -> Iterable[JobPosting]:
    """n ta realistik JobPosting generatsiya qiladi."""
    rng = random.Random(seed)
    random.seed(seed)
    for i in range(n):
        title, category, skill_pool, (lo, hi) = rng.choice(_TEMPLATES)
        # Ko'nikmalarning tasodifiy qism to'plami (3..len)
        k = rng.randint(3, len(skill_pool))
        skills = rng.sample(skill_pool, k)

        # Maosh: USD oralig'idan, ba'zan yo'q (e'lonlarning ~25% maoshsiz)
        has_salary = rng.random() > 0.25
        salary_min = salary_max = None
        currency = "USD"
        if has_salary:
            base = rng.randint(lo, hi)
            salary_min = float(base)
            salary_max = float(base + rng.randint(100, 600))

        yield JobPosting(
            source="seed",
            external_id=f"seed-{i:04d}",
            title=title,
            company=rng.choice(_COMPANIES),
            city=_weighted_city(),
            category=category,
            salary_min=salary_min,
            salary_max=salary_max,
            currency=currency,
            skills=skills,
            description=f"{title}. Talab: {', '.join(skills)}.",
            url=f"https://example.uz/job/{i}",
            published_at="2025-06-01T10:00:00",
        )
