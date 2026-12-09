"""
dashboard_generator.py
Genera le figure della dashboard (PNG) a partire dai risultati GIA' calcolati
da solver.py. Questo modulo non esegue alcuna ottimizzazione.

Figure prodotte (cartella assets/img):
  fig1_scenario_A.png     schema del percorso TSP
  fig2_scenario_B.png     schema dei due percorsi VRP
  fig3_sensibilita.png    costo totale A vs B al variare del costo orario
  fig4_dashboard.png      riepilogo: scomposizione costi + tabella
"""
import os

import matplotlib
matplotlib.use("Agg")  # nessuna finestra: salva direttamente su file
import matplotlib.pyplot as plt

import config

COLORS = {"A": "#1f77b4", "B1": "#d62728", "B2": "#2ca02c"}


def _ensure_dir():
    os.makedirs(config.IMG_DIR, exist_ok=True)


def _xy(node):
    lat, lon = config.COORDS[node]
    return lon, lat


def _draw_route(ax, route, color, label):
    path = [config.DEPOT] + list(route) + [config.DEPOT]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        xa, ya = _xy(a)
        xb, yb = _xy(b)
        ax.annotate(
            "", xy=(xb, yb), xytext=(xa, ya),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=2,
                            shrinkA=9, shrinkB=9,
                            connectionstyle="arc3,rad=0.12"),
        )
    ax.plot([], [], color=color, lw=2, label=label)


def _draw_nodes(ax):
    for n, name in enumerate(config.NODES):
        x, y = _xy(n)
        if n == config.DEPOT:
            ax.scatter(x, y, s=260, marker="s", color="black", zorder=5)
            ax.annotate(name + " (hub)", (x, y), textcoords="offset points",
                        xytext=(8, 8), fontsize=9, fontweight="bold")
        else:
            ax.scatter(x, y, s=130, color="#ffcc00", edgecolor="black", zorder=5)
            ax.annotate(f"{name}\n{config.DEMANDS[n]} kg", (x, y),
                        textcoords="offset points", xytext=(8, -18), fontsize=8)


def _style_map(ax, title):
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Longitudine")
    ax.set_ylabel("Latitudine")
    ax.grid(alpha=0.25)
    ax.set_aspect("equal", adjustable="datalim")


def fig_scenario_a(res_a):
    r = res_a["routes"][0]
    fig, ax = plt.subplots(figsize=(8, 6.5))
    _draw_route(ax, r, COLORS["A"],
                f"Giro unico: {res_a['km']} km, {res_a['load_per_route'][0]} kg")
    _draw_nodes(ax)
    _style_map(ax, "Scenario A - TSP, un veicolo da 1.000 kg")
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(config.IMG_DIR, "fig1_scenario_A.png"), dpi=200)
    plt.close(fig)


def fig_scenario_b(res_b):
    fig, ax = plt.subplots(figsize=(8, 6.5))
    for i, (r, key) in enumerate(zip(res_b["routes"], ["B1", "B2"])):
        _draw_route(ax, r, COLORS[key],
                    f"Veicolo {i+1}: {res_b['km_per_route'][i]} km, "
                    f"{res_b['load_per_route'][i]} kg")
    _draw_nodes(ax)
    _style_map(ax, "Scenario B - VRP, due veicoli da 600 kg")
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(config.IMG_DIR, "fig2_scenario_B.png"), dpi=200)
    plt.close(fig)


