"""
html_generator.py
Genera la pagina HTML (index.html + style.css) con contesto, dati, grafi delle
soluzioni ottime e grafici di confronto dei costi al variare dei prezzi unitari.
I grafici sono SVG scritti direttamente (nessuna libreria esterna, nessuna
connessione di rete): la pagina si apre in qualsiasi browser.
"""
import os
import shutil
from datetime import datetime
from html import escape

import config
import solver

W, H = 640, 400
COL_A, COL_B1, COL_B2 = "#1f77b4", "#d62728", "#2ca02c"


# ------------------------------------------------------------------ SVG utils
def _fmt(v):
    return f"{v:.1f}"


def _nodes_xy(w=W, h=H, pad=70):
    lons = [config.COORDS[n][1] for n in config.COORDS]
    lats = [config.COORDS[n][0] for n in config.COORDS]
    x0, x1, y0, y1 = min(lons), max(lons), min(lats), max(lats)
    pos = {}
    for n, (lat, lon) in config.COORDS.items():
        x = pad + (lon - x0) / (x1 - x0) * (w - 2 * pad)
        y = h - pad - (lat - y0) / (y1 - y0) * (h - 2 * pad)
        pos[n] = (x, y)
    return pos


def _node_svg(pos, with_demand=True):
    out = []
    for n, name in enumerate(config.NODES):
        x, y = pos[n]
        right = x > W * 0.68          # etichette a sinistra se il nodo e' al bordo destro
        tx = x - 13 if right else x + 13
        anc = ' text-anchor="end"' if right else ""
        if n == config.DEPOT:
            out.append(f'<rect x="{x-10}" y="{y-10}" width="20" height="20" fill="#111"/>')
            out.append(f'<text x="{x+14}" y="{y-8}" font-size="13" font-weight="700">{escape(name)} (hub)</text>')
        else:
            out.append(f'<circle cx="{_fmt(x)}" cy="{_fmt(y)}" r="9" fill="#ffcc00" stroke="#111"/>')
            out.append(f'<text x="{_fmt(tx)}" y="{_fmt(y-6)}" font-size="12" font-weight="600"{anc} '
                       f'paint-order="stroke" stroke="#fff" stroke-width="3">{escape(name)}</text>')
            if with_demand:
                out.append(f'<text x="{_fmt(tx)}" y="{_fmt(y+9)}" font-size="11" fill="#555"{anc} '
                           f'paint-order="stroke" stroke="#fff" stroke-width="3">{config.DEMANDS[n]} kg</text>')
    return "\n".join(out)


