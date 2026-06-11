"""
reports/telegram_bot.py — Telegram bot orqali hisobot yetkazish.

Buyruqlar:
    /start   — salom va menyu
    /report  — matnli qisqacha tahlil
    /charts  — barcha grafiklarni rasm sifatida yuborish
    /top     — top 10 ko'nikma
    /salary  — maosh statistikasi

Ishga tushirish:
    export TELEGRAM_BOT_TOKEN="<token>"
    python -m reports.telegram_bot

Kutubxona: python-telegram-bot (v20+). Token muhit o'zgaruvchisidan olinadi.
"""
from __future__ import annotations

import logging
import os

import pandas as pd

import config
import storage
import cleaner
from analysis import analyzer

logger = logging.getLogger(__name__)


def _load_df() -> pd.DataFrame:
    store = storage.JobStore()
    df = pd.DataFrame(store.fetch_all())
    store.close()
    return cleaner.clean_dataframe(df) if not df.empty else df


def _report_text(df: pd.DataFrame) -> str:
    s = analyzer.salary_stats(df)
    top = analyzer.top_skills(df, 5)
    lines = [f"📊 *Mehnat bozori tahlili* (jami {len(df)} e'lon)\n",
             "*Top 5 ko'nikma:*"]
    lines += [f"  {i+1}. {r['skill']} — {r['count']}" for i, r in top.iterrows()]
    if s.get("count"):
        lines += ["", "*Maosh (UZS):*",
                  f"  O'rtacha: {s['mean']:,.0f}",
                  f"  Mediana: {s['median']:,.0f}",
                  f"  Min–Max: {s['min']:,.0f} – {s['max']:,.0f}"]
    return "\n".join(lines)


def main():
    # Import shu yerda — kutubxona o'rnatilmagan bo'lsa, qolgan loyiha ishlayveradi
    try:
        from telegram import Update, InputFile
        from telegram.ext import (Application, CommandHandler, ContextTypes)
    except ImportError:
        print("python-telegram-bot o'rnatilmagan. O'rnatish:\n"
              "  pip install python-telegram-bot")
        return

    if not config.TELEGRAM_TOKEN:
        print("TELEGRAM_BOT_TOKEN muhit o'zgaruvchisi o'rnatilmagan.")
        return

    async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Salom! Men O'zbekiston mehnat bozori tahlil botiman.\n\n"
            "/report — qisqacha tahlil\n"
            "/charts — grafiklar\n"
            "/top — top ko'nikmalar\n"
            "/salary — maosh statistikasi"
        )

    async def report(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        df = _load_df()
        if df.empty:
            await update.message.reply_text("Ma'lumot yo'q. Avval main.py ni ishga tushiring.")
            return
        await update.message.reply_text(_report_text(df), parse_mode="Markdown")

    async def charts_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        folder = config.CHARTS_DIR
        pngs = sorted(f for f in os.listdir(folder) if f.endswith(".png"))
        if not pngs:
            await update.message.reply_text("Grafiklar topilmadi. main.py ni ishga tushiring.")
            return
        for png in pngs:
            with open(os.path.join(folder, png), "rb") as f:
                await update.message.reply_photo(InputFile(f), caption=png)

    async def top(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        df = _load_df()
        data = analyzer.top_skills(df, 10)
        text = "\n".join(f"{i+1}. {r['skill']} — {r['count']}"
                         for i, r in data.iterrows())
        await update.message.reply_text("🏆 Top 10 ko'nikma:\n" + text)

    async def salary(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        df = _load_df()
        s = analyzer.salary_stats(df)
        if not s.get("count"):
            await update.message.reply_text("Maosh ma'lumoti yo'q.")
            return
        await update.message.reply_text(
            f"💰 Maosh (UZS):\nO'rtacha: {s['mean']:,.0f}\n"
            f"Mediana: {s['median']:,.0f}\nMin: {s['min']:,.0f}\nMax: {s['max']:,.0f}"
        )

    app = Application.builder().token(config.TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("report", report))
    app.add_handler(CommandHandler("charts", charts_cmd))
    app.add_handler(CommandHandler("top", top))
    app.add_handler(CommandHandler("salary", salary))

    logger.info("Telegram bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
