# Model danych — WisprLocal

## Encje i ich pola

### dictations (historia dyktowań)

Tabela SQLite przechowywana w `data/history.db`.

| Pole | Typ | Opis | Wymagane |
|------|-----|------|----------|
| id | INTEGER | Auto-inkrementowany klucz główny | ✅ |
| created_at | TEXT | Data i czas dyktowania (ISO 8601, UTC) | ✅ |
| raw_text | TEXT | Surowy tekst z Whisper przed czyszczeniem | ✅ |
| cleaned_text | TEXT | Tekst po czyszczeniu przez GPT-4o-mini | ✅ |
| duration_seconds | REAL | Długość nagrania w sekundach | ❌ |
| whisper_model | TEXT | Wersja modelu Whisper (np. "whisper-1") | ✅ |

### Przykładowy wiersz

```
id:               7
created_at:       "2024-01-15T09:23:41Z"
raw_text:         "yyy napisz że eee jutro spotkanie z klientem o dziesiątej"
cleaned_text:     "Napisz, że jutro spotkanie z klientem o dziesiątej."
duration_seconds: 4.2
whisper_model:    "whisper-1"
```

## SQL do stworzenia tabeli

```sql
CREATE TABLE IF NOT EXISTS dictations (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at       TEXT    NOT NULL,
    raw_text         TEXT    NOT NULL,
    cleaned_text     TEXT    NOT NULL,
    duration_seconds REAL,
    whisper_model    TEXT    NOT NULL DEFAULT 'whisper-1'
);
```

## Relacje między encjami

Brak — jedna tabela, brak relacji.

## Logika ograniczenia do 10 wpisów

Po każdym `INSERT` wykonaj:

```sql
DELETE FROM dictations
WHERE id NOT IN (
    SELECT id FROM dictations
    ORDER BY created_at DESC
    LIMIT 10
);
```

## Indeksy i wydajność

Nie są potrzebne — maksymalnie 10 wpisów w tabeli. Żadna operacja nie będzie wolna.

## Polityka danych

- Dane przechowywane lokalnie na komputerze Tomka w `data/history.db`
- Brak synchronizacji do chmury
- Dane wrażliwe: plik `.env` z kluczem OpenAI — **nie może trafić do repozytorium git** (dodany do `.gitignore`)
- Audio: pliki tymczasowe `.wav` tworzone w pamięci RAM lub katalogu tymczasowym systemu, usuwane natychmiast po transkrypcji
- Retencja historii: ostatnie 10 dyktowań, starsze automatycznie usuwane
