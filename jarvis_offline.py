"""JARVIS DESKTOP OFFLINE - Assistente vocale italiano POTENZIATO.

NUOVE FUNZIONALITÀ:
- STT 100% offline con Vosk
- Jarvis PARLA SEMPRE ad ogni risposta
- Modalità silenziosa attivabile con comando vocale
- Controllo Spotify DESKTOP (play, pause, resume, next, previous)
- Chiusura app
- Timer e allarmi
- Calcolatrice vocale
- Info sistema (RAM, CPU, disco, batteria)
- Data e ora
- Appunti vocali
- Risposte istantanee (nessun blocco)
"""
import re
import sys
import time
import webbrowser
import urllib.parse
import config
from ai_brain_enhanced import JarvisBrainEnhanced
from voice_offline import speak, listen_once, calibrate, set_voice_mode, is_voice_enabled
import app_finder_enhanced as app_finder
import system_actions_enhanced as system_actions

WAKE_REGEX = re.compile(rf"\b{re.escape(config.WAKE_WORD)}\b", re.IGNORECASE)

def strip_wake_word(text: str) -> str:
    """Rimuovi wake word e punteggiatura adiacente."""
    new = WAKE_REGEX.sub("", text, count=1).strip()
    new = re.sub(r"^[,\s.;:!?]+", "", new)
    return new

def handle_intent(brain: JarvisBrainEnhanced, user_text: str):
    """Gestisce tutti gli intent (inclusi i nuovi)."""
    cls = brain.classify(user_text)
    intent = (cls.get("intent") or "chat").lower()
    
    # ========== MODALITÀ VOCALE (NUOVO) ==========
    if intent == "voice_mode":
        mode = cls.get("mode", "speak")
        if mode == "silent":
            set_voice_mode(False)
            speak("Modalità silenziosa attivata. Non parlerò più fino a nuovo ordine.", force=True)
        else:
            set_voice_mode(True)
            speak("Modalità vocale riattivata. Torno a parlare normalmente.", force=True)
        return
    
    # ========== APRI APP ==========
    if intent == "open_app":
        target = (cls.get("target") or "").strip()
        if not target:
            speak("Quale app vuoi aprire, capo?")
            return
        
        name, cmd = app_finder.find_app(target, brain=brain)
        if not cmd:
            speak(f"Non sono riuscito a trovare {target} sul sistema.")
            return
        
        ok = app_finder.launch(cmd)
        if ok:
            speak(f"Apro {name}.")
        else:
            speak(f"Ho trovato {name} ma non riesco a lanciarlo.")
        return
    
    # ========== CHIUDI APP ==========
    if intent == "close_app":
        target = (cls.get("target") or "").strip()
        if not target:
            speak("Quale app vuoi chiudere?")
            return
        
        success, msg = app_finder.close_app(target)
        speak(msg)
        return
    
    # ========== SPOTIFY DESKTOP POTENZIATO (NUOVO) ==========
    if intent == "spotify_play":
        song = (cls.get("song") or "").strip()
        if not song:
            speak("Quale canzone vuoi ascoltare?")
            return
        
        msg = system_actions.spotify_control("play", song)
        speak(msg)
        return
    
    if intent == "spotify_control":
        action = cls.get("action", "").strip()
        msg = system_actions.spotify_control(action)
        speak(msg)
        return
    
    # ========== RICERCA WEB ==========
    if intent == "web_search":
        q = (cls.get("query") or user_text).strip()
        url = "https://www.google.com/search?q=" + urllib.parse.quote(q)
        webbrowser.open(url)
        speak(f"Cerco '{q}' su Google.")
        return
    
    # ========== AZIONI DI SISTEMA ==========
    if intent == "system":
        action = (cls.get("action") or "").strip()
        msg = system_actions.execute(action)
        speak(msg)
        return
    
    # ========== TIMER ==========
    if intent == "timer":
        seconds = cls.get("seconds", 0)
        text = cls.get("text", "")
        if seconds > 0:
            msg = system_actions.set_timer(seconds, text)
            speak(msg)
        else:
            speak("Non ho capito la durata del timer.")
        return
    
    # ========== CALCOLATRICE ==========
    if intent == "calculate":
        expression = cls.get("expression", "")
        result = system_actions.calculate(expression)
        speak(result)
        return
    
    # ========== INFO SISTEMA ==========
    if intent == "system_info":
        info_type = cls.get("type", "all")
        info = system_actions.get_system_info(info_type)
        speak(info)
        return
    
    # ========== DATA E ORA ==========
    if intent == "datetime":
        dt = system_actions.get_datetime()
        speak(dt)
        return
    
    # ========== NOTE VOCALI ==========
    if intent == "save_note":
        note = cls.get("note", "").strip()
        if note:
            msg = system_actions.save_note(note)
            speak(msg)
        else:
            speak("Cosa vuoi annotare?")
        return
    
    if intent == "read_notes":
        notes = system_actions.read_notes()
        speak(notes)
        return
    
    # ========== CHAT LIBERA ==========
    reply = brain.chat(user_text)
    speak(reply)