def _defs():
    return ('<defs>' + "".join(
        f'<marker id="ar{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        for i, c in enumerate([COL_A, COL_B1, COL_B2])) + '</defs>')


def graph_instance_svg():
    """Grafo completo dell'istanza con le distanze sugli archi."""
    pos = _nodes_xy()
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Grafo dell\'istanza">']
    n = len(config.NODES)
    for i in range(n):
        for j in range(i + 1, n):
            (xa, ya), (xb, yb) = pos[i], pos[j]
            parts.append(f'<line x1="{_fmt(xa)}" y1="{_fmt(ya)}" x2="{_fmt(xb)}" y2="{_fmt(yb)}" stroke="#c4cbc3" stroke-width="1"/>')
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            parts.append(f'<text x="{_fmt(mx)}" y="{_fmt(my)}" font-size="10" fill="#6b776f" text-anchor="middle" '
                         f'paint-order="stroke" stroke="#fff" stroke-width="3">{config.DIST[i][j]:g}</text>')
    parts.append(_node_svg(pos))
    parts.append("</svg>")
    return "\n".join(parts)


def graph_routes_svg(routes, colors, markers, labels):
    pos = _nodes_xy()
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Percorsi ottimi">', _defs()]
    for r, col, mk in zip(routes, colors, markers):
        path = [config.DEPOT] + list(r) + [config.DEPOT]
        for a, b in zip(path, path[1:]):
            (xa, ya), (xb, yb) = pos[a], pos[b]
            dx, dy = xb - xa, yb - ya
            L = (dx * dx + dy * dy) ** 0.5 or 1
            ux, uy = dx / L, dy / L
            sx, sy, ex, ey = xa + ux * 14, ya + uy * 14, xb - ux * 14, yb - uy * 14
            cx = (xa + xb) / 2 - uy * 22
            cy = (ya + yb) / 2 + ux * 22
            parts.append(f'<path d="M{_fmt(sx)},{_fmt(sy)} Q{_fmt(cx)},{_fmt(cy)} {_fmt(ex)},{_fmt(ey)}" '
                         f'fill="none" stroke="{col}" stroke-width="2.4" marker-end="url(#ar{mk})"/>')
            parts.append(f'<text x="{_fmt(cx)}" y="{_fmt(cy)}" font-size="11" fill="{col}" font-weight="700" '
                         f'text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3">{config.DIST[a][b]:g}</text>')
    parts.append(_node_svg(pos))
    for i, (lab, col) in enumerate(zip(labels, colors)):
        y = 22 + i * 18
        parts.append(f'<line x1="14" y1="{y-4}" x2="40" y2="{y-4}" stroke="{col}" stroke-width="3"/>'
                     f'<text x="46" y="{y}" font-size="12">{escape(lab)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def line_chart(xs, series, xlabel, ylabel, vline=None, vlabel="", fmt_x=lambda v: f"{v:g}"):
    ml, mr, mt, mb = 62, 20, 20, 52
    ys = [y for _, v, _ in series for y in v]
    ylo, yhi = min(ys), max(ys)
    pad = (yhi - ylo) * 0.12 or 1
    ylo, yhi = ylo - pad, yhi + pad
    xlo, xhi = min(xs), max(xs)
    sx = lambda x: ml + (x - xlo) / (xhi - xlo) * (W - ml - mr)
    sy = lambda y: H - mb - (y - ylo) / (yhi - ylo) * (H - mt - mb)
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(ylabel)} vs {escape(xlabel)}">']
    for k in range(6):
        yv = ylo + (yhi - ylo) * k / 5
        p.append(f'<line x1="{ml}" y1="{_fmt(sy(yv))}" x2="{W-mr}" y2="{_fmt(sy(yv))}" stroke="#e3e7e1"/>'
                 f'<text x="{ml-8}" y="{_fmt(sy(yv)+4)}" font-size="11" text-anchor="end" fill="#555">{yv:.0f}</text>')
    for k in range(6):
        xv = xlo + (xhi - xlo) * k / 5
        p.append(f'<text x="{_fmt(sx(xv))}" y="{H-mb+18}" font-size="11" text-anchor="middle" fill="#555">{fmt_x(xv)}</text>')
    p.append(f'<line x1="{ml}" y1="{H-mb}" x2="{W-mr}" y2="{H-mb}" stroke="#333"/>'
             f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{H-mb}" stroke="#333"/>')
    p.append(f'<text x="{(ml+W-mr)/2}" y="{H-10}" font-size="12" text-anchor="middle">{escape(xlabel)}</text>')
    p.append(f'<text transform="translate(16,{(mt+H-mb)/2}) rotate(-90)" font-size="12" text-anchor="middle">{escape(ylabel)}</text>')
    if vline is not None and xlo <= vline <= xhi:
        p.append(f'<line x1="{_fmt(sx(vline))}" y1="{mt}" x2="{_fmt(sx(vline))}" y2="{H-mb}" stroke="#888" stroke-dasharray="5 4"/>'
                 f'<text x="{_fmt(sx(vline)+5)}" y="{mt+12}" font-size="11" fill="#555">{escape(vlabel)}</text>')
    for i, (name, vals, col) in enumerate(series):
        pts = " ".join(f"{_fmt(sx(x))},{_fmt(sy(y))}" for x, y in zip(xs, vals))
        p.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.6"/>')
        ly = mt + 14 + i * 16
        p.append(f'<line x1="{ml+10}" y1="{ly-4}" x2="{ml+34}" y2="{ly-4}" stroke="{col}" stroke-width="3"/>'
                 f'<text x="{ml+40}" y="{ly}" font-size="12">{escape(name)}</text>')
    p.append("</svg>")
    return "\n".join(p)


def stacked_bars(a, b):
    ml, mt, mb = 62, 20, 40
    top = max(a["total"], b["total"]) * 1.15
    sy = lambda v: H - mb - v / top * (H - mt - mb)
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Scomposizione dei costi">']
    for k in range(6):
        v = top * k / 5
        p.append(f'<line x1="{ml}" y1="{_fmt(sy(v))}" x2="{W-20}" y2="{_fmt(sy(v))}" stroke="#e3e7e1"/>'
                 f'<text x="{ml-8}" y="{_fmt(sy(v)+4)}" font-size="11" text-anchor="end" fill="#555">{v:.0f}</text>')
    comps = [("rental", "Noleggio", "#8c564b"), ("km_cost", "Chilometri", "#ff7f0e"), ("labour", "Manodopera", "#9467bd")]
    for idx, (res, name) in enumerate([(a, "Scenario A (TSP)"), (b, "Scenario B (VRP)")]):
        x = ml + 70 + idx * 210
        base = 0
        for key, _, col in comps:
            v = res[key]
            p.append(f'<rect x="{x}" y="{_fmt(sy(base+v))}" width="110" height="{_fmt(sy(base)-sy(base+v))}" fill="{col}"/>'
                     f'<text x="{x+55}" y="{_fmt((sy(base)+sy(base+v))/2+4)}" font-size="11" fill="#fff" text-anchor="middle">{v:.0f}</text>')
            base += v
        p.append(f'<text x="{x+55}" y="{_fmt(sy(base)-6)}" font-size="13" font-weight="700" text-anchor="middle">{res["total"]:.2f} €</text>'
                 f'<text x="{x+55}" y="{H-mb+18}" font-size="12" text-anchor="middle">{name}</text>')
    for i, (_, name, col) in enumerate(comps):
        p.append(f'<rect x="{W-150}" y="{mt+i*18}" width="12" height="12" fill="{col}"/>'
                 f'<text x="{W-133}" y="{mt+10+i*18}" font-size="12">{name}</text>')
    p.append("</svg>")
    return "\n".join(p)


# ------------------------------------------------------------------ pagina
def _route_row(res, label):
    rows = []
    for i, r in enumerate(res["routes"]):
        rows.append(
            f"<tr><td class='l'>{label}{'' if len(res['routes'])==1 else ' - veicolo %d' % (i+1)}</td>"
            f"<td class='l'>{escape(solver.names(r))}</td><td>{res['km_per_route'][i]}</td>"
            f"<td>{res['load_per_route'][i]}</td><td>{res['hours_per_route'][i]:.2f}</td></tr>")
    return "\n".join(rows)


# Figure PNG prodotte da dashboard_generator.py, mostrate nella pagina
PNG_FIGURES = [
    ("fig1_scenario_A.png", "Scenario A: percorso ottimo con un veicolo"),
    ("fig2_scenario_B.png", "Scenario B: percorsi ottimi con due veicoli"),
    ("fig3_sensibilita.png", "Costo totale al variare del costo orario dell'autista"),
    ("fig4_dashboard.png", "Dashboard di riepilogo: scomposizione dei costi e tabella di sensibilità"),
]


def copy_png_figures():
    """Copia le figure da assets/img/ a docs/img/ (GitHub Pages pubblica solo docs/).
    Ritorna l'elenco delle figure effettivamente disponibili."""
    dest = os.path.join(config.OUTPUT_DIR, "img")
    os.makedirs(dest, exist_ok=True)
    found = []
    for name, caption in PNG_FIGURES:
        src = os.path.join(config.IMG_DIR, name)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(dest, name))
            found.append((name, caption))
    return found


def figures_section(figs):
    if not figs:
        return ""
    items = "".join(
        f'<figure><a href="img/{n}" target="_blank" rel="noopener">'
        f'<img src="img/{n}" alt="{escape(c)}" loading="lazy"></a>'
        f'<figcaption>{escape(c)} (clic per ingrandire)</figcaption></figure>'
        for n, c in figs)
    return f"""
<section id="figure">
  <h2>6. Grafici di riepilogo</h2>
  <p>Figure generate da <code>dashboard_generator.py</code> con matplotlib, salvate anche in
  <code>assets/img/</code> e usate nella relazione.</p>
  <div class="grid">{items}</div>
</section>
"""


def build_html(sol_a, sol_b, wage=None, figs=()):
    wage = config.WAGE_BASE if wage is None else wage
    ra, rb = sol_a["routes"], sol_b["routes"]
    a = solver.compute_cost("A", ra, wage)
    b = solver.compute_cost("B", rb, wage)
    sA, sB = config.SCENARIOS["A"], config.SCENARIOS["B"]

    # --- sensibilita' 1: costo orario autista
    wx = list(range(config.WAGE_MIN, config.WAGE_MAX + 1))
    ca_w = [solver.compute_cost("A", ra, w)["total"] for w in wx]
    cb_w = [solver.compute_cost("B", rb, w)["total"] for w in wx]
    rows_w = solver.sensitivity(ra, rb)
    w_star = solver.break_even_wage(ra, rb)

    # --- sensibilita' 2: noleggio giornaliero totale di B
    r_lo, r_hi = config.RENTAL_B_RANGE
    rx = list(range(r_lo, r_hi + 1, 5))
    cb_r = [solver.compute_cost("B", rb, wage, rental=r)["total"] for r in rx]
    ca_r = [a["total"]] * len(rx)
    r_star = solver.linear_root(
        lambda r: solver.compute_cost("B", rb, wage, rental=r)["total"] - a["total"], r_lo, r_hi)

    # --- sensibilita' 3: costo chilometrico di A
    k_lo, k_hi = config.KM_RATE_A_RANGE
    kx = [round(k_lo + i * 0.02, 2) for i in range(int(round((k_hi - k_lo) / 0.02)) + 1)]
    ca_k = [solver.compute_cost("A", ra, wage, km_rate=k)["total"] for k in kx]
    cb_k = [b["total"]] * len(kx)
    k_star = solver.linear_root(
        lambda k: b["total"] - solver.compute_cost("A", ra, wage, km_rate=k)["total"], k_lo, k_hi)

    winner = "A" if a["total"] <= b["total"] else "B"
    diff = abs(b["total"] - a["total"])

    # testi interpretativi
    if w_star is None:
        t_w = (f"Nell'intervallo {config.WAGE_MIN}-{config.WAGE_MAX} €/h non esiste un punto di pareggio: "
               f"lo scenario <b>{winner}</b> costa meno per ogni valore. Anche a costo orario nullo la "
               f"differenza di costi non legati alla manodopera resta di "
               f"{abs(b['fixed_plus_km']-a['fixed_plus_km']):.2f} € al giorno.")
    else:
        t_w = f"Il pareggio si ha a circa <b>{w_star:.2f} €/h</b>."
    t_r = (f"Con costo orario di {wage} €/h, lo scenario B diventerebbe conveniente solo se il noleggio giornaliero "
           f"totale dei due mezzi scendesse sotto circa <b>{r_star:.0f} €</b> (contro i {sB['rental_per_day']:.0f} € attuali)."
           if r_star is not None else "")
    t_k = (f"Lo scenario A resta più economico finché il suo costo chilometrico è inferiore a circa "
           f"<b>{k_star:.2f} €/km</b> (attuale: {sA['cost_per_km']:.2f} €/km)." if k_star is not None else "")

    C = config.COMPANY
    generated = datetime.now().strftime('%d/%m/%Y alle %H:%M')
    sources_html = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(t)}</a></li>'
                           for t, u in C["sources"])
    nodes_rows = "".join(
        f"<tr><td class='l'>{escape(n)}{' (hub)' if i==0 else ''}"
        + (f"<span class='client'>{escape(config.CLIENTS[i][0])}*<br>{escape(config.CLIENTS[i][1])}</span>"
           if i in config.CLIENTS else "<span class='client'>deposito</span>")
        + f"</td><td class='l'>{escape(config.NODE_POINTS[i])}</td>"
        f"<td>{'-' if i==0 else config.DEMANDS[i]}</td></tr>" for i, n in enumerate(config.NODES))
    head = "".join(f"<th>{escape(n)}</th>" for n in config.NODES)
    time_rows = "".join(
        f"<tr><th class='l'>{escape(config.NODES[i])}</th>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
        for i, row in enumerate(config.TIME_MIN))
    mat_rows = "".join(
        f"<tr><th class='l'>{escape(config.NODES[i])}</th>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
        for i, row in enumerate(config.DIST))
    sens_rows = "".join(
        f"<tr><td>{r['wage']}</td><td>{r['cost_a']:.2f}</td>"
        f"<td>{r['cost_b']:.2f}</td><td>{r['diff']:+.2f}</td><td><b>{r['best']}</b></td></tr>" for r in rows_w)

    checks = solver.verify_constraints(ra, rb)
    maps_links = [("Scenario A - giro unico", ra[0], "a")] + [
        (f"Scenario B - veicolo {i + 1}", r, "b") for i, r in enumerate(rb)]
    maps_html = ("<h3>Navigazione in tempo reale</h3><div class='maps'>"
                 + "".join(
                     f"<a class='maps-btn {k}' href='{escape(solver.google_maps_url(r))}' "
                     f"target='_blank' rel='noopener'>&#x2197; {escape(t)}<span>"
                     f"{escape(' → '.join(config.NODES[c] for c in r))}</span></a>"
                     for t, r, k in maps_links)
                 + "</div><p class='note'>Ogni pulsante apre il giro in Google Maps con le tappe "
                   "nell'ordine ottimo: strade da percorrere, traffico attuale e navigazione "
                   "passo-passo (anche da smartphone). Google sceglie il percorso più veloce del "
                   "momento, quindi chilometri e minuti possono differire leggermente da quelli "
                   "della matrice, che usa la distanza minima misurata il 30/11/2026.</p>")
    stats = solver.enumeration_stats()
    checks_html = ("<h3>Verifica dei vincoli</h3><table><tr><th class='l'>Vincolo</th><th>Esito</th></tr>"
                   + "".join(f"<tr><td class='l'>{escape(t)}</td><td>{'OK' if ok else 'VIOLATO'}</td></tr>"
                             for t, ok in checks) + "</table>"
                   + f"<p>Soluzioni generate per enumerazione completa: <b>{stats['perm_a']}</b> giri per lo scenario A; "
                     f"<b>{stats['partitions_total']}</b> bipartizioni per lo scenario B, di cui "
                     f"<b>{stats['partitions_feasible']}</b> ammissibili per capacità, valutate con "
                     f"<b>{stats['perm_b']}</b> giri complessivi.</p>")
    svg_inst = graph_instance_svg()
    svg_a = graph_routes_svg(ra, [COL_A], [0], [f"Veicolo unico: {a['km']} km"])
    svg_b = graph_routes_svg(rb, [COL_B1, COL_B2], [1, 2],
                             [f"Veicolo 1: {b['km_per_route'][0]} km", f"Veicolo 2: {b['km_per_route'][1]} km"])
    svg_bars = stacked_bars(a, b)
    svg_w = line_chart(wx, [("Scenario A (TSP)", ca_w, COL_A), ("Scenario B (VRP)", cb_w, COL_B1)],
                       "Costo orario autista (€/h)", "Costo giornaliero (€)", vline=w_star, vlabel="pareggio")
    svg_r = line_chart(rx, [("Scenario A (TSP)", ca_r, COL_A), ("Scenario B (VRP)", cb_r, COL_B1)],
                       "Noleggio giornaliero totale di B (€)", "Costo giornaliero (€)", vline=r_star, vlabel="pareggio")
    svg_k = line_chart(kx, [("Scenario A (TSP)", ca_k, COL_A), ("Scenario B (VRP)", cb_k, COL_B1)],
                       "Costo chilometrico di A (€/km)", "Costo giornaliero (€)", vline=k_star, vlabel="pareggio",
                       fmt_x=lambda v: f"{v:.2f}")

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PW 23 - Confronto TSP vs VRP</title>
<link rel="stylesheet" href="style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 rx=%276%27 fill=%27%232f6f4f%27/%3E%3Cpath d=%27M6 22h14v-8h4l3 4v4h-2%27 fill=%27none%27 stroke=%27white%27 stroke-width=%272.2%27/%3E%3Ccircle cx=%2710%27 cy=%2723%27 r=%272.2%27 fill=%27white%27/%3E%3Ccircle cx=%2722%27 cy=%2723%27 r=%272.2%27 fill=%27white%27/%3E%3C/svg%3E">
</head>
<body>
<header>
  <h1>Pianificazione e confronto economico dei percorsi di consegna</h1>
  <p>Project Work PW 23 &middot; CdS Informatica per le Aziende Digitali (L-31) &middot; Deposito: {escape(config.NODES[0])}</p>
