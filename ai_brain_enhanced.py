"""Cervello Jarvis OFFLINE POTENZIATO - Pattern matching avanzato con nuove funzionalità.

MIGLIORAMENTI:
- Riconoscimento comandi Spotify migliorato (desktop app)
- Supporto per pause, resume, next, previous
- Comandi modalità vocale (silenzioso/parla)
- Più varianti naturali per ogni comando
"""
import json
import re
import random
import datetime
from typing import Optional, List
import config
from local_ai import answer_offline, search_knowledge_base, _ollama_pick_model

SYSTEM_PROMPT = """Sei Jarvis, un assistente vocale italiano con personalità sarcastica,
elegante, leggermente snob (come il Jarvis di Iron Man)."""

# Risposte predefinite per chat
CHAT_RESPONSES = {
    "ciao": [
        "Salve, signore. Cosa posso fare per lei?",
        "Buongiorno, capo. Sono qui.",
        "Ciao. Jarvis a rapporto.",
    ],
    "come stai": [
        "Sistemi operativi al 100%, grazie per l'interessamento.",
        "Tutti i sistemi funzionano perfettamente.",
        "Mai stato meglio, signore.",
    ],
    "ci sei": [
        "Sono sempre qui, signore.",
        "Presente e operativo.",
        "A sua disposizione, capo.",
    ],
    "grazie": [
        "Prego, signore.",
        "È sempre un piacere.",
        "Sono qui per questo.",
    ],
    "chi sei": [
        "Sono Jarvis, il suo assistente personale offline.",
        "Jarvis, intelligenza artificiale al suo servizio.",
        "Il suo maggiordomo digitale, signore.",
    ],
    "cosa sai fare": [
        "Posso aprire e chiudere app, gestire timer, controllare Spotify, fornire info di sistema, fare calcoli e molto altro.",
        "Controllo applicazioni, musica, timer, calcolatrice, appunti vocali e informazioni di sistema.",
        "Gestisco app, musica, timer, calcoli, appunti e monitoro il sistema.",
    ],
}

