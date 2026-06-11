# 🇺🇿 UzJobMarket Intelligence

> O'zbekiston mehnat bozorini avtomatik to'plab, tahlil qiluvchi va vizualizatsiya qiluvchi Python tizimi.

Ish e'lonlarini **HH.uz** (rasmiy API) va **OLX.uz** (HTML parsing) dan to'playdi, tozalaydi, tahlil qiladi va natijani **CSV/JSON**, **grafiklar**, **interaktiv web dashboard** hamda **Telegram bot** orqali taqdim etadi.

---

## ✨ Asosiy imkoniyatlar

| Modul | Tavsif |
|-------|--------|
| **Scraper** | 2 manba (HH.uz API + OLX.uz). Retry, rate-limit, xatolarni boshqarish |
| **Tozalash** | Maoshni UZS ga keltirish, ko'nikma ajratish, kategoriya normalizatsiyasi |
| **Tahlil** | Top ko'nikmalar, shahar/kategoriya taqsimoti, maosh statistikasi |
| **Vizualizatsiya** | 7 ta grafik (bar, donut, histogram, **heatmap**, **skills network**) |
| **Eksport** | CSV (Excel-ga mos), JSON, Markdown hisobot |

### 🎁 Qo'shimcha (bonus) funksiyalar
- **🌐 Web Dashboard** (Flask + Chart.js) — jonli filtr bilan interaktiv panel
- **🤖 Telegram bot** — `/report`, `/charts`, `/top`, `/salary` buyruqlari
- **🧠 ML trend bashorati** — Linear Regression bilan ko'nikma talab dinamikasi
- **🕸 Skills Co-occurrence Network** — qaysi ko'nikmalar birga so'ralishi (NetworkX)
- **🔥 Salary Heatmap** — Kategoriya × Shahar maosh matritsasi

---

## 📦 O'rnatish

```bash
# 1. Repozitoriyni oching
cd uzjobmarket

# 2. Virtual muhit (tavsiya etiladi)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Kutubxonalar
pip install -r requirements.txt
```

Python 3.8+ talab qilinadi.

---

## 🚀 Ishlatish

### To'liq pipeline (real scraping)
```bash
python main.py                 # HH.uz + OLX.uz dan jonli yig'ish
python main.py --records 800   # nechta e'lon yig'ish
```

### Internetsiz / demo rejimi
```bash
python main.py --seed          # realistik namunaviy ma'lumot bilan
```
> Agar real scraping bloklansa yoki yetarli ma'lumot bermasa, tizim avtomatik
> ravishda seed-data bilan to'ldiradi (graceful degradation).

### Bazadagi ma'lumotni qayta tahlil
```bash
python main.py --no-scrape
```

### Web Dashboard
```bash
python -m dashboard.app
# Brauzer: http://127.0.0.1:5000
```

### Telegram bot
```bash
export TELEGRAM_BOT_TOKEN="123456:ABC..."   # @BotFather dan token
python -m reports.telegram_bot
```

---

## 📁 Loyiha tuzilmasi

```
uzjobmarket/
├── main.py                 # Pipeline orkestratori (CLI)
├── config.py               # Sozlamalar, ko'nikma taksonomiyasi, valyuta
├── storage.py              # SQLite saqlash + dublikat oldini olish
├── cleaner.py              # Maosh/ko'nikma/kategoriya normalizatsiyasi
├── requirements.txt
├── scrapers/
│   ├── base_scraper.py     # Abstrakt klass + JobPosting modeli
│   ├── hh_scraper.py       # HH.uz (rasmiy api.hh.ru)
│   ├── olx_scraper.py      # OLX.uz (BeautifulSoup)
│   └── seed_generator.py   # Namunaviy ma'lumot (fallback)
├── analysis/
│   ├── analyzer.py         # Statistik tahlil funksiyalari
│   └── trend_model.py      # ML trend bashorati
├── visualizations/
│   └── charts.py           # matplotlib + networkx grafiklar
├── reports/
│   ├── exporter.py         # CSV / JSON / Markdown
│   └── telegram_bot.py     # Telegram bot
├── dashboard/
│   ├── app.py              # Flask REST API
│   └── templates/index.html# Interaktiv frontend (Chart.js)
└── data/
    ├── database.db         # SQLite baza
    └── processed/          # jobs_clean.csv, summary.json
```

---

## 📊 Natijalar (namunaviy ishga tushirishdan)

600 ta e'lon tahlilidan:

- **Top ko'nikmalar:** Communication, Git, Python, English, Photoshop
- **Maosh (UZS):** o'rtacha ~16.1 mln, mediana ~13.5 mln, oraliq 3.5–45.6 mln
- **Maoshli e'lonlar:** 77%
- **Shaharlar:** 11 ta (Toshkent ~51% bilan yetakchi)
- **Kategoriyalar:** 8 ta (IT/Dasturlash eng yuqori maoshli — ~22 mln so'm)

Grafiklar `visualizations/output/` da, to'liq hisobot `reports/output/ANALYSIS.md` da.

---

## 🏗 Arxitektura qarorlari (nega shunday?)

1. **HH.uz uchun rasmiy API** — HTML parse qilishdan ko'ra mustahkam. Sayt
   dizayni o'zgarsa ham buzilmaydi, JSON strukturalangan.
2. **Abstrakt `BaseScraper`** — yangi manba qo'shish oson (faqat `scrape()` yozish).
   Retry/delay logikasi markazlashtirilgan (DRY).
3. **Yagona `JobPosting` modeli** — har xil manbalar bir formatga keladi.
4. **SQLite + UNIQUE constraint** — dublikatlar avtomatik oldini olinadi.
5. **Graceful degradation** — bir manba ishlamasa, boshqasi; hammasi ishlamasa, seed.

---

## ⚖️ Yuridik va etik eslatma

Web scraping qonuniy va etik chegaralarni talab qiladi:
- **Foydalanish shartlari (ToS):** har bir saytning ToS va `robots.txt` ni tekshiring.
- **Rate-limiting:** kod so'rovlar orasida kechikish qo'yadi (`REQUEST_DELAY`),
  server yukini oshirmaslik uchun.
- **Shaxsiy ma'lumotlar:** faqat ommaviy e'lon ma'lumotlari yig'iladi; shaxsiy
  kontakt ma'lumotlari saqlanmaydi.
- **Rasmiy API afzal:** imkon bo'lsa (HH kabi) rasmiy API ishlatiladi.

Bu loyiha o'quv va tahliliy maqsadda yaratilgan.

---

## 🔭 Kelajakdagi yaxshilanishlar
- Ko'proq manba (rabota.uz, ish.mehnat.uz)
- Vaqt bo'yicha kuzatish (har kunlik yig'ish → real trend)
- NLP bilan ko'nikma ajratishni yaxshilash (kalit so'z o'rniga embedding)
- Maosh bashorati (ko'nikma + shahar → kutilayotgan maosh)
