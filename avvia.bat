@echo off
rem ====================================================================
rem  PW 23 - Avvio del progetto (doppio clic su questo file)
rem  1. al primo avvio crea l'ambiente virtuale .venv e installa matplotlib
rem  2. risolve i due scenari e mostra i risultati in questa finestra
rem  3. genera la pagina docs\index.html con grafi, grafici e figure PNG
rem  4. apre la pagina nel browser
rem ====================================================================
chcp 65001 >nul
title PW 23 - Pianificazione dei percorsi di consegna
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto check_deps

rem --- Ricerca di Python installato nel sistema ---
set "SYS_PY="
where py >nul 2>nul && set "SYS_PY=py -3"
if not defined SYS_PY where python >nul 2>nul && set "SYS_PY=python"
if not defined SYS_PY (
    echo Python non trovato.
    echo Installalo da https://www.python.org/downloads/
    echo spuntando "Add Python to PATH", poi riavvia questo file.
    echo.
    echo In alternativa apri direttamente docs\index.html: la pagina e' gia' generata.
    pause
    exit /b 1
)

echo Primo avvio: preparo l'ambiente del progetto, circa un minuto...
%SYS_PY% -m venv .venv
if not exist ".venv\Scripts\python.exe" (
    echo Impossibile creare l'ambiente virtuale: uso il Python di sistema.
    %SYS_PY% src\main.py
    goto end
)

:check_deps
".venv\Scripts\python.exe" -c "import matplotlib" >nul 2>nul
if errorlevel 1 (
    echo Installo le dipendenze da requirements.txt...
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
    if errorlevel 1 echo Installazione non riuscita: uso le figure PNG gia' presenti.
)

echo.
".venv\Scripts\python.exe" src\main.py

:end
echo.
echo Esecuzione terminata. La pagina dei risultati e' stata aperta nel browser.
pause
