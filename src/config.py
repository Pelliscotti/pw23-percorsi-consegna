"""
config.py
Dati e parametri dell'istanza (PW 23 - Informatica per le Aziende Digitali, L-31).

Questo modulo contiene SOLO dati: nessuna logica di ottimizzazione.
Per cambiare istanza (distanze, domande, costi) si modifica solo questo file.
"""

# --------------------------------------------------------------------------
# Nodi: l'indice 0 e' sempre il deposito (hub logistico)
# --------------------------------------------------------------------------
NODES = [
    "Cosenza",           # 0 - Hub
    "Rende",             # 1
    "Montalto Uffugo",   # 2
    "Rogliano",          # 3
    "Luzzi",             # 4
    "Casali del Manco",  # 5
]
DEPOT = 0

# Punto di riferimento usato su Google Maps per ciascun comune
NODE_POINTS = [
    "Piazza dei Bruzi",
    "Universita' della Calabria (UNICAL)",
    "Frazione Taverna",
    "Centro (87054)",
    "Centro (87040)",
    "Pedace, Piazza Municipio",
]

# Clienti ipotetici: NOMI DI FANTASIA collocati sui punti reali di misura.
# Non corrispondono ad attivita' esistenti e non hanno rapporti con Amarelli.
CLIENTS = {
    1: ("Caffè del Ponte Bucci", "bar e caffetteria dell'area universitaria"),
    2: ("Market Sapori del Crati", "supermercato di quartiere"),
    3: ("Erboristeria Verde Savuto", "erboristeria"),
    4: ("Bottega della Sambucina", "negozio di prodotti tipici"),
    5: ("Pasticceria Dolce Presila", "pasticceria"),
}

# Indirizzi usati su Google Maps per misurare le distanze: servono anche per
# i pulsanti "Apri in Google Maps" della pagina HTML (navigazione in tempo reale).
MAPS_QUERY = [
    "Piazza dei Bruzi, 87100 Cosenza CS",
    "Università della Calabria, Rende CS",
    "Taverna, 87036 Montalto Uffugo CS",
    "Rogliano, 87054 CS",
    "Luzzi, 87040 CS",
    "Piazza Municipio, 87059 Pedace CS",
]

# Domanda dei clienti in kg (indice nodo -> kg). Totale = 900 kg.
DEMANDS = {
    1: 250,
    2: 200,
    3: 150,
    4: 180,
    5: 120,
}

# --------------------------------------------------------------------------
# Matrice delle distanze stradali in km (simmetrica).
# Matrici misurate su Google Maps il 30/11/2026, in auto, tra i punti di
# NODE_POINTS. Per ogni coppia ho annotato tutti i percorsi proposti da Google
# e ho scelto quello di DISTANZA MINIMA (il percorso "consigliato" cambia con
# il traffico del momento, la distanza minima no). Matrici rese simmetriche
# misurando una sola direzione per coppia.
DIST = [
    #  Cos    Rend   Mont   Rogl   Luzz   Casa
    [0.0,  10.1,  19.0,  18.6,  21.8,  11.0],   # Cosenza (Piazza dei Bruzi)
    [10.1,  0.0,  11.8,  27.0,  15.8,  22.7],   # Rende (UNICAL)
    [19.0, 11.8,   0.0,  34.4,   9.0,  30.6],   # Montalto Uffugo (Taverna)
    [18.6, 27.0,  34.4,   0.0,  41.4,  25.1],   # Rogliano (centro)
    [21.8, 15.8,   9.0,  41.4,   0.0,  33.6],   # Luzzi (centro)
    [11.0, 22.7,  30.6,  25.1,  33.6,   0.0],   # Casali del Manco (Pedace)
]

# Tempi di percorrenza in minuti del percorso di distanza minima (Google Maps)
TIME_MIN = [
    #  Cos  Rend  Mont  Rogl  Luzz  Casa
    [0,   15,   21,   28,   31,   20],
    [15,   0,   12,   26,   24,   34],
    [21,  12,    0,   30,   16,   39],
    [28,  26,   30,    0,   46,   42],
    [31,  24,   16,   46,    0,   49],
    [20,  34,   39,   42,   49,    0],
]

# Criterio di ottimizzazione: "km" (distanza) oppure "min" (tempo)
OBJECTIVE = "km"

# --------------------------------------------------------------------------
# Coordinate (lat, lon) dei punti su Google Maps: usate SOLO per i grafi.
# --------------------------------------------------------------------------
COORDS = {
    0: (39.2935, 16.2564),
    1: (39.3618, 16.2261),
    2: (39.4302, 16.2302),
    3: (39.1788, 16.3233),
    4: (39.4458, 16.2883),
    5: (39.2747, 16.3390),
}

# --------------------------------------------------------------------------
# Scenari a confronto
# --------------------------------------------------------------------------
SCENARIOS = {
    "A": {
        "label": "Scenario A - TSP (1 veicolo da 1.000 kg)",
        "short": "A - TSP",
        "n_vehicles": 1,
        "capacity_kg": 1000,
        "rental_per_day": 80.0,   # EUR/giorno totali
        "cost_per_km": 0.50,      # EUR/km
        "n_drivers": 1,
    },
    "B": {
        "label": "Scenario B - VRP (2 veicoli da 600 kg)",
        "short": "B - VRP",
        "n_vehicles": 2,
        "capacity_kg": 600,
        "rental_per_day": 100.0,  # 50 EUR x 2 veicoli
        "cost_per_km": 0.38,
        "n_drivers": 2,
    },
}

