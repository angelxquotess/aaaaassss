"""Voce OFFLINE: STT con Vosk + TTS con pyttsx3 (nessuna connessione internet richiesta)

MIGLIORAMENTI:
- Jarvis parla SEMPRE ad ogni risposta
- Modalità silenziosa attivabile/disattivabile
- Gestione robusta degli errori TTS
"""
import os
import re
import json
import queue
import threading
import sounddevice as sd
import numpy as np
from typing import Optional
import config

# --- STATO VOCALE GLOBALE (NUOVO) ---
_voice_enabled = True  # True = parla sempre, False = modalità silenziosa
_voice_lock = threading.Lock()

def set_voice_mode(enabled: bool):
    """Attiva/disattiva la voce di Jarvis."""
    global _voice_enabled
    with _voice_lock:
        _voice_enabled = enabled

def is_voice_enabled() -> bool:
    """Controlla se la voce è attiva."""
    with _voice_lock:
        return _voice_enabled

# --- TTS Offline con pyttsx3 ---
_pyttsx_engine = None
_tts_lock = threading.Lock()

def _init_tts_engine():
    """Inizializza il motore TTS."""
    try:
        import pyttsx3
        engine = pyttsx3.init()
        # Cerca voce italiana
        voices = engine.getProperty("voices")
        for v in voices:
            voice_str = (v.name or "").lower() + (v.id or "").lower()
            if any(t in voice_str for t in ["italian", "italia", "it_", "it-"]):
                engine.setProperty("voice", v.id)
                break
        engine.setProperty("rate", config.TTS_RATE)
        engine.setProperty("volume", config.TTS_VOLUME)
        return engine
    except Exception as e:
        print(f"[tts] errore inizializzazione: {e}")
        return None

def _reinit_tts():
    """Reinizializza il motore TTS in caso di blocco."""
    global _pyttsx_engine
    try:
        if _pyttsx_engine:
            try:
                _pyttsx_engine.stop()
            except:
                pass
        _pyttsx_engine = _init_tts_engine()
        print("[tts] motore reinizializzato")
    except Exception as e:
        print(f"[tts] errore reinit: {e}")
        try:
            import pyttsx3
            _pyttsx_engine = _init_tts_engine()
        except:
            pass

try:
    import pyttsx3
    _pyttsx_engine = _init_tts_engine()
    if _pyttsx_engine:
        print("[tts] pyttsx3 OFFLINE attivo")
    else:
        print("[tts] pyttsx3 non disponibile")
except Exception as e:
    print(f"[tts] pyttsx3 non disponibile: {e}")
    _pyttsx_engine = None

def speak(text: str, force: bool = False):
    """Sintetizza e riproduce OFFLINE con pyttsx3.
    
    Args:
        text: Testo da pronunciare
        force: Se True, parla anche se in modalità silenziosa (per conferme comandi vocali)
    """
    text = (text or "").strip()
    if not text:
        return
    
    # Stampa SEMPRE la risposta così l'utente la legge anche se la TTS è disabilitata
    print(f"< Jarvis: {text}")
    
    # Controlla se la voce è abilitata (a meno che non sia forzato)
    if not force and not is_voice_enabled():
        return
    
    if _pyttsx_engine is not None:
        try:
            with _tts_lock:
                # Reset dello stato prima di parlare per evitare blocchi
                _pyttsx_engine.stop()
                _pyttsx_engine.say(text)
                _pyttsx_engine.runAndWait()
        except RuntimeError as e:
            # RuntimeError può verificarsi se il motore è in stato inconsistente
            print(f"[tts] errore runtime, reinizializzo: {e}")
            try:
                _reinit_tts()
                if _pyttsx_engine:
                    _pyttsx_engine.say(text)
                    _pyttsx_engine.runAndWait()
            except Exception as e2:
                print(f"[tts] errore dopo reinit: {e2}")
        except Exception as e:
            print(f"[tts] errore: {e}")

# --- STT Offline con Vosk ---
_vosk_model = None
_vosk_recognizer = None

try:
    from vosk import Model, KaldiRecognizer
    # Cerca modello Vosk
    model_path = config.VOSK_MODEL_PATH
    if not model_path or not os.path.isdir(model_path):
        # Cerca nella cartella models/
        possible_paths = [
            config.ROOT / "models" / "vosk-model-small-it-0.22",
            config.ROOT / "models" / "vosk-model-it-0.22",
            config.ROOT / "models" / "vosk-model-small-en-us-0.15",
        ]
        for p in possible_paths:
            if p.exists():
                model_path = str(p)
                break
    
    if model_path and os.path.isdir(model_path):
        _vosk_model = Model(model_path)
        _vosk_recognizer = KaldiRecognizer(_vosk_model, 16000)
        _vosk_recognizer.SetWords(True)
        print(f"[stt] Vosk OFFLINE attivo ({model_path})")
    else:
        print("[stt] Modello Vosk non trovato. Usa: python download_vosk.py")
except Exception as e:
    print(f"[stt] Vosk non disponibile: {e}")

def listen_once(timeout: Optional[float] = None, phrase_time_limit: Optional[float] = 8.0) -> str:
    """Ascolta una frase OFFLINE con Vosk e restituisce testo.
    
    Args:
        timeout: tempo massimo TOTALE di ascolto (None = nessun limite).
        phrase_time_limit: tempo massimo della singola frase (None = nessun limite).
    """
    if _vosk_recognizer is None:
        print("[stt] Vosk non configurato")
        return ""
    
    import time
    
    # Normalizza i parametri: None significa "nessun limite"
    timeout_val = float(timeout) if timeout is not None else float("inf")
    phrase_limit_val = float(phrase_time_limit) if phrase_time_limit is not None else float("inf")
    
    try:
        q = queue.Queue()
        
        def callback(indata, frames, time_info, status):
            if status:
                pass
            q.put(bytes(indata))
        
        # Registra audio
        with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                             channels=1, callback=callback):
            print("[stt] in ascolto...")
            _vosk_recognizer.Reset()
            
            # Soglia di silenzio aumentata per frasi più lunghe
            silence_threshold = 1.2  # secondi di silenzio
            silence_time = 0.0
            recording_started = False
            start_time = time.time()
            phrase_start = None
            
            while True:
                now = time.time()
                
                # Timeout TOTALE
                if (now - start_time) > timeout_val:
                    break
                
                # Limite durata frase
                if phrase_start is not None and (now - phrase_start) > phrase_limit_val:
                    break
                
                try:
                    data = q.get(timeout=0.1)
                except queue.Empty:
                    continue
                
                if _vosk_recognizer.AcceptWaveform(data):
                    result = json.loads(_vosk_recognizer.Result())
                    text = result.get("text", "").strip()
                    if text:
                        return text
                else:
                    partial = json.loads(_vosk_recognizer.PartialResult())
                    partial_text = partial.get("partial", "")
                    if partial_text:
                        if not recording_started:
                            recording_started = True
                            phrase_start = time.time()
                        silence_time = 0.0
                    elif recording_started:
                        silence_time += 0.1
                        if silence_time > silence_threshold:
                            break
            
            # Risultato finale
            result = json.loads(_vosk_recognizer.FinalResult())
            text = result.get("text", "").strip()
            return text
    
    except Exception as e:
        print(f"[stt] errore: {e}")
        return ""

def calibrate():
    """Calibrazione (non necessaria per Vosk, ma manteniamo per compatibilità)."""
    print("[stt] Vosk pronto (nessuna calibrazione necessaria)")
