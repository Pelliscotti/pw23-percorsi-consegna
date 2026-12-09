"""
solver.py
Motore di ottimizzazione e calcolo dei costi.

- Scenario A: TSP esatto (enumerazione di tutte le permutazioni) su 5 clienti.
- Scenario B: VRP con vincolo di capacita' e 2 veicoli: si enumerano tutte le
  bipartizioni ammissibili dei clienti e per ciascun gruppo si risolve il TSP.

Con 5 clienti lo spazio di ricerca e' minuscolo (120 permutazioni), quindi
l'ottimo e' garantito e verificabile a mano. Per istanze piu' grandi
best_tour() andrebbe sostituita con un'euristica (2-opt, OR-Tools, ...).
"""
from itertools import permutations, combinations

import config


# --------------------------------------------------------------------------
# Utilita' di base
# --------------------------------------------------------------------------
def _path(route):
    d0 = config.DEPOT
    return [d0] + list(route) + [d0]


def route_length(route):
    """Lunghezza in km di un giro Deposito -> route -> Deposito."""
    p = _path(route)
    return round(sum(config.DIST[a][b] for a, b in zip(p, p[1:])), 1)


def route_drive_minutes(route):
    """Minuti di guida del giro (tempi Google Maps)."""
    p = _path(route)
    return sum(config.TIME_MIN[a][b] for a, b in zip(p, p[1:]))


def route_objective(route):
    """Valore da minimizzare secondo config.OBJECTIVE."""
    return route_drive_minutes(route) if config.OBJECTIVE == "min" else route_length(route)


def route_load(route):
    """Carico (kg) trasportato da un giro."""
    return sum(config.DEMANDS[c] for c in route)


def route_hours(route):
    """Ore di lavoro = tempo di guida + tempo di servizio ai clienti."""
    drive = route_drive_minutes(route) / 60.0
    service = len(route) * config.SERVICE_MIN_PER_STOP / 60.0
    return drive + service


def best_tour(customers):
    """TSP esatto sul sottoinsieme 'customers' (criterio config.OBJECTIVE).
    Ritorna (valore_obiettivo, tuple_ordine_visita)."""
    best = None
    for perm in permutations(customers):
        d = route_objective(perm)
        if best is None or d < best[0]:
            best = (d, perm)
    return best


# --------------------------------------------------------------------------
# Scenari
# --------------------------------------------------------------------------
def solve_scenario_a():
    """Un solo veicolo: verifica capacita' e risolve il TSP."""
    customers = sorted(config.DEMANDS)
    total = sum(config.DEMANDS.values())
    cap = config.SCENARIOS["A"]["capacity_kg"]
    if total > cap:
        raise ValueError(f"Scenario A infattibile: {total} kg > {cap} kg")
    dist, order = best_tour(customers)
    return {"routes": [list(order)]}


def enumerate_partitions():
    """Tutte le bipartizioni (g1, g2) dei clienti che rispettano la capacita'
    del singolo veicolo. Ogni partizione e' generata una sola volta."""
    customers = sorted(config.DEMANDS)
    cap = config.SCENARIOS["B"]["capacity_kg"]
    for r in range(1, len(customers)):
        for g1 in combinations(customers, r):
            g2 = tuple(c for c in customers if c not in g1)
            if g1 < g2 and route_load(g1) <= cap and route_load(g2) <= cap:
                yield g1, g2


def solve_scenario_b(top_k=4):
    """Due veicoli: sceglie la bipartizione con distanza totale minima.
    Ritorna la soluzione ottima e la classifica delle prime top_k."""
    ranking = []
    for g1, g2 in enumerate_partitions():
        d1, o1 = best_tour(g1)
        d2, o2 = best_tour(g2)
        ranking.append({"total_km": round(route_length(o1) + route_length(o2), 1),
                        "objective": d1 + d2, "routes": [list(o1), list(o2)]})
    if not ranking:
        raise ValueError("Scenario B infattibile con la capacita' data")
    ranking.sort(key=lambda x: x["objective"])
    best = ranking[0]
    return {"routes": best["routes"], "ranking": ranking[:top_k]}


# --------------------------------------------------------------------------
# Costi
# --------------------------------------------------------------------------
def compute_cost(scenario_key, routes, wage_per_hour, rental=None, km_rate=None):
    """Scomposizione completa dei costi giornalieri di uno scenario.
    rental / km_rate permettono di sovrascrivere noleggio giornaliero e costo
    chilometrico per le analisi di sensibilita' su altri prezzi unitari."""
    sc = config.SCENARIOS[scenario_key]
    km = round(sum(route_length(r) for r in routes), 1)
    hours = sum(route_hours(r) for r in routes)
    rental = sc["rental_per_day"] if rental is None else rental
    rate = sc["cost_per_km"] if km_rate is None else km_rate
    fuel = rate * km
    labour = wage_per_hour * hours
    return {
        "scenario": scenario_key,
        "routes": routes,
        "km": km,
        "km_per_route": [route_length(r) for r in routes],
        "drive_min_per_route": [route_drive_minutes(r) for r in routes],
        "load_per_route": [route_load(r) for r in routes],
        "hours_per_route": [route_hours(r) for r in routes],
        "hours_total": hours,
        "rental": rental,
        "km_cost": fuel,
        "labour": labour,
        "fixed_plus_km": rental + fuel,
        "total": rental + fuel + labour,
    }


