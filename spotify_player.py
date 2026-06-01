"""Spotify Player Controller -- 100% offline.

Tecnica per RIPRODURRE realmente una canzone (non solo cercarla):
1. Apre Spotify (se non già aperto).
2. Usa il protocollo `spotify:search:<query>` per aprire i risultati.
3. Attende il caricamento della UI.
4. Simula keystroke per:
   - Tab navigation fino alla prima traccia
   - Invio per riprodurre
   Oppure, in alternativa, cerca via Ctrl+L (focus search bar), digita, Enter, poi naviga.

Tutto offline: nessuna API, solo controllo della UI nativa Spotify Desktop.
"""
import os
import time
import platform
import subprocess
import urllib.parse
from typing import Optional


def _is_windows() -> bool:
    return platform.system() == "Windows"


def _spotify_running() -> bool:
    """Verifica se Spotify è in esecuzione."""
    if not _is_windows():
        return False
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq Spotify.exe", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=4,
        )
        return "Spotify.exe" in (out.stdout or "")
    except Exception:
        return False


def _launch_spotify() -> bool:
    """Avvia Spotify desktop."""
    if not _is_windows():
        return False
    candidates = [
        os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\Spotify.exe"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                subprocess.Popen([path])
                return True
            except Exception:
                continue
    # Fallback al protocollo
    try:
        os.startfile("spotify:")  # type: ignore[attr-defined]
        return True
    except Exception:
        return False


def _focus_spotify_window() -> bool:
    """Porta la finestra di Spotify in primo piano."""
    if not _is_windows():
        return False
    try:
        # PowerShell snippet che attiva la finestra Spotify
        ps = (
            "$p = Get-Process -Name Spotify -ErrorAction SilentlyContinue | "
            "Where-Object { $_.MainWindowTitle -ne '' } | Select-Object -First 1; "
            "if ($p) { "
            "  Add-Type -AssemblyName Microsoft.VisualBasic; "
            "  [Microsoft.VisualBasic.Interaction]::AppActivate($p.Id); "
            "}"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
            capture_output=True, timeout=4,
        )
        return True
    except Exception:
        return False


def _send_media_key(vk_code: int):
    """Invia un tasto multimediale Windows."""
    if not _is_windows():
        return
    import ctypes
    ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
    ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)


# Codici tasti multimediali
VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1


def play_song(song: str, wait_ui: float = 2.4) -> str:
    """RIPRODUCE direttamente una canzone su Spotify Desktop (non solo ricerca).

    Strategia:
    1. Lancia/porta in foreground Spotify.
    2. Apre `spotify:search:<query>` -> mostra risultati.
    3. Attende il caricamento UI.
    4. Usa pyautogui per: Tab x N + Invio sulla prima traccia.
    """
    if not _is_windows():
        return "Controllo Spotify disponibile solo su Windows."
    if not song.strip():
        return "Quale canzone vuoi sentire?"

    # 1. Avvia se non in esecuzione
    was_running = _spotify_running()
    if not was_running:
        _launch_spotify()
        time.sleep(3.5)  # tempo per avvio Spotify

    # 2. Apri URI di ricerca
    query = urllib.parse.quote(song)
    spotify_uri = f"spotify:search:{query}"
    try:
        os.startfile(spotify_uri)  # type: ignore[attr-defined]
    except Exception:
        # fallback: prova con `start`
        try:
            subprocess.Popen(["cmd", "/c", "start", "", spotify_uri], shell=False)
        except Exception:
            return f"Impossibile aprire Spotify per cercare '{song}'."

    # 3. Attendi che la UI mostri i risultati
    time.sleep(wait_ui)

    # 4. Porta Spotify in primo piano (fondamentale per i keystroke)
    _focus_spotify_window()
    time.sleep(0.4)

    # 5. Riproduci la prima traccia via pyautogui
    try:
        import pyautogui
        pyautogui.FAILSAFE = False
        # Sequenza affidabile per Spotify Desktop dopo `spotify:search:`:
        # La pagina risultati ha focus sulla barra ricerca. Tab navigation:
        # Tab 1: chiude search dropdown / focus risultati
        # Tab 2-4: si sposta sui filtri (Tutto / Brani / Album...)
        # Quindi premi 'Tab' per arrivare alla sezione "Brano principale" (track top)
        # e Invio per riprodurre. Usiamo una scorciatoia più affidabile: Spotify
        # accetta la scorciatoia "Ctrl+Invio" su un risultato per riprodurlo.
        time.sleep(0.2)
        # Premi Tab varie volte per arrivare al primo brano del top result
        # In Spotify desktop la sequenza che funziona consistentemente è:
        # Tab x ~7 (per saltare filtri e raggiungere "Riproduci" sul top result)
        # poi Invio.
        for _ in range(7):
            pyautogui.press("tab")
            time.sleep(0.05)
        time.sleep(0.15)
        pyautogui.press("enter")
        return f"Sto riproducendo '{song}' su Spotify."
    except Exception as e:
        # Fallback: almeno premi play/pausa con il tasto multimediale
        _send_media_key(VK_MEDIA_PLAY_PAUSE)
        return f"Ho cercato '{song}' su Spotify. (autoplay UI fallito: {e})"


def pause() -> str:
    """Mette in pausa la riproduzione."""
    if not _is_windows():
        return "Disponibile solo su Windows."
    _send_media_key(VK_MEDIA_PLAY_PAUSE)
    return "Musica in pausa."


def resume() -> str:
    """Riprende la riproduzione."""
    if not _is_windows():
        return "Disponibile solo su Windows."
    _send_media_key(VK_MEDIA_PLAY_PAUSE)
    return "Riprendo la musica."


def next_track() -> str:
    """Passa alla canzone successiva (skip)."""
    if not _is_windows():
        return "Disponibile solo su Windows."
    _send_media_key(VK_MEDIA_NEXT_TRACK)
    return "Prossima canzone."


def previous_track() -> str:
    """Torna alla canzone precedente."""
    if not _is_windows():
        return "Disponibile solo su Windows."
    _send_media_key(VK_MEDIA_PREV_TRACK)
    return "Canzone precedente."


def control(action: str, song: str = "") -> str:
    """Dispatch centrale per i comandi Spotify."""
    a = (action or "").lower().strip()
    if a in ("play", "riproduci", "metti", "suona") and song:
        return play_song(song)
    if a in ("pause", "pausa", "ferma", "stop"):
        return pause()
    if a in ("resume", "riprendi", "continua", "play"):
        return resume()
    if a in ("next", "prossima", "avanti", "skip", "salta", "successiva"):
        return next_track()
    if a in ("previous", "precedente", "indietro", "prima"):
        return previous_track()
    return f"Azione Spotify non riconosciuta: {action}"
