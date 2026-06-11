"""
config.py — Loyihaning markaziy konfiguratsiyasi.

Barcha yo'llar, manba sozlamalari, ko'nikmalar lug'ati va shaharlar shu yerda.
Bir joyda saqlash kodni qo'llab-quvvatlashni osonlashtiradi.
"""
from __future__ import annotations

import os

# --- Asosiy yo'llar -------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
REPORTS_DIR = os.path.join(BASE_DIR, "reports", "output")
CHARTS_DIR = os.path.join(BASE_DIR, "visualizations", "output")
DB_PATH = os.path.join(DATA_DIR, "database.db")

# Papkalar mavjudligini ta'minlash
for _d in (RAW_DIR, PROCESSED_DIR, REPORTS_DIR, CHARTS_DIR):
    os.makedirs(_d, exist_ok=True)

# --- Scraper sozlamalari --------------------------------------------------
# HH.uz rasmiy API (api.hh.ru). area=2759 -> O'zbekiston.
HH_API_BASE = "https://api.hh.ru/vacancies"
HH_AREA_UZBEKISTAN = 2759          # HH ichki geo-kodi
HH_PER_PAGE = 100                  # API max 100/sahifa
HH_MAX_PAGES = 20                  # 20 * 100 = 2000 ta potentsial e'lon

# OLX.uz ish bo'limi
OLX_BASE = "https://www.olx.uz"
OLX_JOBS_PATH = "/rabota/"

# So'rovlar orasidagi kechikish (sekund) — saytga hurmat va ban'dan saqlanish
REQUEST_DELAY = 1.0
REQUEST_TIMEOUT = 15
MAX_RETRIES = 3

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0 Safari/537.36"
)

# Minimal e'lonlar soni (musobaqa talabi: >= 500)
TARGET_MIN_RECORDS = 500

# --- Valyuta -------------------------------------------------------------
# Tahlilda hammasini UZS (so'm) ga keltiramiz. Taxminiy kurslar.
EXCHANGE_RATES = {
    "UZS": 1.0,
    "USD": 12650.0,
    "RUB": 140.0,
    "EUR": 13700.0,
}

# --- Ko'nikmalar taksonomiyasi -------------------------------------------
# E'lon matnidan ko'nikmalarni topish uchun kalit so'zlar lug'ati.
# Kalit = kanonik nom, qiymat = matnda izlanadigan variantlar (lowercase).
SKILLS_TAXONOMY: dict[str, list[str]] = {
    # Dasturlash tillari
    "Python": ["python", "питон", "пайтон"],
    "JavaScript": ["javascript", "js", "джаваскрипт"],
    "TypeScript": ["typescript", " ts ", "тайпскрипт"],
    "PHP": ["php", "пхп"],
    "Java": ["java", "джава"],
    "C#": ["c#", "c sharp", "си шарп", ".net core", "dotnet"],
    "C++": ["c++", "си плюс"],
    "Go": ["golang", " go "],
    "Kotlin": ["kotlin", "котлин"],
    "Swift": ["swift", "свифт"],
    "SQL": ["sql", "субд"],
    # Frameworklar
    "React": ["react", "реакт"],
    "Vue": ["vue", "вью", "vuejs"],
    "Angular": ["angular", "ангуляр"],
    "Django": ["django", "джанго"],
    "Laravel": ["laravel", "ларавел"],
    "Node.js": ["node.js", "nodejs", "node js"],
    "Flutter": ["flutter", "флаттер"],
    ".NET": [".net", "asp.net"],
    "Spring": ["spring", "спринг"],
    # Ma'lumotlar / ML
    "PostgreSQL": ["postgresql", "postgres", "постгрес"],
    "MySQL": ["mysql", "майскл"],
    "MongoDB": ["mongodb", "монго"],
    "Redis": ["redis", "редис"],
    "Docker": ["docker", "докер"],
    "Kubernetes": ["kubernetes", "k8s", "кубернетес"],
    "Machine Learning": ["machine learning", "ml ", "машинное обучение", "mashinali"],
    "Data Analysis": ["data analysis", "data analyst", "анализ данных", "tahlil"],
    "Excel": ["excel", "эксель"],
    "Power BI": ["power bi", "powerbi"],
    "1C": ["1c", "1с", "1 c"],
    # Dizayn / marketing
    "Figma": ["figma", "фигма"],
    "Photoshop": ["photoshop", "фотошоп", "ps "],
    "UI/UX": ["ui/ux", "ux/ui", "ui ", "ux "],
    "SMM": ["smm", "смм", "social media"],
    "SEO": ["seo", "сео"],
    "Google Ads": ["google ads", "google adwords", "контекстная реклама"],
    "Targeting": ["target", "таргет"],
    # Soft / til
    "English": ["english", "английск", "ingliz tili"],
    "Russian": ["русский язык", "rus tili"],
    "Sales": ["sales", "продаж", "sotuv"],
    "Communication": ["коммуника", "muloqot", "communication"],
    "Project Management": ["project management", "управление проект", "loyiha boshqar"],
    "1C Accounting": ["бухгалтер", "buxgalter", "accounting"],
    "Git": ["git", "гит", "github", "gitlab"],
    "REST API": ["rest api", "restful", "api"],
}

# --- Kategoriyalar (normalizatsiya uchun) --------------------------------
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "IT / Dasturlash": ["developer", "программист", "dasturchi", "backend",
                          "frontend", "devops", "qa", "tester", "software"],
    "Dizayn": ["дизайн", "design", "designer", "ui/ux", "graphic"],
    "Marketing": ["маркетинг", "marketing", "smm", "seo", "таргет", "реклам"],
    "Sotuv / Savdo": ["продаж", "sotuv", "sales", "менеджер по прод"],
    "Buxgalteriya / Moliya": ["бухгалтер", "buxgalter", "финанс", "moliya", "accountant"],
    "Logistika": ["логист", "logistika", "склад", "ombor", "driver", "haydovchi"],
    "Ta'lim": ["учитель", "преподаватель", "o'qituvchi", "teacher", "репетитор"],
    "Tibbiyot": ["врач", "shifokor", "медсестра", "doctor", "nurse"],
    "Mijozlar bilan ishlash": ["оператор", "call center", "support", "qo'llab-quvvatlash"],
    "Boshqaruv": ["директор", "руководитель", "менеджер", "manager", "rahbar"],
}

DEFAULT_CATEGORY = "Boshqa"

# --- Telegram bot --------------------------------------------------------
# Token'ni muhit o'zgaruvchisidan oling (xavfsizlik uchun kodga yozmang!):
#   export TELEGRAM_BOT_TOKEN="123456:ABC..."
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
