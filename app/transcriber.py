import os
import time
import logging
import openai

log = logging.getLogger("wisprlocal")

GARBAGE_PHRASES = [
    "napisy stworzone",
    "amara.org",
    "subskrybuj",
    "subscribe",
    "dziękuję za obejrzenie",
    "tłumaczenie",
    "www.",
    "http",
]

MAX_RETRIES = 3
RETRY_DELAY = 1.5


class Transcriber:
    def __init__(self, api_key, model="whisper-1"):
        self.client = openai.OpenAI(api_key=api_key, timeout=30.0)
        self.model = model

    def transcribe(self, audio_path):
        try:
            return self._transcribe_with_retry(audio_path)
        finally:
            if os.path.exists(audio_path):
                os.remove(audio_path)

    def _transcribe_with_retry(self, audio_path):
        last_error = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                with open(audio_path, "rb") as audio_file:
                    transcript = self.client.audio.transcriptions.create(
                        model=self.model,
                        file=audio_file,
                        language="pl",
                        response_format="text",
                    )
                text = transcript.strip() if transcript else ""
                if self._is_garbage(text):
                    return ""
                return text
            except openai.AuthenticationError:
                raise TranscriptionError("Nieprawidłowy klucz OpenAI. Sprawdź plik .env")
            except openai.RateLimitError:
                raise TranscriptionError("Zbyt wiele żądań. Poczekaj chwilę i spróbuj ponownie")
            except openai.APIStatusError as e:
                if e.status_code == 413:
                    raise TranscriptionError("Nagranie za długie. Mów krócej niż ~30 minut")
                last_error = e
                log.warning(f"Błąd API (próba {attempt}/{MAX_RETRIES}): {e.status_code}")
            except Exception as e:
                last_error = e
                log.warning(f"Błąd sieciowy (próba {attempt}/{MAX_RETRIES}): {e}")

            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY * attempt)

        error_str = str(last_error).lower()
        if "connection" in error_str or "timeout" in error_str:
            raise TranscriptionError("Brak połączenia z internetem")
        raise TranscriptionError(f"Błąd transkrypcji po {MAX_RETRIES} próbach: {str(last_error)[:80]}")


    def _is_garbage(self, text):
        lower = text.lower()
        return any(phrase in lower for phrase in GARBAGE_PHRASES)


class TranscriptionError(Exception):
    pass
