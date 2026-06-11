"""
dashboard/app.py — Flask web interfeysi (interaktiv dashboard).

REST API endpointlari ma'lumotni JSON sifatida beradi, frontend (Chart.js)
ularni interaktiv grafiklarga aylantiradi. Shahar/kategoriya bo'yicha filtr bor.

Ishga tushirish (lokal):
    python -m dashboard.app
    Brauzerda: http://127.0.0.1:5000

Deploy (Render):
    gunicorn dashboard.app:app --bind 0.0.0.0:$PORT
"""
from __future__ import annotations

import logging

import pandas as pd
from flask import Flask, jsonify, render_template, request

import config
import storage
import cleaner
from analysis import analyzer, trend_model
from scrapers import seed_generator

logger = logging.getLogger(__name__)

app = Flask(__name__)

# Ma'lumotni bir marta yuklab, keshda saqlaymiz (har so'rovda bazaga bormaslik)
_CACHE: dict[str, pd.DataFrame] = {}


def _ensure_data():
    """
    Baza bo'sh bo'lsa, avtomatik seed qiladi.

    Bu deploy (Render/Railway) uchun muhim: bepul tarifda fayl tizimi
    vaqtinchalik va konsol yo'q, shuning uchun dashboard o'zini-o'zi
    to'ldira olishi kerak. Real ishda main.py scraping bilan to'ldiradi.
    """
    store = storage.JobStore()
    if store.count() == 0:
        logger.info("Baza bo'sh — namunaviy ma'lumot bilan to'ldirilmoqda...")
        store.save_many(seed_generator.generate(config.TARGET_MIN_RECORDS + 100))
    store.close()


def get_df() -> pd.DataFrame:
    if "df" not in _CACHE:
        _ensure_data()
        store = storage.JobStore()
        raw = pd.DataFrame(store.fetch_all())
        store.close()
        _CACHE["df"] = cleaner.clean_dataframe(raw) if not raw.empty else raw
    return _CACHE["df"]


def _filtered() -> pd.DataFrame:
    """URL parametrlari bo'yicha filtrlash (?city=...&category=...)."""
    df = get_df()
    if df.empty:
        return df
    city = request.args.get("city")
    category = request.args.get("category")
    if city and city != "all":
        df = df[df["city_norm"] == city]
    if category and category != "all":
        df = df[df["category_norm"] == category]
    return df


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
   
    try:
        store = storage.JobStore()
        count = store.count()
        store.close()
        return jsonify({"status": "ok", "jobs": count}), 200
    except Exception as exc:
        logger.error("Health check xatosi: %s", exc)
        return jsonify({"status": "error", "detail": str(exc)}), 503


@app.route("/api/stats")
def api_stats():
    df = _filtered()
    s = analyzer.salary_stats(df)
    return jsonify({
        "total": len(df),
        "salary": s,
        "cities": analyzer.jobs_by_city(get_df())["city"].tolist(),
        "categories": analyzer.jobs_by_category(get_df())["category"].tolist(),
    })


@app.route("/api/skills")
def api_skills():
    return jsonify(analyzer.top_skills(_filtered(), 10).to_dict("records"))


@app.route("/api/cities")
def api_cities():
    return jsonify(analyzer.jobs_by_city(_filtered()).head(10).to_dict("records"))


@app.route("/api/categories")
def api_categories():
    return jsonify(analyzer.jobs_by_category(_filtered()).to_dict("records"))


@app.route("/api/salary_by_category")
def api_salary_cat():
    df = analyzer.salary_by_category(_filtered())
    df = df.copy()
    if not df.empty:
        df["mean_mln"] = (df["mean_uzs"] / 1_000_000).round(1)
    return jsonify(df.to_dict("records"))


@app.route("/api/trends")
def api_trends():
    return jsonify(trend_model.predict_skill_trends(_filtered()).head(10).to_dict("records"))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(debug=True, port=5000)