def main():
    print("=" * 60)
    print("  JARVIS DESKTOP OFFLINE - Assistente Vocale Italiano")
    print("  Versione Potenziata con Vosk STT e nuove funzionalità")
    print("=" * 60)
    print()
    print("FUNZIONALITÀ PRINCIPALI:")
    print("  - Jarvis PARLA SEMPRE ad ogni risposta")
    print("  - Modalità silenziosa: 'Jarvis modalità silenziosa'")
    print("  - Riattiva voce: 'Jarvis modalità vocale'")
    print("  - Spotify desktop: 'Jarvis riproduci [canzone]'")
    print("  - Controlli: 'Jarvis pausa', 'Jarvis riprendi', 'Jarvis prossima'")
    print("  - Chiudi app: 'Jarvis chiudi Chrome'")
    print("  - Timer: 'Jarvis timer 5 minuti'")
    print("  - Calcoli: 'Jarvis calcola 25 per 4'")
    print("  - Info sistema: 'Jarvis quanta RAM ho?'")
    print("  - Data/ora: 'Jarvis che ore sono?'")
    print("  - Note: 'Jarvis annota comprare il latte'")
    print("=" * 60)
    print()
    
    calibrate()
    brain = JarvisBrainEnhanced()
    
    speak("Sistemi online. Jarvis a rapporto, signore. Cosa combiniamo oggi?")
    
    wake_required = config.WAKE_WORD_ENABLED
    print(f"[wake] modalità wake word: {'ON (' + config.WAKE_WORD + ')' if wake_required else 'OFF (ascolto continuo)'}")
    print(f"[voice] modalità vocale: {'ATTIVA (parla sempre)' if is_voice_enabled() else 'SILENZIOSA'}")
    print(f"[mic] in ascolto...\n")
    
    while True:
        try:
            text = listen_once(timeout=None, phrase_time_limit=10)
        except KeyboardInterrupt:
            print("\n[exit] arrivederci.")
            break
        except Exception as e:
            print(f"[mic] errore: {e}")
            time.sleep(0.5)
            continue
        
        if not text:
            continue
        
        print(f"> Tu: {text}")
        t_lower = text.lower()
        
        # Comandi rapidi wake word
        if any(p in t_lower for p in ["attiva wake word", "attiva parola di attivazione",
                                       "modalità wake word", "modalita wake word"]):
            wake_required = True
            speak(f"Modalità wake word attivata. Chiamami con '{config.WAKE_WORD}'.")
            continue
        
        if any(p in t_lower for p in ["disattiva wake word", "disattiva parola di attivazione",
                                       "ascolto continuo"]):
            wake_required = False
            speak("Wake word disattivata. Ti ascolto sempre.")
            continue
        
        if any(p in t_lower for p in ["jarvis stop", "spegniti", "esci jarvis", "chiuditi"]):
            speak("A presto, capo.")
            break
        
        # Filtro wake word
        if wake_required:
            if not WAKE_REGEX.search(text):
                continue
            user_text = strip_wake_word(text)
            if not user_text:
                speak("Sono qui, dimmi.")
                continue
        else:
            user_text = strip_wake_word(text) if WAKE_REGEX.search(text) else text
        
        try:
            handle_intent(brain, user_text)
        except Exception as e:
            print(f"[err] handler: {e}")
            speak("Mi sa che qualcosa è andato storto. Riprova.")

if __name__ == "__main__":
    main()
