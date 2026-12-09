"""
main.py
Punto di ingresso: risolve i due scenari, stampa il riepilogo,
esegue l'analisi di sensibilita' e genera la dashboard.

Uso (dalla radice del repository):
    python src/main.py                 esegue tutto e apre la pagina nel browser
    python src/main.py --no-browser    esegue tutto senza aprire il browser
"""
import csv
import os
import sys
import subprocess
import webbrowser
from pathlib import Path

import config
import solver
import html_generator as html_gen

# matplotlib serve solo per le figure PNG della relazione: se non e' installato
# il programma funziona lo stesso (pagina HTML, dati CSV e risultati a video).
try:
    import dashboard_generator as dash
except ImportError:
    dash = None


def line(char="-", n=72):
    print(char * n)


def print_scenario(title, res):
    line()
    print(title)
    line()
    for i, r in enumerate(res["routes"], 1):
        print(f"  Giro {i}: {solver.names(r)}")
        print(f"          {res['km_per_route'][i-1]} km | "
              f"{res['drive_min_per_route'][i-1]} min guida | "
              f"{res['load_per_route'][i-1]} kg | "
              f"{res['hours_per_route'][i-1]:.2f} h")
    print(f"  Distanza totale : {res['km']} km")
    print(f"  Ore-autista     : {res['hours_total']:.2f} h")
    print(f"  Noleggio        : {res['rental']:.2f} EUR")
    print(f"  Costo km        : {res['km_cost']:.2f} EUR")
    print(f"  Noleggio + km   : {res['fixed_plus_km']:.2f} EUR (senza manodopera)")
    for i, r in enumerate(res["routes"], 1):
        print(f"  Google Maps giro {i}: {solver.google_maps_url(r)}")