</header>
<nav><ul>
  <li><a href="#contesto">Contesto</a></li><li><a href="#dati">Dati dell'istanza</a></li>
  <li><a href="#percorsi">Percorsi ottimi</a></li><li><a href="#costi">Confronto costi</a></li>
  <li><a href="#sensibilita">Sensibilità</a></li>{'<li><a href="#figure">Grafici</a></li>' if figs else ''}<li><a href="#conclusioni">Conclusioni</a></li>
</ul></nav>
<main>

<section id="contesto">
  <h2>1. Contesto</h2>
  <p><b>Impresa:</b> {escape(C['name'])}</p>
  <p>{escape(C['description'])}</p>
  <p><b>Prodotti:</b> {escape(C['products'])}</p>
  <p><b>Clientela:</b> {escape(C['clients'])}</p>
  <p><b>Contesto logistico:</b> {escape(C['logistics'])}</p>
  <p><b>Fonti:</b></p><ul>{sources_html}</ul>
  <p class="note">L'impresa è reale e descritta da fonti pubbliche. L'istanza logistica (deposito a Cosenza,
  cinque clienti, quantità) è invece <b>ipotetica</b>, definita secondo la traccia del project work.</p>
  <p class="note">Il problema: consegnare {sum(config.DEMANDS.values())} kg a {len(config.DEMANDS)} clienti con un unico
  veicolo capiente (Scenario A, TSP) oppure con due veicoli più piccoli (Scenario B, VRP con vincolo di capacità).
  Entrambe le soluzioni sono ottenute per <b>enumerazione completa</b>, senza euristiche.</p>