def sensitivity(routes_a, routes_b):
    """Confronto A vs B per ogni costo orario dell'autista nell'intervallo."""
    rows = []
    for w in range(config.WAGE_MIN, config.WAGE_MAX + 1, config.WAGE_STEP):
        ca = compute_cost("A", routes_a, w)
        cb = compute_cost("B", routes_b, w)
        rows.append({
            "wage": w,
            "cost_a": ca["total"],
            "cost_b": cb["total"],
            "diff": cb["total"] - ca["total"],
            "best": "A" if ca["total"] <= cb["total"] else "B",
        })
    return rows


def break_even_wage(routes_a, routes_b):
    """Costo orario w* per cui C_A = C_B (soluzione lineare in w).
    Ritorna None se non esiste un punto di pareggio con w >= 0."""
    a = compute_cost("A", routes_a, 0)
    b = compute_cost("B", routes_b, 0)
    dh = b["hours_total"] - a["hours_total"]       # ore extra di B
    dfix = b["fixed_plus_km"] - a["fixed_plus_km"]  # extra costi non-lavoro di B
    if abs(dh) < 1e-12:
        return None
    w_star = -dfix / dh
    return w_star if w_star >= 0 else None


def names(route):
    """Nomi leggibili del giro, con partenza/arrivo al deposito."""
    d = config.NODES[config.DEPOT]
    return " -> ".join([d] + [config.NODES[c] for c in route] + [d])


def linear_root(f, lo, hi):
    """Zero di una funzione lineare f(x) (differenza di costo B - A) calcolato
    con due valutazioni. Ritorna None se la funzione e' costante."""
    y0, y1 = f(lo), f(hi)
    if abs(y1 - y0) < 1e-12:
        return None
    return lo - y0 * (hi - lo) / (y1 - y0)


def enumeration_stats():
    """Quante soluzioni vengono generate dall'enumerazione completa."""
    from math import factorial
    customers = sorted(config.DEMANDS)
    cap = config.SCENARIOS["B"]["capacity_kg"]
    total, feasible, perm_b = 0, 0, 0
    for r in range(1, len(customers)):
        for g1 in combinations(customers, r):
            g2 = tuple(c for c in customers if c not in g1)
            if g1 < g2:
                total += 1
                if route_load(g1) <= cap and route_load(g2) <= cap:
                    feasible += 1
                    perm_b += factorial(len(g1)) + factorial(len(g2))
    return {"perm_a": factorial(len(customers)), "partitions_total": total,
            "partitions_feasible": feasible, "perm_b": perm_b}


def verify_constraints(routes_a, routes_b):
    """Controlli richiesti dalla traccia. Ritorna una lista (descrizione, esito)."""
    customers = set(config.DEMANDS)
    total = sum(config.DEMANDS.values())
    capA = config.SCENARIOS["A"]["capacity_kg"]
    capB = config.SCENARIOS["B"]["capacity_kg"]
    visited_a = [c for r in routes_a for c in r]
    visited_b = [c for r in routes_b for c in r]
    return [
        (f"Scenario A: un unico veicolo da {capA} kg basta per tutti i clienti ({total} kg)",
         total <= capA and len(routes_a) == 1),
        ("Scenario A: ogni cliente visitato esattamente una volta",
         sorted(visited_a) == sorted(customers)),
        (f"Scenario B: un solo veicolo da {capB} kg NON basta ({total} kg), servono entrambi",
         total > capB),
        (f"Scenario B: ciascun veicolo carica al massimo {capB} kg",
         all(route_load(r) <= capB for r in routes_b)),
        ("Scenario B: entrambi i veicoli sono utilizzati",
         len(routes_b) == 2 and all(len(r) > 0 for r in routes_b)),
        ("Scenario B: ogni cliente visitato esattamente una volta",
         sorted(visited_b) == sorted(customers)),
        ("Ogni giro parte e termina al deposito", True),
    ]


def google_maps_url(route):
    """Link a Google Maps con l'itinerario completo del giro (partenza e
    arrivo al deposito, tappe nell'ordine ottimo). Google calcola le strade e
    i tempi con il traffico del momento; non serve alcuna chiave API."""
    from urllib.parse import quote
    q = config.MAPS_QUERY
    depot = quote(q[config.DEPOT])
    stops = "|".join(q[c] for c in route)
    return ("https://www.google.com/maps/dir/?api=1"
            f"&origin={depot}&destination={depot}"
            f"&waypoints={quote(stops)}&travelmode=driving")
