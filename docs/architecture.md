# Architektura — WisprLocal

## Diagram przepływu danych

```
[Tomek przytrzymuje ⌥+spacja]
         │
         ▼
[hotkey.py — wykrywa wciśnięcie]
         │
         ▼
[recorder.py — nagrywa audio z mikrofonu do pamięci RAM]
         │
[Tomek puszcza ⌥+spacja]
         │
         ▼
[recorder.py — zatrzymuje nagrywanie, zwraca plik audio .wav]
         │
         ▼
[transcriber.py — wysyła .wav do OpenAI Whisper API]
         │  (HTTP request → OpenAI)
         ▼
[transcriber.py — otrzymuje surowy tekst po polsku]
         │
         ▼
[cleaner.py — wysyła surowy tekst do GPT-4o-mini]
         │  (HTTP request → OpenAI)
         ▼
[cleaner.py — otrzymuje poczyszczony tekst]
         │
         ├──► [history.py — zapisuje do SQLite]
         │
         ▼
[injector.py — kopiuje tekst do schowka, symuluje ⌘+V]
         │
         ▼
[Tekst pojawia się w aktywnym polu tekstowym]
```

## Komponenty systemu

| Komponent | Plik | Technologia | Odpowiedzialność |
|-----------|------|-------------|-----------------|
| Menu bar UI | `app/menu_bar.py` | rumps | Ikonka, menu, historia, stany (idle/nagrywanie/błąd) |
| Hotkey listener | `app/hotkey.py` | pynput | Nasłuchuje globalnie na ⌥+spacja, triggeruje nagrywanie |
| Rejestrator audio | `app/recorder.py` | sounddevice + soundfile | Nagrywa audio z mikrofonu do tymczasowego pliku .wav |
| Transkrypcja | `app/transcriber.py` | OpenAI Whisper API | Zamienia .wav na surowy tekst po polsku |
| Czyszczenie tekstu | `app/cleaner.py` | OpenAI GPT-4o-mini | Usuwa wypełniacze, poprawia gramatykę |
| Wklejanie tekstu | `app/injector.py` | pyperclip + pynput | Wkleja tekst w aktywne pole przez symulację ⌘+V |
| Historia | `app/history.py` | sqlite3 (wbudowane) | Zapis/odczyt 10 ostatnich dyktowań |
| Punkt wejścia | `main.py` | Python | Inicjalizuje wszystkie komponenty, uruchamia pętlę |

## Jak komponenty się komunikują

Wszystkie komponenty działają w jednym procesie Python. Komunikacja przez bezpośrednie wywołania funkcji i kolejkę (`queue.Queue`) dla bezpieczeństwa wątkowego:

1. `hotkey.py` działa w osobnym wątku (pynput wymaga tego)
2. Gdy wykryje wciśnięcie — wysyła sygnał do głównego wątku przez `Queue`
3. Główny wątek uruchamia `recorder.py`
4. Gdy hotkey puszczony — `recorder.py` zatrzymuje się i zwraca dane audio
5. Główny wątek woła kolejno: `transcriber` → `cleaner` → `injector` → `history`
6. `menu_bar.py` aktualizuje ikonkę na każdym etapie

## Stany aplikacji

```
IDLE (ikonka normalna)
  │
  ├── [⌥+spacja wciśnięte] → RECORDING (ikonka zmieniona)
  │     │
  │     └── [⌥+spacja puszczone] → PROCESSING (ikonka ładowania)
  │           │
  │           ├── [sukces] → IDLE + tekst wklejony
  │           │
  │           └── [błąd] → ERROR (komunikat w menu) → IDLE
  │
  └── [kliknięcie ikonki] → otwiera menu z historią
```

## Zewnętrzne integracje

| Serwis | Cel | Endpoint |
|--------|-----|----------|
| OpenAI Whisper API | Transkrypcja audio → tekst | `POST /v1/audio/transcriptions` |
| OpenAI Chat API | Czyszczenie tekstu | `POST /v1/chat/completions` |

Oba wywołania są synchroniczne (jedno po drugim), nie równoległe.

## Decyzje architektoniczne i uzasadnienia

**Dlaczego nie lokalny Whisper (offline)?**
Lokalny model Whisper wymagałby pobrania ~1.5GB modelu i byłby 3-5x wolniejszy na Macu bez GPU. Koszt API to ~0.006$/minutę — przy 100 dyktowaniach dziennie po 30 sekund to ~$0.30/dzień. Tanie i szybkie.

**Dlaczego SQLite zamiast Supabase?**
Historia to 10 wpisów lokalnie dla jednego użytkownika. Supabase to overkill — dodałoby zależność od internetu, konfigurację serwera i zbędną złożoność.

**Dlaczego wklejanie przez schowek a nie bezpośrednie wpisywanie?**
Bezpośrednie symulowanie klawiatury litera po literze jest zawodne dla polskich znaków (ą, ę, ś...). Wklejanie przez schowek + ⌘+V działa niezawodnie w 100% aplikacji.

**Dlaczego rumps a nie inne frameworki?**
`rumps` to najprostsza biblioteka Python do menu bar apps na macOS. Minimalna konfiguracja, dobre wsparcie dla macOS 12+.
