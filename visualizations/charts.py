"""
visualizations/charts.py — Grafiklar va diagrammalar.

matplotlib (statik PNG) + networkx (ko'nikmalar tarmog'i).
Barcha grafiklar visualizations/output/ ga saqlanadi.
"""
from __future__ import annotations

import logging
import os

import matplotlib
matplotlib.use("Agg")          # GUI yo'q server uchun
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import networkx as nx
import numpy as np
import pandas as pd

import config
from analysis import analyzer

logger = logging.getLogger(__name__)

# Yagona vizual uslub
plt.rcParams.update({
    "figure.dpi": 110,
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
})

# Brend rangi (O'zbekiston bayrog'i ohanglariga ishora: moviy)
PRIMARY = "#1E6FBA"
ACCENT = "#16A34A"
WARN = "#E0532E"


def _save(fig, name: str) -> str:
    path = os.path.join(config.CHARTS_DIR, name)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    logger.info("Grafik saqlandi: %s", path)
    return path


def chart_top_skills(df: pd.DataFrame) -> str:
    data = analyzer.top_skills(df, n=10)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(data["skill"][::-1], data["count"][::-1], color=PRIMARY)
    ax.set_title("Eng ko'p talab qilinadigan 10 ko'nikma")
    ax.set_xlabel("E'lonlar soni")
    for i, v in enumerate(data["count"][::-1]):
        ax.text(v + 0.5, i, str(int(v)), va="center", fontsize=9)
    return _save(fig, "01_top_skills.png")


def chart_jobs_by_city(df: pd.DataFrame) -> str:
    data = analyzer.jobs_by_city(df).head(10)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(data["city"], data["count"], color=ACCENT)
    ax.set_title("Shaharlar bo'yicha ish o'rinlari")
    ax.set_ylabel("E'lonlar soni")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    return _save(fig, "02_jobs_by_city.png")


def chart_jobs_by_category(df: pd.DataFrame) -> str:
    data = analyzer.jobs_by_category(df)
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(data["count"], labels=data["category"], autopct="%1.1f%%",
           startangle=90, pctdistance=0.82,
           wedgeprops=dict(width=0.42, edgecolor="white"))
    ax.set_title("Kategoriyalar bo'yicha talab ulushi")
    return _save(fig, "03_categories_donut.png")


def chart_salary_by_category(df: pd.DataFrame) -> str:
    data = analyzer.salary_by_category(df)
    if data.empty:
        return ""
    fig, ax = plt.subplots(figsize=(9, 5))
    millions = data["mean_uzs"] / 1_000_000
    ax.barh(data["category"][::-1], millions[::-1], color=PRIMARY)
    ax.set_title("Kategoriya bo'yicha o'rtacha maosh")
    ax.set_xlabel("O'rtacha maosh (mln so'm)")
    for i, v in enumerate(millions[::-1]):
        ax.text(v + 0.1, i, f"{v:.1f}", va="center", fontsize=9)
    return _save(fig, "04_salary_by_category.png")


def chart_salary_distribution(df: pd.DataFrame) -> str:
    s = df["salary_avg_uzs"].dropna() / 1_000_000
    if s.empty:
        return ""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(s, bins=25, color=PRIMARY, alpha=0.85, edgecolor="white")
    ax.axvline(s.median(), color=WARN, linestyle="--", linewidth=2,
               label=f"Mediana: {s.median():.1f} mln")
    ax.axvline(s.mean(), color=ACCENT, linestyle="--", linewidth=2,
               label=f"O'rtacha: {s.mean():.1f} mln")
    ax.set_title("Maoshlar taqsimoti")
    ax.set_xlabel("Maosh (mln so'm)")
    ax.set_ylabel("E'lonlar soni")
    ax.legend()
    return _save(fig, "05_salary_distribution.png")


def chart_salary_heatmap(df: pd.DataFrame) -> str:
    pivot = analyzer.salary_heatmap_data(df)
    if pivot.empty:
        return ""
    fig, ax = plt.subplots(figsize=(9, 6))
    matrix = pivot.values / 1_000_000
    im = ax.imshow(matrix, cmap="YlGnBu", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, rotation=35, ha="right")
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title("O'rtacha maosh: Kategoriya × Shahar (mln so'm)")
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            if not np.isnan(val):
                ax.text(j, i, f"{val:.1f}", ha="center", va="center",
                        fontsize=8, color="black")
    fig.colorbar(im, ax=ax, label="mln so'm")
    return _save(fig, "06_salary_heatmap.png")


def chart_skills_network(df: pd.DataFrame) -> str:
    """Ko'nikmalar birga uchrash tarmog'i (qaysi skills birga so'raladi)."""
    edges = analyzer.skills_cooccurrence(df, top_n=18)
    if edges.empty:
        return ""
    G = nx.Graph()
    for _, r in edges.iterrows():
        G.add_edge(r["skill_a"], r["skill_b"], weight=r["weight"])

    fig, ax = plt.subplots(figsize=(11, 9))
    pos = nx.spring_layout(G, k=3.0, iterations=300, seed=7)
    degrees = dict(G.degree())
    node_sizes = [300 + degrees[n] * 150 for n in G.nodes()]
    weights = [G[u][v]["weight"] for u, v in G.edges()]
    max_w = max(weights) if weights else 1

    nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                           node_color=PRIMARY, alpha=0.92, ax=ax)
    nx.draw_networkx_edges(G, pos, width=[1 + 5 * w / max_w for w in weights],
                           edge_color=ACCENT, alpha=0.45, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=9, font_color="#0b3d63",
                            font_weight="bold", ax=ax,
                            bbox=dict(facecolor="white", edgecolor="none",
                                      alpha=0.6, boxstyle="round,pad=0.15"))
    ax.margins(0.18)
    ax.set_title("Ko'nikmalar tarmog'i: qaysi skills birga talab qilinadi")
    ax.axis("off")
    return _save(fig, "07_skills_network.png")


def generate_all(df: pd.DataFrame) -> list[str]:
    """Barcha grafiklarni yaratadi va yo'llar ro'yxatini qaytaradi."""
    funcs = [
        chart_top_skills, chart_jobs_by_city, chart_jobs_by_category,
        chart_salary_by_category, chart_salary_distribution,
        chart_salary_heatmap, chart_skills_network,
    ]
    paths = []
    for fn in funcs:
        try:
            p = fn(df)
            if p:
                paths.append(p)
        except Exception as exc:  # bitta grafik buzilsa, qolganlari davom etadi
            logger.error("Grafik xatosi (%s): %s", fn.__name__, exc)
    return paths
