"""Azioni di sistema POTENZIATE + nuove funzionalità offline + CONTROLLO SPOTIFY DESKTOP."""
import os
import re
import platform
import subprocess
import datetime
import json
import time
import threading
from pathlib import Path
from typing import Optional, Tuple
import config

def execute(action: str) -> str:
    """Esegue azioni di sistema."""
    a = (action or "").strip().lower()
    win = platform.system() == "Windows"
    
    try:
        if a in ("volume_up", "alza_volume", "volumeup", "vol_up"):
            if win:
                _send_key("VK_VOLUME_UP", times=5)
            return "Volume su."
        
        if a in ("volume_down", "abbassa_volume", "volumedown", "vol_down"):
            if win:
                _send_key("VK_VOLUME_DOWN", times=5)
            return "Volume giù."
        
        if a in ("mute", "muto", "silenzia"):
            if win:
                _send_key("VK_VOLUME_MUTE")
            return "Muto."
        
        if a in ("shutdown", "spegni", "power_off", "poweroff"):
            if win:
                subprocess.Popen("shutdown /s /t 30", shell=True)
            return "Spegnimento tra 30 secondi. Annulla con 'shutdown /a' se hai cambiato idea."
        
        if a in ("restart", "riavvia", "reboot"):
            if win:
                subprocess.Popen("shutdown /r /t 30", shell=True)
            return "Riavvio tra 30 secondi."
        
        if a in ("lock", "blocca", "lock_screen", "lockscreen", "blocca_schermo"):
            if win:
                subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=True)
            return "PC bloccato."
        
        if a in ("close_window", "chiudi_finestra", "closewindow", "chiudi"):
            if win:
                _send_key("ALT_F4")
            return "Finestra chiusa."
    
    except Exception as e:
        return f"Azione di sistema fallita: {e}"
    
    return f"Azione non riconosciuta: {action}"

def _send_key(key: str, times: int = 1):
    """Invia tasti via ctypes su Windows."""
    if platform.system() != "Windows":
        return
    
    import ctypes
    
    VK = {
        "VK_VOLUME_UP": 0xAF,
        "VK_VOLUME_DOWN": 0xAE,
        "VK_VOLUME_MUTE": 0xAD,
    }
    
    if key == "ALT_F4":
        ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
        ctypes.windll.user32.keybd_event(0x73, 0, 0, 0)
        ctypes.windll.user32.keybd_event(0x73, 0, 2, 0)
        ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
        return
    
    code = VK.get(key)
    if code is None:
        return
    
    for _ in range(times):
        ctypes.windll.user32.keybd_event(code, 0, 0, 0)
        ctypes.windll.user32.keybd_event(code, 0, 2, 0)

# ========== CONTROLLO SPOTIFY DESKTOP (NUOVO MIGLIORATO) ==========

def spotify_control(action: str, song: str = "") -> str:
    """Controlla l'app desktop Spotify usando tasti multimediali.
    
    Actions: play, pause, resume, next, previous, play_pause
    """
    if platform.system() != "Windows":
        return "Controllo Spotify disponibile solo su Windows."
    
    import ctypes
    
    # Codici tasti multimediali Windows
    VK_MEDIA_PLAY_PAUSE = 0xB3
    VK_MEDIA_NEXT_TRACK = 0xB0
    VK_MEDIA_PREV_TRACK = 0xB1
    
    action = action.lower().strip()
    
    try:
        # Se c'è una canzone da cercare, apri Spotify con la ricerca
        if song and action in ["play", "riproduci", "metti", "suona"]:
            # Apri Spotify desktop
            try:
                subprocess.Popen(["spotify.exe"])
                time.sleep(2)  # Attendi che Spotify si apra
            except:
                pass
            
            # Usa la URI di Spotify per cercare
            import urllib.parse
            search_query = urllib.parse.quote(song)
            spotify_uri = f"spotify:search:{search_query}"
            
            try:
                os.startfile(spotify_uri)
                return f"Cerco '{song}' su Spotify desktop."
            except:
                # Fallback: premi play
                ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 0, 0)
                ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 2, 0)
                return f"Ho avviato Spotify. Cerca manualmente '{song}'."
        
        # Comandi di controllo
        if action in ["pause", "pausa", "metti in pausa", "ferma"]:
            ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 2, 0)
            return "Musica in pausa."
        
        if action in ["resume", "riprendi", "continua", "play", "riproduci"]:
            ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 2, 0)
            return "Riprendo la musica."
        
        if action in ["next", "prossima", "avanti", "successiva", "skip"]:
            ctypes.windll.user32.keybd_event(VK_MEDIA_NEXT_TRACK, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_MEDIA_NEXT_TRACK, 0, 2, 0)
            return "Prossima canzone."
        
        if action in ["previous", "precedente", "indietro", "prima"]:
            ctypes.windll.user32.keybd_event(VK_MEDIA_PREV_TRACK, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_MEDIA_PREV_TRACK, 0, 2, 0)
            return "Canzone precedente."
        
        return f"Azione Spotify non riconosciuta: {action}"
    
    except Exception as e:
        return f"Errore controllo Spotify: {e}"

# ========== INFORMAZIONI SISTEMA ==========

