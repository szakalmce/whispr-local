# PRD — WisprLocal

## Problem który rozwiązujemy

Wispr Flow kosztuje $17/miesiąc w abonamencie. Tomek chce identyczną funkcjonalność (dyktowanie głosowe z poprawą AI, działające globalnie na Macu) za ułamek tej ceny — płacąc tylko za faktyczne użycie OpenAI API (ok. kilka groszy za dyktowanie).

## Cel produktu

Aplikacja desktopowa na macOS, która działa niewidocznie w tle. Użytkownik wciska skrót klawiszowy, mówi po polsku, a poczyszczony tekst pojawia się dokładnie tam gdzie jest kursor — bez żadnych dodatkowych kroków.

## Użytkownicy

**Jedyny użytkownik: Tomek**
- Kontekst użycia: praca przy komputerze, dyktowanie notatek, emaili, wiadomości na Slacku, treści do dokumentów
- Cel: pisać szybciej niż na klawiaturze, bez konieczności sprzątania tekstu po sobie
- Techniczność: nie-techniczny — aplikacja musi działać bez żadnej wiedzy programistycznej po wstępnej instalacji

## User Stories

- [ ] **US-001:** Jako Tomek chcę przytrzymać `⌥ + spacja` i mówić, żeby tekst pojawił się w miejscu gdzie mam kursor
- [ ] **US-002:** Jako Tomek chcę żeby transkrypt był automatycznie poczyszczony z "yyy", "eee", powtórzeń i błędów gramatycznych, żeby nie musieć go ręcznie poprawiać
- [ ] **US-003:** Jako Tomek chcę widzieć ikonkę mikrofonu w górnym pasku Maca, żeby wiedzieć że aplikacja działa
- [ ] **US-004:** Jako Tomek chcę żeby ikonka zmieniała wygląd podczas nagrywania (np. pulsowała lub zmieniała kolor), żeby wiedzieć że apka mnie słyszy
- [ ] **US-005:** Jako Tomek chcę mieć dostęp do 10 ostatnich dyktowań z poziomu menu ikonki, żeby móc skopiować coś co powiedziałem wcześniej
- [ ] **US-006:** Jako Tomek chcę żeby aplikacja uruchamiała się automatycznie przy starcie Maca, żeby nie musieć jej ręcznie włączać
- [ ] **US-007:** Jako Tomek chcę żeby aplikacja obsługiwała błędy (brak internetu, błąd API) i pokazywała mi czytelny komunikat w menu, żeby wiedzieć co poszło nie tak

## Zakres MVP (v1.0)

- Globalny skrót klawiszowy `⌥ + spacja` (przytrzymaj = nagraj, puść = wyślij)
- Nagrywanie audio z domyślnego mikrofonu
- Transkrypcja przez OpenAI Whisper API (język: polski)
- Czyszczenie tekstu przez GPT-4o-mini (usuwanie wypełniaczy, poprawa gramatyki)
- Automatyczne wklejenie tekstu w aktywne pole tekstowe
- Ikonka w menu bar z wizualnym sygnałem nagrywania
- Historia 10 ostatnich dyktowań dostępna z menu
- Obsługa błędów z komunikatem w menu bar
- Auto-start przy logowaniu do Maca

## Poza zakresem MVP

- Wiele trybów tekstu (email, slack, formalny) — v2
- Komendy głosowe ("napisz formalnie") — v2
- Wsparcie dla innych języków — v2
- Własne słowa kluczowe / słownik — v2
- Synchronizacja historii między urządzeniami — nie planowane
- Interfejs graficzny do ustawień — v2 (na razie plik .env)
- Obsługa wielu użytkowników — nie planowane

## Definition of Done

Funkcja jest "gotowa" gdy:
- [ ] działa zgodnie ze scenariuszem użycia opisanym w User Story
- [ ] obsługuje błędy — użytkownik widzi czytelny komunikat w menu bar zamiast crasha
- [ ] działa po ponownym uruchomieniu Maca bez żadnej interwencji
- [ ] wklejony tekst jest po polsku i pozbawiony wypełniaczy
- [ ] czas od puszczenia klawisza do pojawienia się tekstu ≤ 4 sekundy dla dyktowania do 30 sekund