# --------------------------------------------------------------------------
# Ipotesi operative (modificabili)
# --------------------------------------------------------------------------
SERVICE_MIN_PER_STOP = 20   # minuti di scarico per cliente

# Analisi di sensibilita' sul costo orario dell'autista (EUR/h)
WAGE_MIN = 15
WAGE_MAX = 40
WAGE_STEP = 5
WAGE_BASE = 25              # valore "centrale" per il riepilogo

# Intervalli per le analisi di sensibilita' sugli altri prezzi unitari
RENTAL_B_RANGE = (50, 160)      # noleggio giornaliero totale scenario B (EUR)
KM_RATE_A_RANGE = (0.30, 0.80)  # costo chilometrico scenario A (EUR/km)

# Dati del project work (mostrati nel piè di pagina della pagina HTML)
AUTHOR = "Simone Pellicori"
COURSE = "Informatica per le Aziende Digitali (L-31)"
UNIVERSITY = "Università Telematica Pegaso"
TRACK = "PW 23"

# Descrizione dell'impresa (caso di studio reale, fonti pubbliche).
# NB: l'istanza (deposito a Cosenza, 5 clienti, quantita') e' IPOTETICA,
# definita secondo la traccia; non rappresenta la rete commerciale reale.
COMPANY = {
    "name": "Amarelli Fabbrica di Liquirizia S.r.l.",
    "description": (
        "Impresa familiare di Rossano (oggi Corigliano-Rossano, provincia di Cosenza), "
        "attiva nella liquirizia dal 1731 e guidata dalla dodicesima generazione della "
        "famiglia. Lo stabilimento si trova in Contrada Amarelli, lungo la SS106 ionica. "
        "Pur avendo un marchio noto a livello internazionale, è una PMI: secondo "
        "L'Economia del Corriere della Sera (dicembre 2025) ha 40 dipendenti e nel 2024 "
        "ha superato i 5 milioni di euro di fatturato. "
        "Accanto alla fabbrica c'è il Museo della Liquirizia 'Giorgio Amarelli' "
        "(aperto nel 2001, circa 40.000 visitatori l'anno)."
    ),
    "products": (
        "Il prodotto principale è la liquirizia pura (circa il 40% del fatturato secondo "
        "Fortune Italia), venduta anche nelle storiche scatolette metalliche. La gamma "
        "comprende confetti e caramelle, cioccolato, liquori, birra, panettone e altri "
        "prodotti alla liquirizia. La liquirizia pura è poco deperibile; cioccolato, "
        "prodotti da forno e birra sono più sensibili a calore e tempi di giacenza."
    ),
    "clients": (
        "Secondo le fonti l'azienda vende in Italia e all'estero (Europa, Giappone, Sud "
        "America, Australia, Stati Uniti) e attraverso canali come le farmacie online. "
        "Per questo progetto ipotizzo invece la distribuzione locale da un deposito a "
        "Cosenza verso cinque punti vendita dell'area urbana e della Presila, a cui ho dato "
        "nomi di fantasia: un bar dell'area universitaria, un supermercato di quartiere, "
        "un'erboristeria, un negozio di prodotti tipici e una pasticceria."
    ),
    "logistics": (
        "Il deposito ipotetico è a Cosenza, nodo dell'A2 del Mediterraneo. Rende e "
        "Montalto Uffugo si raggiungono verso nord lungo la valle del Crati e la SS107, "
        "Luzzi nella Media Valle del Crati, Casali del Manco salendo verso la Presila e "
        "Rogliano verso sud, in direzione del Savuto, tramite l'A2. I clienti sono quindi "
        "in direzioni diverse rispetto all'hub, e questo influisce direttamente sulla "
        "scelta tra uno o due veicoli."
    ),
    "sources": [
        ("Dissapore - Amarelli, il museo d'impresa più visitato d'Italia dopo Ferrari (2017)",
         "https://www.dissapore.com/notizie/liquirizia-amarelli-museo/"),
        ("Fortune Italia - Amarelli: la liquirizia diventata orgoglio calabrese (2025)",
         "https://www.fortuneita.com/?p=373554"),
        ("L'Economia - Corriere della Sera - Amarelli, maison di lusso per il profumo di liquirizia (15/12/2025)",
         "https://www.store.rubbettinoeditore.it/wp-content/uploads/2026/01/leconomia-del-correire-delle-sera-amarelli-cruciani.pdf"),
        ("We Wealth - Liquirizia Amarelli, le radici di un successo profondo quasi tre secoli (intervista a Pina Amarelli Mengano)",
         "https://www.we-wealth.com/news/intervista-pina-mengano-amarelli-liquirizia-calabria"),
        ("Consiglio d'Europa - European Route of Industrial Heritage, \"Amarelli\" Licorice Factory",
         "https://www.coe.int/en/web/cultural-routes/-/-amarelli-licorice-factory"),
        ("Redcare - Liquirizia Amarelli: la liquirizia italiana dal 1731 (canale farmacia online)",
         "https://www.redcare.it/marchi/amarelli"),
    ],
}

# Cartella di output della dashboard
# Percorsi calcolati dalla radice del repository: il programma funziona
# qualunque sia la cartella da cui viene lanciato.
import os as _os
ROOT_DIR = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
OUTPUT_DIR = _os.path.join(ROOT_DIR, "docs")                  # pagina HTML (GitHub Pages)
DATA_DIR = _os.path.join(ROOT_DIR, "data")                    # dati esportati in CSV
IMG_DIR = _os.path.join(ROOT_DIR, "assets", "img")            # figure PNG
CSS_FILE = _os.path.join(ROOT_DIR, "assets", "css", "style.css")
