# Wymagania niefunkcjonalne — WisprLocal

## Wydajność

| Metryka | Cel | Uwagi |
|---------|-----|-------|
| Czas od puszczenia klawisza do wklejenia tekstu | ≤ 4 sekundy (dla nagrań do 30s) | Zależy od szybkości internetu i obciążenia OpenAI API |
| Zużycie CPU podczas nasłuchiwania (idle) | < 1% | pynput + rumps są bardzo lekkie |
| Zużycie CPU podczas nagrywania | < 5% | sounddevice jest efektywny |
| Zużycie RAM | < 100MB | Pliki audio trzymane tymczasowo, usuwane po transkrypcji |
| Rozmiar pliku audio wysyłanego do Whisper | < 1MB dla nagrania 30s | WAV 16kHz mono |

## Bezpieczeństwo

**Uwierzytelnianie:** Brak — aplikacja działa tylko lokalnie dla jednego użytkownika (Tomka). System operacyjny macOS jest "bramkarzem".

**Klucz API OpenAI:**
- Przechowywany wyłącznie w pliku `.env` na dysku lokalnym
- Nigdy nie logowany (nie pojawia się w plikach logów)
- Plik `.env` w `.gitignore` — nie może trafić do repozytorium
- W razie wycieku: natychmiast unieważnij klucz na platform.openai.com i wygeneruj nowy

**Dane audio:**
- Pliki `.wav` tworzone tymczasowo (w `/tmp` lub pamięci RAM)
- Usuwane natychmiast po otrzymaniu transkrypcji z Whisper API
- Audio jest wysyłane do OpenAI — podlega [polityce prywatności OpenAI](https://openai.com/policies/privacy-policy)

**Historia dyktowań:**
- Przechowywana lokalnie w `data/history.db` (SQLite)
- Dostępna tylko dla zalogowanego użytkownika macOS
- Brak szyfrowania bazy — akceptowalne dla danych na prywatnym komputerze

**Komunikacja sieciowa:**
- Tylko HTTPS (OpenAI API wymusza TLS)
- Brak własnego serwera — żadne dane nie trafiają nigdzie poza OpenAI

## Dostępność i niezawodność

| Aspekt | Decyzja |
|--------|---------|
| Planowane okna serwisowe | Brak — aplikacja desktopowa, aktualizacje ręczne |
| Akceptowalny downtime | Dowolny — to narzędzie osobiste, nie produkcja |
| Zachowanie przy braku internetu | Czytelny komunikat w menu, aplikacja nie crashuje, można normalnie używać komputera |
| Zachowanie przy awarii OpenAI | j.w. — komunikat o błędzie, powrót do IDLE |
| Auto-restart po crashu | launchd z `KeepAlive: true` — aplikacja restartuje się automatycznie |

## Skalowalność

**Aktualne potrzeby:** 1 użytkownik, ~50 dyktowań dziennie, nagrania 5–60 sekund.

**Skalowalność nie jest wymaganiem** — aplikacja jest zaprojektowana dla jednej osoby. Jeśli w przyszłości miałoby korzystać więcej osób, wymagałoby to całkowitego przeprojektowania (web app, serwer, baza w chmurze).

## Prywatność danych

- Audio leci do OpenAI API — treść dyktowań jest przez chwilę na serwerach OpenAI
- Według polityki OpenAI: dane z API nie są używane do trenowania modeli (dla płatnych kont)
- Historia 10 dyktowań siedzi na dysku — Tomek jest jedynym właścicielem
- Brak telemetrii, brak analytics, brak logowania do zewnętrznych serwisów

## Kompatybilność

- **Wymagany system:** macOS 12 Monterey lub nowszy
- **Wymagany Python:** 3.11 lub nowszy
- **Testowane na:** macOS 14 Sonoma, Apple Silicon (M1/M2/M3) i Intel
- **Nie działa na:** Windows, Linux (wymaga przepisania menu bar i hotkey)
