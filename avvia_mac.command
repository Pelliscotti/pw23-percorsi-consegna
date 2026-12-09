#!/bin/bash
# ====================================================================
#  PW 23 - Avvio del progetto su macOS (doppio clic su questo file)
#  1. al primo avvio crea l'ambiente virtuale .venv e installa matplotlib
#  2. risolve i due scenari e mostra i risultati in questa finestra
#  3. genera la pagina docs/index.html con grafi, grafici e figure PNG
#  4. apre la pagina nel browser
#  Se macOS blocca il file: clic destro -> Apri -> Apri,
#  oppure dal Terminale:  bash avvia_mac.command
# ====================================================================
cd "$(dirname "$0")" || exit 1

pausa() { echo; read -r -p "$1 Premi Invio per chiudere..."; }

if [ ! -x ".venv/bin/python" ]; then
    if ! command -v python3 >/dev/null 2>&1; then
        echo "Python 3 non trovato."
        echo "Installalo da https://www.python.org/downloads/ e riavvia questo file."
        echo "In alternativa apri direttamente docs/index.html: la pagina e' gia' generata."
        pausa ""; exit 1
    fi
    echo "Primo avvio: preparo l'ambiente del progetto, circa un minuto..."
    if ! python3 -m venv .venv; then
        echo "Impossibile creare l'ambiente virtuale: uso il Python di sistema."
        python3 src/main.py
        pausa "Esecuzione terminata."; exit 0
    fi
fi

PY=".venv/bin/python"
if ! "$PY" -c "import matplotlib" >/dev/null 2>&1; then
    echo "Installo le dipendenze da requirements.txt..."
    "$PY" -m pip install --disable-pip-version-check -q -r requirements.txt \
        || echo "Installazione non riuscita: uso le figure PNG gia' presenti."
fi

echo
"$PY" src/main.py
pausa "Esecuzione terminata. La pagina dei risultati e' stata aperta nel browser."
