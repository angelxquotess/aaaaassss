@echo off
echo ========================================
echo JARVIS DESKTOP OFFLINE - Installazione
echo ========================================
echo.

echo [1/4] Creazione ambiente virtuale Python...
python -m venv venv
if errorlevel 1 (
    echo [ERRORE] Impossibile creare ambiente virtuale.
    echo Assicurati di avere Python 3.8+ installato.
    pause
    exit /b 1
)

echo [2/4] Attivazione ambiente virtuale...
call venv\Scripts\activate.bat

echo [3/4] Installazione dipendenze Python...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRORE] Installazione dipendenze fallita.
    pause
    exit /b 1
)

echo [4/4] Download modello Vosk italiano...
python download_vosk.py
if errorlevel 1 (
    echo [AVVISO] Download modello fallito. Scarica manualmente.
)

echo.
echo ========================================
echo Installazione completata!
echo.
echo Per avviare Jarvis: run.bat
echo ========================================
pause
