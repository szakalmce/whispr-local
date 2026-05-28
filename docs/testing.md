# Testowanie — WisprLocal

## Co testujemy

Testowanie manualne — aplikacja jest dla jednego użytkownika, nie wymaga automatycznych testów. Tomek przechodzi przez scenariusze poniżej po każdej istotnej zmianie w kodzie.

## Scenariusze testowe dla MVP

| ID | Scenariusz | Kroki | Oczekiwany wynik |
|----|-----------|-------|-----------------|
| T-001 | Podstawowe dyktowanie | 1. Przytrzymaj ⌥+spacja 2. Powiedz "jutro mam spotkanie z Markiem" 3. Puść | Tekst "Jutro mam spotkanie z Markiem." pojawia się tam gdzie był kursor |
| T-002 | Czyszczenie wypełniaczy | 1. Przytrzymaj ⌥+spacja 2. Powiedz "yyy jutro eee muszę wysłać raport no" 3. Puść | Wklejony tekst nie zawiera "yyy", "eee", "no" |
| T-003 | Wizualny sygnał nagrywania | 1. Przytrzymaj ⌥+spacja | Ikonka w menu bar zmienia wygląd podczas nagrywania |
| T-004 | Ikonka wraca do normalnej | Po puszczeniu klawisza i wklejeniu tekstu | Ikonka wraca do normalnego wyglądu |
| T-005 | Historia dyktowań | 1. Wykonaj 3 dyktowania 2. Kliknij ikonkę w menu bar | Menu pokazuje 3 ostatnie dyktowania z treścią |
| T-006 | Limit historii | 1. Wykonaj 11 dyktowań 2. Sprawdź historię | Historia pokazuje maksymalnie 10 wpisów, najstarszy zniknął |
| T-007 | Restart Maca | 1. Uruchom ponownie komputer 2. Zaloguj się | Ikonka WisprLocal pojawia się automatycznie bez ręcznego uruchamiania |
| T-008 | Różne aplikacje | 1. Otwórz przeglądarkę (np. Chrome) 2. Kliknij w pole tekstowe 3. Użyj skrótu | Tekst pojawia się w polu Chrome |
| T-009 | Wklejanie w Terminal | 1. Otwórz Terminal 2. Użyj skrótu | Tekst pojawia się w terminalu |
| T-010 | Wklejanie w Slack | 1. Otwórz Slack Desktop 2. Kliknij pole wiadomości 3. Użyj skrótu | Tekst pojawia się w polu wiadomości Slack |
| T-011 | Wklejanie w Mail | 1. Otwórz Apple Mail 2. Zacznij nową wiadomość 3. Użyj skrótu | Tekst pojawia się w treści emaila |
| T-012 | Polskie znaki | 1. Powiedz "ścieżka przez łąkę z żółwiem" | Wklejony tekst zawiera poprawne polskie znaki: ś, ł, ż, ó |

## Edge cases do sprawdzenia

| # | Przypadek | Co powinno się stać |
|---|-----------|---------------------|
| E-001 | Brak internetu | Menu bar pokazuje "Błąd: brak połączenia z internetem", aplikacja nie crashuje |
| E-002 | Zły klucz API w .env | Menu bar pokazuje "Błąd: nieprawidłowy klucz OpenAI", aplikacja nie crashuje |
| E-003 | Przytrzymanie klawisza bez mówienia (cisza) | Whisper zwraca pusty string lub szum — nie wklejamy nic, wracamy do IDLE |
| E-004 | Bardzo krótkie nagranie (<0.5 sekundy) | Nie wysyłamy do API, ignorujemy |
| E-005 | Przytrzymanie przez ponad 5 minut | Aplikacja nagrywa normalnie (Whisper obsługuje długie pliki), czas odpowiedzi dłuższy |
| E-006 | Wciśnięcie skrótu gdy nie ma aktywnego pola tekstowego | Tekst trafia do schowka, nic nie jest wklejane (nie ma gdzie) |
| E-007 | Brak dostępu do mikrofonu | Menu bar pokazuje "Błąd: brak dostępu do mikrofonu. Sprawdź ustawienia prywatności" |
| E-008 | Szybkie kolejne dyktowania | Drugie dyktowanie zaczyna się dopiero gdy pierwsze się skończy (brak równoległości) |
| E-009 | Kolizja skrótu klawiszowego z inną apką | Skrót ⌥+spacja jest rzadki — jeśli kolizja, udokumentować jak zmienić w .env |

## Jak testować

1. Przed testami: upewnij się że aplikacja działa (ikonka widoczna w menu bar)
2. Otwórz TextEdit jako "pole testowe" — tam łatwo sprawdzić czy tekst się pojawił
3. Przejdź przez T-001 do T-012 kolejno
4. Jeśli cokolwiek nie działa — sprawdź logi: `tail -f /tmp/wisprlocal-error.log`
