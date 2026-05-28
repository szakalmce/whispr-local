# CLAUDE.md — WisprLocal

## Co to za projekt

WisprLocal to desktopowa aplikacja dla macOS działająca w tle jako ikonka w górnym pasku systemowym (menu bar). Użytkownik przytrzymuje skrót klawiszowy `⌥ + spacja`, mówi po polsku, a aplikacja nagrywa głos, wysyła go do OpenAI Whisper (transkrypcja), następnie czyści tekst przez GPT-4o-mini (usuwa "yyy", poprawia gramatykę) i automatycznie wkleja gotowy tekst w miejsce gdzie aktualnie jest kursor. Wszystko działa lokalnie — bez serwera, bez chmury własnej, tylko OpenAI API.

## Stack technologiczny

- **Język:** Python 3.11+
- **Nagrywanie audio:** `sounddevice` + `soundfile`
- **Transkrypcja:** OpenAI Whisper API (`whisper-1`)
- **Poprawa tekstu:** OpenAI GPT-4o-mini
- **Skrót klawiszowy (globalny):** `pynput`
- **Wklejanie tekstu:** `pyperclip` + symulacja `⌘+V` przez `pynput`
- **Ikonka w menu bar:** `rumps`
- **Historia dyktowań:** SQLite przez wbudowaną bibliotekę `sqlite3`
- **Konfiguracja:** plik `.env` z `python-dotenv`
- **Zależności:** `requirements.txt`

## Struktura folderów

```
whispr-local/
├── CLAUDE.md                  ← ten plik
├── README.md                  ← jak uruchomić (dla użytkownika)
├── requirements.txt           ← wszystkie zależności Python
├── .env.example               ← szablon zmiennych środowiskowych
├── .env                       ← NIE COMMITOWAĆ - klucz API
├── .gitignore
├── main.py                    ← punkt wejścia, uruchamia aplikację
├── app/
│   ├── __init__.py
│   ├── menu_bar.py            ← ikonka i menu w pasku systemowym (rumps)
│   ├── recorder.py            ← nagrywanie audio z mikrofonu
│   ├── transcriber.py         ← wysyłanie do Whisper API
│   ├── cleaner.py             ← czyszczenie tekstu przez GPT-4o-mini
│   ├── injector.py            ← wklejanie tekstu w aktywne pole
│   ├── hotkey.py              ← globalny listener na ⌥ + spacja
│   └── history.py             ← zapis i odczyt historii w SQLite
├── data/
│   └── history.db             ← baza SQLite (tworzona automatycznie)
└── docs/
    ├── PRD.md
    ├── architecture.md
    ├── data-model.md
    ├── api.md
    ├── deployment.md
    ├── testing.md
    └── non-functional.md
```

## Jak uruchomić lokalnie

```bash
# 1. Sklonuj lub rozpakuj projekt
cd whispr-local

# 2. Utwórz wirtualne środowisko Python
python3 -m venv venv
source venv/bin/activate

# 3. Zainstaluj zależności
pip install -r requirements.txt

# 4. Skopiuj plik z konfiguracją i uzupełnij klucz API
cp .env.example .env
# Otwórz .env i wpisz swój klucz OpenAI

# 5. Uruchom aplikację
python main.py
```

Po uruchomieniu ikonka mikrofonu pojawi się w górnym pasku Maca.

**Wymagane uprawnienia systemowe (jednorazowo):**
- Dostęp do mikrofonu: System Settings → Privacy & Security → Microphone → Terminal/Python ✅
- Dostęp Accessibility (wklejanie tekstu): System Settings → Privacy & Security → Accessibility → Terminal/Python ✅

## Kluczowe zasady dla Claude Code

1. **Nie używaj żadnego frameworka webowego** — to jest aplikacja desktopowa, nie web app
2. **Jedna odpowiedzialność na plik** — recorder.py tylko nagrywa, transcriber.py tylko transkrybuje itd.
3. **Wszystkie klucze API tylko z `.env`** — nigdy hardcoded w kodzie
4. **Obsługa błędów na każdym etapie** — brak internetu, błąd API, brak dostępu do mikrofonu — użytkownik musi zobaczyć czytelny komunikat w menu bar, nie crash
5. **Historia max 10 wpisów** — przy dodawaniu nowego wpisu do SQLite usuń najstarszy jeśli jest już 10
6. **Skrót klawiszowy: przytrzymaj = nagrywaj, puść = stop i wyślij** — NIE toggle (kliknij raz włącz, kliknij raz wyłącz)
7. **Wklejanie przez schowek** — skopiuj tekst do clipboard, symuluj ⌘+V, a następnie przywróć poprzednią zawartość schowka
8. **Brak powiadomień systemowych** — po wklejeniu tekst po prostu się pojawia, cisza
9. **Aplikacja musi działać po zamknięciu terminala** — użyj `launchd` lub uruchamiaj jako daemon

## Szczegóły — gdzie szukać

- Wymagania produktowe → `docs/PRD.md`
- Architektura i przepływ danych → `docs/architecture.md`
- Model bazy danych → `docs/data-model.md`
- Szczegóły wywołań API → `docs/api.md`
- Jak wdrożyć i uruchomić przy starcie Maca → `docs/deployment.md`
- Scenariusze testowe → `docs/testing.md`
- Wydajność i bezpieczeństwo → `docs/non-functional.md`