</section>

<section id="dati">
  <h2>2. Dati dell'istanza</h2>
  <div class="grid">
    <div><h3>Nodi e quantità</h3>
      <table><tr><th class="l">Comune e cliente</th><th class="l">Punto di riferimento</th><th>Domanda (kg)</th></tr>{nodes_rows}
      <tr><th class="l" colspan="2">Totale</th><th>{sum(config.DEMANDS.values())}</th></tr></table>
      <p class="note">* Nomi di fantasia, usati per rendere concreto l'esempio. Le attività non esistono e
      non hanno alcun rapporto con Amarelli; i punti di riferimento e le distanze sono invece reali.</p>
      <h3>Parametri economici</h3>
      <table><tr><th class="l">Voce</th><th>Scenario A</th><th>Scenario B</th></tr>
      <tr><td class="l">Veicoli</td><td>1 &times; {sA['capacity_kg']} kg</td><td>2 &times; {sB['capacity_kg']} kg</td></tr>
      <tr><td class="l">Noleggio (€/giorno)</td><td>{sA['rental_per_day']:.0f}</td><td>{sB['rental_per_day']:.0f}</td></tr>
      <tr><td class="l">Costo chilometrico (€/km)</td><td>{sA['cost_per_km']:.2f}</td><td>{sB['cost_per_km']:.2f}</td></tr>
      <tr><td class="l">Autisti</td><td>{sA['n_drivers']}</td><td>{sB['n_drivers']}</td></tr></table>
      <p class="note">Tempi di guida da Google Maps; {config.SERVICE_MIN_PER_STOP} min di scarico per cliente;
      costo autista di riferimento {wage} €/h.</p>
    </div>
    <figure>{svg_inst}<figcaption>Grafo completo dell'istanza: archi pesati con i km (posizioni dei punti da Google Maps).</figcaption></figure>
  </div>
  <h3>Matrice delle distanze (km, Google Maps)</h3>
  <div style="overflow-x:auto"><table><tr><th></th>{head}</tr>{mat_rows}</table></div>
  <h3>Matrice dei tempi di percorrenza (minuti, Google Maps)</h3>
  <div style="overflow-x:auto"><table><tr><th></th>{head}</tr>{time_rows}</table></div>
  <p class="note">Misurazioni del 30/11/2026, in auto. Per ogni coppia ho considerato tutti i percorsi
  proposti da Google Maps e scelto quello di distanza minima, perché il percorso "consigliato" varia con il
  traffico del momento. Ottimizzazione eseguita sui <b>{'km' if config.OBJECTIVE=='km' else 'minuti'}</b>.</p>