class JarvisBrainEnhanced:
    def __init__(self):
        self.notes = []  # Appunti vocali temporanei
        print("[ai] Cervello potenziato OFFLINE attivo")
        print("[ai] Nuove funzionalità: controllo Spotify desktop, modalità vocale, più comandi")
        
        # Rileva (in modo non bloccante) se Ollama è disponibile per risposte avanzate
        try:
            model = _ollama_pick_model()
            if model:
                print(f"[ai] Ollama locale rilevato (modello: {model}) -- risposte avanzate ON")
            else:
                print("[ai] Ollama non rilevato -- uso knowledge base locale (per AI generativa: installa Ollama)")
        except Exception:
            pass
    
    def chat(self, user_text: str) -> str:
        """Risponde usando: 1) saluti/pattern predefiniti, 2) KB locale, 3) Ollama, 4) fallback generico."""
        text_lower = user_text.lower().strip()
        
        # 1) Saluti / pattern conversazionali predefiniti (risposta istantanea con personalità)
        for pattern, responses in CHAT_RESPONSES.items():
            if pattern in text_lower:
                return random.choice(responses)
        
        # 2) Knowledge base locale + Ollama (se installato)
        try:
            offline_ans = answer_offline(user_text)
        except Exception as e:
            print(f"[ai] errore answer_offline: {e}")
            offline_ans = None
        
        if offline_ans:
            return offline_ans
        
        # 3) Risposte generiche basate su domande
        if "?" in user_text or any(w in text_lower for w in ["come", "perche", "perché", "quando", "dove", "cosa", "chi"]):
            return self._generate_question_response(text_lower)
        
        # 4) Risposta generica
        generic_responses = [
            "Interessante osservazione, signore.",
            "Capisco. Desidera che approfondisca?",
            "Prendo nota, capo.",
            "Ha ragione, signore.",
            "Molto bene.",
        ]
        return random.choice(generic_responses)
    
    def _generate_question_response(self, text: str) -> str:
        """Genera risposte per domande generiche."""
        if "come funziona" in text or "come si fa" in text:
            return "Per questa domanda specifica, suggerirei una ricerca dettagliata."
        
        if "perche" in text or "perché" in text:
            return "Interessante quesito. Le ragioni potrebbero essere molteplici."
        
        if "quando" in text:
            return "Per informazioni precise su tempistiche, meglio verificare fonti specifiche."
        
        if "dove" in text:
            return "Per localizzazioni precise, una ricerca potrebbe essere utile."
        
        if "cosa" in text:
            return "Interessante domanda, signore."
        
        if "chi" in text:
            return "Per dettagli su persone specifiche, una ricerca sarebbe utile."
        
        return "Non ho informazioni specifiche su questo, signore."
    
    def classify(self, user_text: str) -> dict:
        """Classifica intento usando logica euristica POTENZIATA."""
        return self._heuristic_classify(user_text)
    
    def pick_best_app(self, target: str, candidates: List[str]) -> Optional[str]:
        """Sceglie app usando fuzzy matching locale."""
        if not candidates:
            return None
        
        target_lower = target.lower()
        
        # Match esatto
        for c in candidates:
            if c.lower() == target_lower:
                return c
        
        # Match parziale
        for c in candidates:
            if target_lower in c.lower() or c.lower() in target_lower:
                return c
        
        # Match parole
        target_words = target_lower.split()
        best_match = None
        best_score = 0
        
        for c in candidates:
            c_lower = c.lower()
            score = sum(1 for word in target_words if word in c_lower)
            if score > best_score:
                best_score = score
                best_match = c
        
        return best_match if best_score > 0 else None
    
    def _heuristic_classify(self, text: str) -> dict:
        """Classifica l'intento dell'utente basandosi su pattern di testo."""
        t = text.lower().strip()
        
        # ========== MODALITÀ VOCALE (NUOVO) ==========
        if any(w in t for w in ["modalità silenziosa", "modalita silenziosa", "silenzioso", 
                                 "non parlare", "zitto", "muto jarvis", "smetti di parlare",
                                 "stai zitto", "silenzio"]):
            return {"intent": "voice_mode", "mode": "silent"}
        
        if any(w in t for w in ["modalità vocale", "modalita vocale", "torna a parlare", 
                                 "riattiva voce", "parla", "parla di nuovo", "riprendi a parlare",
                                 "attiva voce"]):
            return {"intent": "voice_mode", "mode": "speak"}
        
        # ========== APRI APP ==========
        if any(w in t for w in ["apri ", "avvia ", "lancia ", "esegui ", "start ", "open "]):
            target = t
            for prefix in ["apri ", "avvia ", "lancia ", "esegui ", "start ", "open "]:
                if prefix in target:
                    target = target.split(prefix, 1)[1].strip()
                    break
            return {"intent": "open_app", "target": target}
        
        # ========== CHIUDI APP ==========
        if any(w in t for w in ["chiudi ", "ferma ", "termina ", "esci da ", "close "]):
            target = t
            for prefix in ["chiudi ", "ferma ", "termina ", "esci da ", "close "]:
                if prefix in target:
                    target = target.split(prefix, 1)[1].strip()
                    break
            return {"intent": "close_app", "target": target}
        
        # ========== SPOTIFY DESKTOP POTENZIATO (NUOVO) ==========
        
        # Play/Riproduci con canzone
        if any(w in t for w in ["riproduci", "metti", "suona", "play", "metti su", "fai partire"]):
            # Estrai nome canzone
            song = t
            for prefix in ["riproduci su spotify ", "riproduci ", "metti su spotify ", "metti su ", "metti ",
                          "suona su spotify ", "suona ", "play su spotify ", "play ", "fai partire ",
                          "apri su spotify ", "cerca su spotify ", "spotify "]:
                if prefix in song:
                    song = song.split(prefix, 1)[1].strip()
                    break
            
            # Rimuovi "su spotify" dalla fine se presente
            song = re.sub(r"\s*su\s+spotify\s*$", "", song)
            
            if song and "spotify" not in song:  # Ha una canzone da cercare
                return {"intent": "spotify_play", "song": song}
        
        # Pause/Pausa
        if any(w in t for w in ["pausa", "pause", "metti in pausa", "ferma la musica", 
                                 "stoppa", "stop musica", "interrompi"]):
            return {"intent": "spotify_control", "action": "pause"}
        
        # Resume/Riprendi
        if any(w in t for w in ["riprendi", "resume", "continua", "vai avanti", "riavvia musica",
                                 "riparti", "fai ripartire"]):
            return {"intent": "spotify_control", "action": "resume"}
        
        # Next/Prossima
        if any(w in t for w in ["prossima", "next", "avanti", "successiva", "skip", "salta",
                                 "prossima canzone", "canzone successiva"]):
            return {"intent": "spotify_control", "action": "next"}
        
        # Previous/Precedente
        if any(w in t for w in ["precedente", "previous", "indietro", "prima", "canzone prima",
                                 "torna indietro", "canzone precedente"]):
            return {"intent": "spotify_control", "action": "previous"}
        
        # ========== RICERCA WEB ==========
        if any(w in t for w in ["cerca ", "googla ", "trova su ", "ricerca ", "cerca su google", "cerca su chrome"]):
            q = t
            for prefix in ["cerca su google ", "cerca su chrome ", "cerca su bing ",
                          "cerca su ", "cerca ", "googla ", "trova su google ",
                          "ricerca su google ", "ricerca "]:
                if prefix in q:
                    q = q.split(prefix, 1)[1].strip()
                    break
            return {"intent": "web_search", "query": q}
        
        # ========== AZIONI DI SISTEMA ==========
        if any(w in t for w in ["alza volume", "abbassa volume", "spegni", "riavvia", "chiudi finestra", "muto"]):
            action = None
            if "alza" in t and "volume" in t:
                action = "volume_up"
            elif "abbassa" in t and "volume" in t:
                action = "volume_down"
            elif "muto" in t or "silenzia" in t:
                action = "mute"
            elif "spegni" in t and "pc" in t:
                action = "shutdown"
            elif "riavvia" in t:
                action = "restart"
            elif "blocca" in t:
                action = "lock"
            elif "chiudi finestra" in t or "chiudi la finestra" in t:
                action = "close_window"
            
            if action:
                return {"intent": "system", "action": action}
        
        # ========== TIMER ==========
        if any(w in t for w in ["timer", "sveglia", "allarme", "imposta timer"]):
            seconds = 0
            text = ""
            
            # Estrai durata
            if "ora" in t or "ore" in t:
                match = re.search(r"(\d+)\s*(ora|ore)", t)
                if match:
                    seconds = int(match.group(1)) * 3600
            
            if "minuto" in t or "minuti" in t:
                match = re.search(r"(\d+)\s*(minuto|minuti)", t)
                if match:
                    seconds += int(match.group(1)) * 60
            
            if "secondo" in t or "secondi" in t:
                match = re.search(r"(\d+)\s*(secondo|secondi)", t)
                if match:
                    seconds += int(match.group(1))
            
            # Estrai testo descrittivo
            for word in ["per", "per fare", "per ricordare", "chiamato"]:
                if word in t:
                    parts = t.split(word, 1)
                    if len(parts) > 1:
                        text = parts[1].strip()
                        break
            
            return {"intent": "timer", "seconds": seconds, "text": text}
        
        # ========== CALCOLATRICE ==========
        if any(w in t for w in ["calcola", "quanto fa", "quanto è", "quanto e'", "risultato"]):
            expression = t
            for prefix in ["calcola ", "quanto fa ", "quanto è ", "quanto e' ", "dimmi quanto fa "]:
                if prefix in expression:
                    expression = expression.split(prefix, 1)[1].strip()
                    break
            return {"intent": "calculate", "expression": expression}
        
        # ========== INFO SISTEMA ==========
        if any(w in t for w in ["ram", "memoria", "cpu", "processore", "disco", "spazio", "batteria"]):
            info_type = "all"
            if "ram" in t or "memoria" in t:
                info_type = "ram"
            elif "cpu" in t or "processore" in t:
                info_type = "cpu"
            elif "disco" in t or "spazio" in t:
                info_type = "disk"
            elif "batteria" in t:
                info_type = "battery"
            
            return {"intent": "system_info", "type": info_type}
        
        # ========== DATA E ORA ==========
        if any(w in t for w in ["che ora", "che ore", "ora e'", "ora è", "orario", "che giorno", "data"]):
            return {"intent": "datetime"}
        
        # ========== APPUNTI VOCALI ==========
        if any(w in t for w in ["annota", "prendi nota", "ricorda", "salva nota", "appunta"]):
            note = t
            for prefix in ["annota ", "prendi nota ", "ricorda ", "ricorda che ", "salva nota ", "appunta "]:
                if prefix in note:
                    note = note.split(prefix, 1)[1].strip()
                    break
            return {"intent": "save_note", "note": note}
        
        if any(w in t for w in ["leggi note", "leggi appunti", "che note", "mostra note", 
                                 "dimmi le mie note", "dimmi note", "quali sono le mie note", 
                                 "mostrami le note", "quali note ho"]):
            return {"intent": "read_notes"}
        
        # Default: chat
        return {"intent": "chat"}
