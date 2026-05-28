# Deployment — WisprLocal

## Środowiska

| Środowisko | Opis |
|------------|------|
| local (jedyne) | Komputer Tomka — macOS. Brak staging/production, to apka desktopowa |

## Wymagane zmienne środowiskowe (.env)

```env
# Klucz API OpenAI — znajdziesz go na platform.openai.com/api-keys
OPENAI_API_KEY=sk-...

# Opcjonalne ustawienia (mają wartości domyślne)
WHISPER_MODEL=whisper-1
GPT_MODEL=gpt-4o-mini
MAX_HISTORY=10
AUDIO_SAMPLE_RATE=16000
```

Plik `.env` musi być w głównym katalogu projektu. Nigdy nie commituj go do gita.

## Plik .env.example (commitowany do repo)

```env
OPENAI_API_KEY=sk-twoj-klucz-tutaj
WHISPER_MODEL=whisper-1
GPT_MODEL=gpt-4o-mini
MAX_HISTORY=10
AUDIO_SAMPLE_RATE=16000
```

## Wymagania systemowe

- macOS 12 Monterey lub nowszy
- Python 3.11+
- Dostęp do internetu (dla OpenAI API)
- Konto OpenAI z aktywną płatnością (nie darmowy trial)

## Jak uruchomić lokalnie (pierwsze uruchomienie)

```bash
# Krok 1: Upewnij się że masz Python 3.11+
python3 --version

# Krok 2: Wejdź do folderu projektu
cd whispr-local

# Krok 3: Utwórz wirtualne środowisko
python3 -m venv venv

# Krok 4: Aktywuj środowisko
source venv/bin/activate

# Krok 5: Zainstaluj zależności
pip install -r requirements.txt

# Krok 6: Skonfiguruj plik .env
cp .env.example .env
# Otwórz .env w dowolnym edytorze i wpisz swój klucz OpenAI

# Krok 7: Uruchom aplikację
python main.py
```

Po uruchomieniu:
- Ikonka mikrofonu pojawi się w górnym pasku Maca
- Terminal może pozostać otwarty lub możesz go zamknąć (patrz: auto-start)

## Uprawnienia systemowe (jednorazowo, wymagane)

### Dostęp do mikrofonu
1. Uruchom aplikację po raz pierwszy
2. Przejdź do: **System Settings → Privacy & Security → Microphone**
3. Znajdź Terminal (lub Python) i włącz przełącznik ✅

### Dostęp Accessibility (wklejanie tekstu)
1. Przejdź do: **System Settings → Privacy & Security → Accessibility**
2. Kliknij `+` i dodaj Terminal (lub Python) ✅
3. Bez tego uprawnienia aplikacja nie będzie mogła symulować ⌘+V

## Auto-start przy logowaniu do Maca

### Metoda 1: Login Items (prosta, zalecana)

Utwórz plik `~/Library/LaunchAgents/com.tomek.wisprlocal.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.tomek.wisprlocal</string>
    <key>ProgramArguments</key>
    <array>
        <string>/PELNA/SCIEZKA/DO/venv/bin/python</string>
        <string>/PELNA/SCIEZKA/DO/whispr-local/main.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/wisprlocal.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/wisprlocal-error.log</string>
</dict>
</plist>
```

Załaduj agenta:
```bash
launchctl load ~/Library/LaunchAgents/com.tomek.wisprlocal.plist
```

> Zastąp `/PELNA/SCIEZKA/DO/` rzeczywistymi ścieżkami na komputerze.  
> Sprawdź ścieżkę do python: `which python` po aktywacji venv.

## Aktualizacja aplikacji

```bash
cd whispr-local
source venv/bin/activate
git pull  # jeśli używasz gita
pip install -r requirements.txt  # na wypadek nowych zależności
# zrestartuj aplikację
```

## Logi i debugowanie

Logi dostępne po uruchomieniu przez launchd:
```bash
tail -f /tmp/wisprlocal.log        # standardowe logi
tail -f /tmp/wisprlocal-error.log  # błędy
```

## Backup

Jedyna rzecz warta backupu to `data/history.db` (historia dyktowań) i `.env` (klucz API).
Historia jest mała (max 10 wpisów) i nieistotna — brak potrzeby automatycznego backupu.
Klucz API warto zapisać w menedżerze haseł (np. 1Password).
