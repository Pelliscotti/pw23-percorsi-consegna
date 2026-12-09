<div align="center">

# Pianificazione e confronto economico dei percorsi di consegna

**Uno o due veicoli? TSP e VRP risolti per enumerazione completa su un'istanza reale dell'area di Cosenza**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![matplotlib](https://img.shields.io/badge/matplotlib-3.7%2B-11557c)](https://matplotlib.org/)
[![HTML5](https://img.shields.io/badge/HTML5%20%2B%20CSS3%20%2B%20SVG-pagina%20statica-e34f26?logo=html5&logoColor=white)](docs/index.html)

Project Work **PW 23** · Corso di Laurea in Informatica per le Aziende Digitali (L-31) · Università Telematica Pegaso

**[Pagina dei risultati](https://pelliscotti.github.io/pw23-percorsi-consegna/)** · **[Relazione PDF](assets/doc/Pellicori_Simone_0312402298.pdf)**

</div>

---

## Panoramica

Il progetto confronta due modi di organizzare le consegne giornaliere di un'impresa
agroalimentare da un deposito a Cosenza verso cinque clienti dell'hinterland:

| | Scenario A (TSP) | Scenario B (VRP) |
|---|---|---|
| Veicoli | 1 da 1.000 kg | 2 da 600 kg |
| Noleggio | 80 €/giorno | 100 €/giorno (50 € x 2) |
| Costo chilometrico | 0,50 €/km | 0,38 €/km |
| Autisti | 1 | 2 |

L'impresa di riferimento è **Amarelli Fabbrica di Liquirizia** (Rossano, dal 1731), descritta
con fonti pubbliche nella pagina dei risultati. Deposito, clienti e quantità sono un'istanza
**ipotetica**, costruita secondo la traccia.

| Nodo | Comune | Cliente ipotetico* | Punto su Google Maps | Domanda |
|---|---|---|---|---|
| 0 | **Cosenza** (deposito) | – | Piazza dei Bruzi | – |
| 1 | Rende | Caffè del Ponte Bucci (bar) | Università della Calabria | 250 kg |
| 2 | Montalto Uffugo | Market Sapori del Crati (supermercato) | Frazione Taverna | 200 kg |
| 3 | Rogliano | Erboristeria Verde Savuto | Centro | 150 kg |
| 4 | Luzzi | Bottega della Sambucina (prodotti tipici) | Centro | 180 kg |
| 5 | Casali del Manco | Pasticceria Dolce Presila | Pedace, Piazza Municipio | 120 kg |

\* Nomi di fantasia: le attività non esistono e non hanno rapporti con Amarelli.
Punti di riferimento e distanze sono reali.

Le distanze e i tempi sono stati misurati su **Google Maps** il 30/11/2026 (in auto, scegliendo
per ogni coppia il percorso di distanza minima tra quelli proposti).

### Caratteristiche principali

* **Enumerazione completa**, senza euristiche: 120 sequenze per lo scenario A, 15 suddivisioni
  dei clienti tra i due veicoli per lo scenario B (9 ammissibili, 72 giri valutati).
* **Verifica esplicita dei vincoli**: capacità, uso di entrambi i veicoli, ogni cliente visitato
  una sola volta. Se un vincolo non è rispettato il programma si ferma.
* **Analisi di sensibilità** su tre prezzi unitari (costo orario dell'autista, noleggio dello
  scenario B, costo chilometrico dello scenario A) con calcolo delle soglie di convenienza.
* **Navigazione in tempo reale**: nella pagina, un pulsante per ogni giro ottimo apre
  l'itinerario in Google Maps con le tappe nell'ordine calcolato (strade, traffico attuale,
  navigazione anche da smartphone), senza chiavi API. Gli stessi link sono stampati a video.
* **Pagina HTML statica** con grafi e grafici in SVG generati da Python e le figure PNG
  di matplotlib: nessuna libreria JavaScript, nessuna risorsa esterna, funziona anche
  senza connessione. Si apre automaticamente alla fine dell'esecuzione.

### Risultati in breve

| | Scenario A | Scenario B |
|---|---|---|
| Percorsi | Cosenza → Rende → Luzzi → Montalto U. → Rogliano → Casali d. M. → Cosenza | V1: Cosenza → Rende → Rogliano → Casali d. M. → Cosenza<br>V2: Cosenza → Montalto U. → Luzzi → Cosenza |
| Distanza | **105,4 km** | **123,0 km** (73,2 + 49,8) |
| Costo con autista a 25 €/h | **235,62 €** | 259,66 € |

Lo scenario A è il più economico per ogni costo orario tra 15 e 40 €/h. Lo scenario B
diventerebbe conveniente solo con un noleggio dei due mezzi sotto circa **76 €/giorno**,
oppure con un costo chilometrico del veicolo grande sopra circa **0,73 €/km**.

---

## Avvio rapido

Serve solo avere **Python 3.8 o superiore** installato.

| Sistema | Come avviare |
|---|---|
| **Windows** | doppio clic su `avvia.bat` |
| **macOS** | doppio clic su `avvia_mac.command` |
| Qualsiasi sistema | `python src/main.py` (vedi sotto) |

I file di avvio:

1. al primo avvio creano l'ambiente virtuale `.venv` e installano le dipendenze (`requirements.txt`);
2. risolvono i due scenari e mostrano nella finestra verifica dei vincoli, percorsi, costi e sensibilità;
3. rigenerano le figure PNG, i dati CSV e la pagina `docs/index.html`;
4. **aprono la pagina nel browser**, completa di grafi, grafici, figure PNG e link a Google Maps.

> **macOS**: al primo avvio il sistema può bloccare il file perché scaricato da Internet:
> clic destro su `avvia_mac.command` → *Apri* → *Apri*. Se compare "permesso negato",
> apri il Terminale nella cartella del progetto e scrivi `bash avvia_mac.command`.

Senza file di avvio, da Terminale o Prompt dei comandi nella cartella del progetto:

```bash
python -m pip install -r requirements.txt   # solo la prima volta
python src/main.py                          # su macOS: python3; su Windows anche: py
```

> **Senza Python**: la pagina è già generata nel repository: basta aprire `docs/index.html`
> oppure il link della [pagina dei risultati](https://pelliscotti.github.io/pw23-percorsi-consegna/).
> Se l'installazione di matplotlib non riesce (per esempio senza connessione), il programma
> funziona comunque e la pagina mostra le figure PNG già presenti in `assets/img/`.

---

## Architettura del repository

```plaintext
/
├── assets/
│   ├── css/style.css              # Foglio di stile della pagina dei risultati
│   ├── doc/                       # Relazione finale in PDF
│   └── img/                       # Figure PNG generate da dashboard_generator.py
├── data/                          # Dati dell'istanza in CSV (generati da main.py)
│   ├── distanze_km.csv
│   ├── tempi_min.csv
│   ├── clienti.csv
│   └── parametri_scenari.csv
├── docs/                          # Pagina pubblicata con GitHub Pages
│   ├── index.html
│   ├── style.css
│   └── img/                       # Copia delle figure PNG mostrate nella pagina
├── src/                           # Codice sorgente Python
│   ├── config.py                  # Solo dati: nodi, distanze, tempi, costi, ipotesi
│   ├── solver.py                  # Enumerazione TSP/VRP, costi, vincoli, sensibilità
│   ├── html_generator.py          # Generazione di docs/index.html (SVG, senza librerie)
│   ├── dashboard_generator.py     # Figure PNG con matplotlib
│   └── main.py                    # Punto di ingresso
├── avvia.bat                      # Avvio con doppio clic (Windows)
├── avvia_mac.command              # Avvio con doppio clic (macOS)
├── requirements.txt
├── environment.yml
└── LICENSE
```

---

## Installazione completa (facoltativa)

Serve solo per rigenerare anche le figure PNG o per lavorare sul codice.

### Prerequisiti
- **Python 3.8 o superiore**
- `pip` (oppure Conda)

### Con pip

```bash
git clone https://github.com/Pelliscotti/pw23-percorsi-consegna.git
cd pw23-percorsi-consegna

python -m venv venv
# Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
```

### Con Conda

```bash
conda env create -f environment.yml
conda activate pw23
```

---

## Riproduzione dei risultati

Dalla cartella principale del repository:

```bash
python src/main.py
```

Su Windows, se `python` non è riconosciuto, usa `py src\main.py`.

Il programma:

1. risolve i due scenari per enumerazione completa;
2. stampa la **verifica dei vincoli** e il numero di soluzioni generate;
3. stampa percorsi, distanze, ore di lavoro e costi;
4. stampa la classifica delle suddivisioni dello scenario B e l'**analisi di sensibilità**;
5. rigenera i dati in `data/`, le figure in `assets/img/` e la pagina `docs/index.html`
   (le figure vengono copiate in `docs/img/` e mostrate nella sezione "Grafici di riepilogo");
6. apre la pagina dei risultati nel browser predefinito.

Per eseguire senza aprire il browser: `python src/main.py --no-browser`.

Il programma è deterministico: con gli stessi dati produce sempre gli stessi risultati.

---

## Visualizzare la pagina dei risultati

- **Online**: [https://pelliscotti.github.io/pw23-percorsi-consegna/](https://pelliscotti.github.io/pw23-percorsi-consegna/)
- **In locale**: aprire `docs/index.html` con un browser.

Per pubblicarla: *Settings → Pages → Build and deployment → Source: Deploy from a branch →
Branch: `main`, cartella `/docs` → Save*. Dopo uno o due minuti la pagina è online.

---

## Modificare l'istanza

Tutti i dati sono in `src/config.py`; non serve modificare gli altri file.

| Variabile | Contenuto |
|---|---|
| `NODES`, `NODE_POINTS`, `COORDS`, `MAPS_QUERY` | Comuni, punti di riferimento, coordinate (per i grafi) e indirizzi per i link a Google Maps |
| `DEMANDS`, `CLIENTS` | Quantità da consegnare (kg) e clienti ipotetici (nomi di fantasia) |
| `DIST`, `TIME_MIN` | Matrici di distanze (km) e tempi (minuti) |
| `OBJECTIVE` | Criterio di ottimizzazione: `"km"` oppure `"min"` |
| `SCENARIOS` | Veicoli, capacità, noleggio, costo chilometrico, autisti |
| `SERVICE_MIN_PER_STOP` | Minuti di scarico per cliente |
| `WAGE_MIN`, `WAGE_MAX`, `WAGE_STEP`, `WAGE_BASE` | Analisi sul costo orario dell'autista |
| `RENTAL_B_RANGE`, `KM_RATE_A_RANGE` | Analisi su noleggio di B e costo chilometrico di A |
| `COMPANY` | Testi e fonti sull'impresa |

Dopo una modifica basta rilanciare `python src/main.py`.

---

## Metodo e limiti

**Costo giornaliero** = noleggio + costo chilometrico x km + costo orario x ore di lavoro,
con ore = tempo di guida (Google Maps) + 20 minuti per ogni cliente servito.

**Limiti**: l'enumerazione cresce come n! e va bene solo per poche consegne; distanze statiche
e simmetriche; costo chilometrico costante; nessuna finestra oraria né pedaggio; domanda
deterministica. Le coordinate servono solo a disegnare i grafi: i calcoli usano esclusivamente
le matrici di distanze e tempi.

---

## Licenza

Vedi [LICENSE](LICENSE).

<div align="center">

**[Relazione PDF](assets/doc/Pellicori_Simone_0312402298.pdf)** · **[Pagina dei risultati](https://pelliscotti.github.io/pw23-percorsi-consegna/)**

</div>
