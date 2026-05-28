# API — WisprLocal

Aplikacja wywołuje dwa zewnętrzne endpointy OpenAI. Poniżej dokumentacja jak i z jakimi parametrami.

---

## 1. Transkrypcja audio — OpenAI Whisper

### POST https://api.openai.com/v1/audio/transcriptions

**Co robi:** Przyjmuje plik audio `.wav` i zwraca tekst po polsku.

**Nagłówki:**
```
Authorization: Bearer {OPENAI_API_KEY}
Content-Type: multipart/form-data
```

**Parametry żądania (multipart/form-data):**
| Parametr | Wartość | Opis |
|----------|---------|------|
| file | [plik .wav] | Nagranie głosu Tomka |
| model | `whisper-1` | Model transkrypcji OpenAI |
| language | `pl` | Wymuszamy polski — lepszy wynik niż auto-detect |
| response_format | `text` | Zwróć czysty tekst, nie JSON |

**Przykładowe wywołanie w Python:**
```python
import openai

client = openai.OpenAI(api_key=OPENAI_API_KEY)

with open(audio_path, "rb") as audio_file:
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
        language="pl",
        response_format="text"
    )
# transcript to string z surowym tekstem
```

**Przykładowa odpowiedź:**
```
yyy jutro muszę eee wysłać ten raport do klienta no i też eee zadzwonić do Marka
```

**Błędy do obsłużenia:**
| Kod | Przyczyna | Co pokazać użytkownikowi |
|-----|-----------|--------------------------|
| 401 | Zły klucz API | "Błąd: nieprawidłowy klucz OpenAI. Sprawdź plik .env" |
| 413 | Plik za duży (>25MB) | "Nagranie za długie. Mów krócej niż ~30 minut" |
| 429 | Przekroczony limit API | "Zbyt wiele żądań. Poczekaj chwilę i spróbuj ponownie" |
| 500 | Błąd OpenAI | "Błąd serwera OpenAI. Spróbuj ponownie" |
| brak sieci | Timeout | "Brak połączenia z internetem" |

---

## 2. Czyszczenie tekstu — OpenAI GPT-4o-mini

### POST https://api.openai.com/v1/chat/completions

**Co robi:** Przyjmuje surowy transkrypt i zwraca poczyszczony, poprawny tekst po polsku.

**Nagłówki:**
```
Authorization: Bearer {OPENAI_API_KEY}
Content-Type: application/json
```

**System prompt (niezmienialny):**
```
Jesteś edytorem tekstu. Otrzymujesz surowy transkrypt mowy po polsku.
Twoim zadaniem jest:
1. Usunąć wypełniacze: "yyy", "eee", "hmm", "no", "znaczy", "jakby", "wiesz"
2. Poprawić gramatykę i interpunkcję
3. Zachować oryginalny sens i słownictwo - nie parafrazuj
4. Nie dodawać niczego od siebie
5. Zwróć TYLKO poczyszczony tekst, bez żadnych komentarzy ani wyjaśnień

Jeśli tekst jest sensowny - zwróć go w poprawionej formie.
Jeśli transkrypt to szum lub niezrozumiały dźwięk - zwróć pusty string.
```

**Parametry żądania (JSON):**
```json
{
  "model": "gpt-4o-mini",
  "messages": [
    {
      "role": "system",
      "content": "[system prompt jak wyżej]"
    },
    {
      "role": "user",
      "content": "[surowy tekst z Whisper]"
    }
  ],
  "max_tokens": 1000,
  "temperature": 0.1
}
```

> `temperature: 0.1` — model ma być przewidywalny i precyzyjny, nie kreatywny.

**Przykładowe wywołanie w Python:**
```python
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": raw_transcript}
    ],
    max_tokens=1000,
    temperature=0.1
)
cleaned_text = response.choices[0].message.content.strip()
```

**Przykładowa odpowiedź:**
```
Jutro muszę wysłać ten raport do klienta i zadzwonić do Marka.
```

**Błędy do obsłużenia:**
| Kod | Przyczyna | Co pokazać użytkownikowi |
|-----|-----------|--------------------------|
| 401 | Zły klucz API | "Błąd: nieprawidłowy klucz OpenAI. Sprawdź plik .env" |
| 429 | Przekroczony limit | "Zbyt wiele żądań. Poczekaj chwilę" |
| 500 | Błąd OpenAI | "Błąd serwera OpenAI. Spróbuj ponownie" |
| brak sieci | Timeout | "Brak połączenia z internetem" |

---

## Szacunkowe koszty API

| Operacja | Model | Koszt |
|----------|-------|-------|
| Transkrypcja 30s audio | whisper-1 | ~$0.003 |
| Czyszczenie ~100 słów | gpt-4o-mini | ~$0.0001 |
| **Łącznie za jedno dyktowanie** | | **~$0.003** |

Przy 50 dyktowaniach dziennie: ~$0.15/dzień = ~$4.50/miesiąc.
