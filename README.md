# WisprLocal

Desktopowa aplikacja dla macOS, która zamienia Twój głos w tekst i wkleja go w miejsce, gdzie aktualnie jest kursor.

Działa w tle jako ikonka mikrofonu w górnym pasku Maca (menu bar). Przytrzymujesz skrót `⌥ + spacja`, mówisz po polsku, puszczasz, a po sekundzie czysty tekst pojawia się w polu, w którym piszesz (Slack, Gmail, Notes, cokolwiek).

Pod spodem: OpenAI Whisper robi transkrypcję, GPT-4o-mini usuwa "yyy", poprawia gramatykę.

## Czego potrzebujesz przed startem

1. **Mac z macOS** (testowane na 13+, Intel i Apple Silicon)
2. **Python 3.11 lub nowszy** — sprawdź w terminalu: `python3 --version`
3. **Klucz API OpenAI** — wygenerujesz tutaj: https://platform.openai.com/api-keys (potrzebujesz konta z doładowaniem, koszt to grosze, mówienie przez godzinę to kilka centów)

## Instalacja krok po kroku

### 1. Pobierz repo na dysk

```bash
git clone https://github.com/szakalmce/whispr-local.git
cd whispr-local
```

### 2. Stwórz wirtualne środowisko Pythona

To izoluje biblioteki tej aplikacji od reszty systemu.

```bash
python3 -m venv venv
source venv/bin/activate
```

Po aktywacji w terminalu zobaczysz `(venv)` na początku linii. Tak ma być.

### 3. Zainstaluj biblioteki

```bash
pip install -r requirements.txt
```

To potrwa minutę, dwie. Instaluje się `sounddevice` (mikrofon), `openai` (API), `pynput` (skrót klawiszowy), `rumps` (ikonka w menu bar) i kilka mniejszych.

### 4. Wpisz swój klucz API

```bash
cp .env.example .env
```

Otwórz plik `.env` w dowolnym edytorze i podmień `sk-twoj-klucz-tutaj` na swój prawdziwy klucz z OpenAI.

```
OPENAI_API_KEY=sk-proj-abc123...twoj-prawdziwy-klucz
WHISPER_MODEL=whisper-1
GPT_MODEL=gpt-4o-mini
MAX_HISTORY=10
AUDIO_SAMPLE_RATE=16000
```

### 5. Daj systemowi uprawnienia (jednorazowo)

macOS musi pozwolić aplikacji na dwie rzeczy. Najpierw odpal aplikację (krok 6), system sam zapyta. Możesz też wejść ręcznie:

- **Mikrofon:** System Settings → Privacy & Security → Microphone → zaznacz Terminal (albo iTerm, w zależności gdzie odpalasz)
- **Accessibility (potrzebne do wklejania tekstu):** System Settings → Privacy & Security → Accessibility → zaznacz Terminal

### 6. Uruchom

```bash
python main.py
```

W górnym pasku Maca pojawi się ikonka mikrofonu. Aplikacja działa.

## Jak używać

1. Ustaw kursor tam, gdzie chcesz żeby pojawił się tekst (np. okno Slacka, pole maila)
2. Przytrzymaj `⌥ + spacja` (Option + spacja)
3. Mów po polsku
4. Puść klawisze
5. Po sekundzie, dwóch tekst pojawi się sam

**Skrót działa GLOBALNIE** w całym systemie, niezależnie od tego, która aplikacja jest aktywna.

## Co dalej, jak chcesz to mieć "na zawsze"

Jak zamkniesz terminal, aplikacja przestanie działać. Żeby uruchamiała się przy starcie Maca, są dwie opcje:

1. **Zbudować jako .app i wrzucić do Aplikacji** — szczegóły w `docs/deployment.md`
2. **Uruchamiać przez launchd** — też w `docs/deployment.md`

## Najczęstsze problemy

**"Nie widzę ikonki w menu bar"**
Sprawdź czy w terminalu pojawiły się błędy. Najczęściej: brak klucza API w `.env` albo brak uprawnień do mikrofonu.

**"Tekst się nie wkleja, tylko widzę go w historii"**
Brakuje uprawnień Accessibility. Wejdź w System Settings → Privacy & Security → Accessibility i dodaj Terminal.

**"Brzęczy, łapie tylko ciszę"**
Mac ma kilka mikrofonów (wbudowany, AirPods, kamera USB). W System Settings → Sound → Input wybierz właściwy.

**"Aplikacja działa wolno"**
To bottleneck po stronie OpenAI API, nie aplikacji. Whisper potrzebuje 1-2 sekundy na transkrypcję, GPT-4o-mini drugie tyle. Razem ok. 2-4 sek.

## Co siedzi w środku

- `main.py` — punkt wejścia
- `app/menu_bar.py` — ikonka w pasku
- `app/recorder.py` — nagrywanie audio
- `app/transcriber.py` — wysyłanie do Whisper
- `app/cleaner.py` — czyszczenie tekstu przez GPT
- `app/injector.py` — wklejanie w aktywne pole
- `app/hotkey.py` — nasłuchiwanie skrótu globalnie
- `app/history.py` — historia 10 ostatnich dyktowań (SQLite)
- `docs/` — pełna dokumentacja techniczna

## Licencja

Projekt prywatny, do użytku własnego. Jak chcesz coś zmienić, fork i baw się.