</section>

<section id="percorsi">
  <h2>3. Percorsi ottimi</h2>
  <div class="grid">
    <figure>{svg_a}<figcaption>Scenario A: giro unico ottimo.</figcaption></figure>
    <figure>{svg_b}<figcaption>Scenario B: due giri ottimi con capacità 600 kg.</figcaption></figure>
  </div>
  <table><tr><th class="l">Scenario</th><th class="l">Percorso</th><th>Km</th><th>Carico (kg)</th><th>Ore</th></tr>
  {_route_row(a, 'A')}
  {_route_row(b, 'B')}</table>
  {maps_html}
  {checks_html}
  <p>Nello scenario B ho verificato <b>tutte le bipartizioni</b> dei clienti: sono ammissibili solo quelle in cui
  nessun veicolo supera {sB['capacity_kg']} kg. Un solo mezzo da {sB['capacity_kg']} kg non basterebbe ({sum(config.DEMANDS.values())} kg totali).</p>
</section>

<section id="costi">
  <h2>4. Confronto economico (autista a {wage} €/h)</h2>
  <div class="kpi">
    <div>Scenario A<b>{a['total']:.2f} €</b>{a['km']} km &middot; {a['hours_total']:.2f} h</div>
    <div>Scenario B<b>{b['total']:.2f} €</b>{b['km']} km &middot; {b['hours_total']:.2f} h</div>
    <div>Più conveniente<b>Scenario {winner}</b>risparmio di {diff:.2f} € al giorno</div>
  </div>
  <figure>{svg_bars}<figcaption>Scomposizione dei costi giornalieri.</figcaption></figure>
  <p>Voci considerate: <b>noleggio</b> (costo fisso giornaliero), <b>costo chilometrico</b> (carburante, usura,
  proporzionale ai km) e <b>manodopera</b> (ore di guida più scarico, moltiplicate per il numero di autisti).</p>