def get_system_info(info_type: str = "all") -> str:
    """Restituisce informazioni sul sistema."""
    try:
        import psutil
        
        if info_type == "ram" or info_type == "all":
            mem = psutil.virtual_memory()
            ram_used = mem.used / (1024**3)
            ram_total = mem.total / (1024**3)
            ram_percent = mem.percent
            ram_info = f"RAM: {ram_used:.1f} GB usati di {ram_total:.1f} GB ({ram_percent}%)"
            if info_type == "ram":
                return ram_info
        
        if info_type == "cpu" or info_type == "all":
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            cpu_info = f"CPU: {cpu_percent}% (su {cpu_count} core)"
            if info_type == "cpu":
                return cpu_info
        
        if info_type == "disk" or info_type == "all":
            disk = psutil.disk_usage('/')
            disk_used = disk.used / (1024**3)
            disk_total = disk.total / (1024**3)
            disk_percent = disk.percent
            disk_info = f"Disco: {disk_used:.1f} GB usati di {disk_total:.1f} GB ({disk_percent}%)"
            if info_type == "disk":
                return disk_info
        
        if info_type == "battery":
            battery = psutil.sensors_battery()
            if battery:
                plugged = "in carica" if battery.power_plugged else "a batteria"
                return f"Batteria: {battery.percent}% ({plugged})"
            else:
                return "Nessuna batteria rilevata (PC desktop)."
        
        if info_type == "all":
            parts = [ram_info, cpu_info, disk_info]
            battery = psutil.sensors_battery()
            if battery:
                plugged = "in carica" if battery.power_plugged else "a batteria"
                parts.append(f"Batteria: {battery.percent}% ({plugged})")
            return ". ".join(parts) + "."
    
    except Exception as e:
        return f"Impossibile ottenere info di sistema: {e}"
    
    return "Tipo di informazione non riconosciuto."

# ========== DATA E ORA ==========

def get_datetime() -> str:
    """Restituisce data e ora correnti."""
    now = datetime.datetime.now()
    giorni = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
    mesi = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
            "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
    
    giorno_settimana = giorni[now.weekday()]
    mese = mesi[now.month - 1]
    ora = now.strftime("%H:%M")
    data = f"{giorno_settimana} {now.day} {mese} {now.year}"
    
    return f"Sono le {ora}. Oggi è {data}."

# ========== CALCOLATRICE ==========

def calculate(expression: str) -> str:
    """Calcola un'espressione matematica."""
    # Sostituzioni per linguaggio naturale italiano
    expr = expression.lower()
    expr = re.sub(r"\bper\b", "*", expr)
    expr = re.sub(r"\bpiu\b|\bpiù\b", "+", expr)
    expr = re.sub(r"\bmeno\b", "-", expr)
    expr = re.sub(r"\bdiviso\b|\bfratto\b", "/", expr)
    expr = re.sub(r"\belevato\b.*?\b(\d+)\b", r"**\1", expr)
    expr = re.sub(r"\balla\b.*?\b(\d+)\b", r"**\1", expr)
    
    # Rimuovi parole non matematiche
    expr = re.sub(r"\b(calcola|quanto|fa|uguale|risultato)\b", "", expr)
    expr = expr.strip()
    
    try:
        # Valuta in modo sicuro
        result = eval(expr, {"__builtins__": {}}, {})
        return f"Il risultato è {result}."
    except Exception as e:
        return f"Non riesco a calcolare '{expression}'. Riprova con un'espressione più chiara."

# ========== TIMER ==========

_timers = {}

def set_timer(seconds: int, text: str = "") -> str:
    """Imposta un timer."""
    if seconds <= 0:
        return "Durata del timer non valida."
    
    import uuid
    timer_id = str(uuid.uuid4())[:8]
    
    def timer_callback():
        time.sleep(seconds)
        # Importa qui per evitare circular import
        from voice_offline import speak
        speak(f"Timer scaduto! {text}", force=True)  # Force per parlare anche in modalità silenziosa
        if timer_id in _timers:
            del _timers[timer_id]
    
    thread = threading.Thread(target=timer_callback, daemon=True)
    thread.start()
    
    _timers[timer_id] = {"seconds": seconds, "text": text, "thread": thread}
    
    if seconds < 60:
        return f"Timer di {seconds} secondi impostato."
    elif seconds < 3600:
        mins = seconds // 60
        return f"Timer di {mins} minuti impostato."
    else:
        hours = seconds // 3600
        return f"Timer di {hours} ore impostato."

# ========== NOTE VOCALI ==========

def save_note(note: str) -> str:
    """Salva una nota vocale."""
    notes_file = config.NOTES_DIR / "notes.json"
    
    try:
        if notes_file.exists():
            with open(notes_file, 'r', encoding='utf-8') as f:
                notes = json.load(f)
        else:
            notes = []
        
        timestamp = datetime.datetime.now().isoformat()
        notes.append({"text": note, "timestamp": timestamp})
        
        with open(notes_file, 'w', encoding='utf-8') as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
        
        return f"Nota salvata: {note}"
    except Exception as e:
        return f"Impossibile salvare la nota: {e}"

def read_notes() -> str:
    """Legge tutte le note salvate."""
    notes_file = config.NOTES_DIR / "notes.json"
    
    try:
        if not notes_file.exists():
            return "Non hai note salvate."
        
        with open(notes_file, 'r', encoding='utf-8') as f:
            notes = json.load(f)
        
        if not notes:
            return "Non hai note salvate."
        
        if len(notes) == 1:
            return f"Hai 1 nota: {notes[0]['text']}"
        
        # Leggi ultime 5 note
        recent = notes[-5:]
        text = f"Hai {len(notes)} note. Ultime {len(recent)}: "
        text += ". ".join([n['text'] for n in recent])
        return text
    
    except Exception as e:
        return f"Impossibile leggere le note: {e}"