def fig_sensitivity(rows, w_star):
    w = [r["wage"] for r in rows]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.plot(w, [r["cost_a"] for r in rows], "o-", color=COLORS["A"],
            lw=2, label="Scenario A (TSP)")
    ax.plot(w, [r["cost_b"] for r in rows], "s-", color=COLORS["B1"],
            lw=2, label="Scenario B (VRP)")
    for r in rows:
        ax.annotate(f"{r['cost_a']:.0f}", (r["wage"], r["cost_a"]),
                    textcoords="offset points", xytext=(0, -14),
                    ha="center", fontsize=8, color=COLORS["A"])
        ax.annotate(f"{r['cost_b']:.0f}", (r["wage"], r["cost_b"]),
                    textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8, color=COLORS["B1"])
    if w_star is not None and config.WAGE_MIN <= w_star <= config.WAGE_MAX:
        ax.axvline(w_star, ls="--", color="gray")
    ax.set_title("Sensibilita' al costo orario dell'autista", fontweight="bold")
    ax.set_xlabel("Costo autista (EUR/h)")
    ax.set_ylabel("Costo giornaliero totale (EUR)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(config.IMG_DIR, "fig3_sensibilita.png"), dpi=200)
    plt.close(fig)


def fig_dashboard(res_a, res_b, rows, wage):
    fig = plt.figure(figsize=(12, 7))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1])

    # Barre impilate: scomposizione costi al costo orario di riferimento
    ax1 = fig.add_subplot(gs[0, 0])
    labels = ["A - TSP", "B - VRP"]
    rental = [res_a["rental"], res_b["rental"]]
    km_c = [res_a["km_cost"], res_b["km_cost"]]
    lab = [res_a["labour"], res_b["labour"]]
    ax1.bar(labels, rental, label="Noleggio", color="#8c564b")
    ax1.bar(labels, km_c, bottom=rental, label="Chilometri", color="#ff7f0e")
    bottoms = [r + k for r, k in zip(rental, km_c)]
    ax1.bar(labels, lab, bottom=bottoms, label="Manodopera", color="#9467bd")
    for i, tot in enumerate([res_a["total"], res_b["total"]]):
        ax1.text(i, tot + 4, f"{tot:.2f} EUR", ha="center", fontweight="bold")
    ax1.set_title(f"Scomposizione costi (autista {wage} EUR/h)", fontsize=10,
                  fontweight="bold")
    ax1.set_ylabel("EUR / giorno")
    ax1.set_ylim(0, max(res_a["total"], res_b["total"]) * 1.15)
    ax1.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1.0))

    # Curva sensibilita'
    ax2 = fig.add_subplot(gs[0, 1])
    w = [r["wage"] for r in rows]
    ax2.plot(w, [r["cost_a"] for r in rows], "o-", color=COLORS["A"], label="A")
    ax2.plot(w, [r["cost_b"] for r in rows], "s-", color=COLORS["B1"], label="B")
    ax2.set_title("Sensibilita' al costo orario", fontsize=10, fontweight="bold")
    ax2.set_xlabel("EUR/h")
    ax2.set_ylabel("EUR / giorno")
    ax2.grid(alpha=0.3)
    ax2.legend()

    # Tabella riepilogo
    ax3 = fig.add_subplot(gs[1, :])
    ax3.axis("off")
    header = ["Costo autista (EUR/h)", "Costo A (EUR)", "Costo B (EUR)",
              "B - A (EUR)", "Piu' conveniente"]
    cells = [[r["wage"], f"{r['cost_a']:.2f}", f"{r['cost_b']:.2f}",
              f"{r['diff']:+.2f}", r["best"]] for r in rows]
    tab = ax3.table(cellText=cells, colLabels=header, loc="center",
                    cellLoc="center")
    tab.auto_set_font_size(False)
    tab.set_fontsize(9)
    tab.scale(1, 1.5)
    fig.suptitle("Dashboard PW 23 - Confronto TSP vs VRP", fontsize=13,
                 fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(config.IMG_DIR, "fig4_dashboard.png"), dpi=200)
    plt.close(fig)


def generate_all(res_a, res_b, rows, w_star):
    """Punto di ingresso: produce tutte le figure."""
    _ensure_dir()
    fig_scenario_a(res_a)
    fig_scenario_b(res_b)
    fig_sensitivity(rows, w_star)
    fig_dashboard(res_a, res_b, rows, config.WAGE_BASE)
    return sorted(os.listdir(config.IMG_DIR))