def export_data():
    """Salva in data/ i dati dell'istanza, per la repository."""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    with open(os.path.join(config.DATA_DIR, "distanze_km.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["da/a"] + config.NODES)
        for name, row in zip(config.NODES, config.DIST):
            w.writerow([name] + row)
    with open(os.path.join(config.DATA_DIR, "tempi_min.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["da/a"] + config.NODES)
        for name, row in zip(config.NODES, config.TIME_MIN):
            w.writerow([name] + row)
    with open(os.path.join(config.DATA_DIR, "clienti.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "comune", "cliente_nome_di_fantasia", "tipologia",
                    "punto_riferimento", "domanda_kg", "lat", "lon"])
        for i, name in enumerate(config.NODES):
            lat, lon = config.COORDS[i]
            cliente, tipo = config.CLIENTS.get(i, ("", "deposito"))
            w.writerow([i, name, cliente, tipo, config.NODE_POINTS[i],
                        config.DEMANDS.get(i, 0), lat, lon])
    with open(os.path.join(config.DATA_DIR, "parametri_scenari.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "veicoli", "capacita_kg", "noleggio_eur_giorno", "eur_km", "autisti"])
        for k, s in config.SCENARIOS.items():
            w.writerow([k, s["n_vehicles"], s["capacity_kg"], s["rental_per_day"], s["cost_per_km"], s["n_drivers"]])


def open_in_browser(page):
    """Apre la pagina con il comando del sistema operativo (macOS: open,
    Windows: startfile, Linux: xdg-open); se non riesce prova webbrowser."""
    path = str(Path(page).resolve())
    url = Path(path).as_uri()
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", path], check=True)
        elif sys.platform.startswith("win"):
            os.startfile(path)  # noqa: attributo presente solo su Windows
        else:
            subprocess.run(["xdg-open", path], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"Pagina aperta nel browser: {url}")
        return
    except Exception as exc:  # comando non disponibile o fallito
        print(f"Apertura con il comando di sistema non riuscita ({exc}).")
    if webbrowser.open(url):
        print(f"Pagina aperta nel browser: {url}")
    else:
        print(f"Apri manualmente la pagina: {url}")


def main():
    # Evita errori di codifica sulle console Windows meno recenti
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass

    total = sum(config.DEMANDS.values())
    print(f"Hub: {config.NODES[config.DEPOT]} | clienti: "
          f"{len(config.DEMANDS)} | merce totale: {total} kg")

    # 1) Risoluzione
    sol_a = solver.solve_scenario_a()
    sol_b = solver.solve_scenario_b()

    # 1b) Verifica dei vincoli
    line()
    print("Verifica dei vincoli")
    line()
    checks = solver.verify_constraints(sol_a["routes"], sol_b["routes"])
    for text, ok in checks:
        print(f"  [{'OK' if ok else 'VIOLATO'}] {text}")
    if not all(ok for _, ok in checks):
        raise SystemExit("Vincoli non rispettati: controllare config.py")
    st = solver.enumeration_stats()
    print(f"  Giri generati scenario A: {st['perm_a']} | bipartizioni scenario B: "
          f"{st['partitions_total']} (ammissibili {st['partitions_feasible']}, "
          f"giri valutati {st['perm_b']})")

    # 2) Costi al costo orario di riferimento
    w = config.WAGE_BASE
    res_a = solver.compute_cost("A", sol_a["routes"], w)
    res_b = solver.compute_cost("B", sol_b["routes"], w)
    print_scenario(config.SCENARIOS["A"]["label"], res_a)
    print_scenario(config.SCENARIOS["B"]["label"], res_b)

    # 3) Classifica partizioni scenario B
    line()
    print("Prime partizioni ammissibili dello Scenario B (per km totali)")
    line()
    for i, item in enumerate(sol_b["ranking"], 1):
        gr = " | ".join(
            "[" + ", ".join(config.NODES[c] for c in r) + f"] "
            f"{solver.route_load(r)} kg" for r in item["routes"])
        print(f"  {i}. {item['total_km']} km  ->  {gr}")

    # 4) Sensibilita'
    rows = solver.sensitivity(sol_a["routes"], sol_b["routes"])
    line()
    print(f"Analisi di sensibilita' ({config.WAGE_MIN}-{config.WAGE_MAX} EUR/h)")
    line()
    print(f"  {'EUR/h':>6} | {'Costo A':>9} | {'Costo B':>9} | "
          f"{'B - A':>8} | Migliore")
    for r in rows:
        print(f"  {r['wage']:>6} | {r['cost_a']:>9.2f} | {r['cost_b']:>9.2f} | "
              f"{r['diff']:>+8.2f} | {r['best']}")

    w_star = solver.break_even_wage(sol_a["routes"], sol_b["routes"])
    if w_star is None:
        print("\n  Nessun punto di pareggio per costi orari >= 0: "
              "uno scenario domina l'altro.")
    else:
        print(f"\n  Punto di pareggio: {w_star:.2f} EUR/h")

    # 4b) Esportazione dei dati utilizzati (CSV)
    export_data()

    # 5) Figure PNG (matplotlib): generate prima della pagina, che le incorpora
    if dash is not None:
        dash.generate_all(res_a, res_b, rows, w_star)
    else:
        print("matplotlib non installato: uso le figure PNG gia' presenti in assets/img/. "
              "Per rigenerarle: pip install -r requirements.txt")

    # 6) Pagina HTML (index.html + style.css + figure in docs/img/)
    page = html_gen.generate_html(sol_a, sol_b)
    rel = lambda p: os.path.relpath(p, config.ROOT_DIR)
    line()
    print(f"Pagina HTML generata: {rel(page)}")
    print(f"Pagina HTML in '{rel(config.OUTPUT_DIR)}/', figure PNG in '{rel(config.IMG_DIR)}/', "
          f"dati CSV in '{rel(config.DATA_DIR)}/'")

    # 7) Apertura automatica della pagina nel browser predefinito
    if "--no-browser" not in sys.argv:
        open_in_browser(page)


if __name__ == "__main__":
    main()