</section>

<section id="sensibilita">
  <h2>5. Analisi di sensibilità sui prezzi unitari</h2>
  <h3>5.1 Costo orario dell'autista ({config.WAGE_MIN}-{config.WAGE_MAX} €/h)</h3>
  <figure>{svg_w}</figure>
  <table><tr><th>€/h</th><th>Costo A (€)</th><th>Costo B (€)</th><th>B - A (€)</th><th>Migliore</th></tr>{sens_rows}</table>
  <p>{t_w}</p>
  <h3>5.2 Noleggio giornaliero totale dello scenario B</h3>
  <figure>{svg_r}</figure><p>{t_r}</p>
  <h3>5.3 Costo chilometrico dello scenario A</h3>
  <figure>{svg_k}</figure><p>{t_k}</p>
</section>

{figures_section(figs)}
<section id="conclusioni">
  <h2>{'7' if figs else '6'}. Conclusioni</h2>
  <p>Con i parametri considerati lo scenario <b>{winner}</b> è il più economico, con un vantaggio di circa
  <b>{diff:.0f} €</b> al giorno a {wage} €/h. I tempi e i vincoli operativi (deperibilità, finestre orarie, affidabilità
  del mezzo) non sono inclusi nel costo e possono giustificare lo scenario B.</p>
</section>
</main>
<footer>Project Work {escape(config.TRACK)} &middot; {escape(config.AUTHOR)} &middot; {escape(config.COURSE)} &middot; {escape(config.UNIVERSITY)}<br>Pagina generata il {generated}</footer>
</body>
</html>
"""


def generate_html(sol_a, sol_b):
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    figs = copy_png_figures()
    html = build_html(sol_a, sol_b, figs=figs)
    path = os.path.join(config.OUTPUT_DIR, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    # GitHub Pages pubblica solo la cartella docs/: il foglio di stile va copiato li'
    shutil.copy(config.CSS_FILE, os.path.join(config.OUTPUT_DIR, "style.css"))
    return path
