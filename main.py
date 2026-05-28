import os
import sys

# Certyfikaty SSL — MUSI być przed importem openai/httpx
try:
    import certifi
    os.environ["SSL_CERT_FILE"] = certifi.where()
    os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()
except ImportError:
    pass

import ssl
# Monkey-patch: jeśli domyślny context nie znajdzie certów, użyj certifi
_original_create_default_context = ssl.create_default_context
def _patched_create_default_context(purpose=ssl.Purpose.SERVER_AUTH, *, cafile=None, capath=None, cadata=None):
    try:
        return _original_create_default_context(purpose, cafile=cafile, capath=capath, cadata=cadata)
    except (FileNotFoundError, OSError):
        try:
            import certifi
            return _original_create_default_context(purpose, cafile=certifi.where(), capath=capath, cadata=cadata)
        except ImportError:
            raise
ssl.create_default_context = _patched_create_default_context

import threading
import logging
import logging.handlers

# Dodaj paczki z venv gdy uruchamiamy przez Python.app
venv_site = os.path.join(os.path.dirname(__file__), "venv", "lib")
for d in os.listdir(venv_site) if os.path.isdir(venv_site) else []:
    sp = os.path.join(venv_site, d, "site-packages")
    if os.path.isdir(sp) and sp not in sys.path:
        sys.path.insert(0, sp)

from dotenv import load_dotenv

from app.menu_bar import WisprMenuBar
from app.hotkey import HotkeyListener
from app.recorder import Recorder
from app.transcriber import Transcriber, TranscriptionError
from app.cleaner import Cleaner, CleaningError
from app.injector import Injector
from app.history import History

LOG_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.handlers.RotatingFileHandler(
            os.path.join(LOG_DIR, "whispr.log"),
            maxBytes=500_000,
            backupCount=2,
            encoding="utf-8",
        ),
    ],
)
log = logging.getLogger("wisprlocal")


def main():
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "sk-twoj-klucz-tutaj":
        log.error("Brak klucza OPENAI_API_KEY w .env")
        return

    sample_rate = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
    whisper_model = os.getenv("WHISPER_MODEL", "whisper-1")
    gpt_model = os.getenv("GPT_MODEL", "gpt-4o-mini")
    max_history = int(os.getenv("MAX_HISTORY", "10"))

    app = WisprMenuBar()
    recorder = Recorder(sample_rate=sample_rate)
    transcriber = Transcriber(api_key=api_key, model=whisper_model)
    cleaner = Cleaner(api_key=api_key, model=gpt_model)
    injector = Injector()
    history = History(max_entries=max_history)

    app.update_history(history.get_recent())

    processing_lock = threading.Lock()
    lock_held = threading.Event()

    def on_hotkey_press():
        if not processing_lock.acquire(blocking=False):
            log.info("Przetwarzanie w toku, ignoruję nowe nagranie")
            return
        lock_held.set()
        try:
            injector.save_active_app()
            log.info("Nagrywanie rozpoczęte")
            app.set_state("RECORDING")
            recorder.start()
        except Exception as e:
            lock_held.clear()
            processing_lock.release()
            log.error(f"Błąd rozpoczęcia nagrywania: {e}")
            app.set_state("ERROR", "Brak dostępu do mikrofonu. Sprawdź ustawienia prywatności")
            _reset_to_idle(app)

    def on_hotkey_release():
        if not lock_held.is_set():
            return
        log.info("Nagrywanie zatrzymane, przetwarzam...")
        app.set_state("PROCESSING")

        def process():
            try:
                audio_path, duration = recorder.stop()

                if audio_path is None:
                    log.info("Nagranie za krótkie (<0.5s), ignoruję")
                    app.set_state("IDLE")
                    return

                log.info(f"Audio zapisane ({duration}s), transkrybuję...")
                raw_text = transcriber.transcribe(audio_path)

                if not raw_text.strip():
                    log.info("Pusta transkrypcja, ignoruję")
                    app.set_state("IDLE")
                    return

                log.info(f"Surowy tekst: {raw_text[:80]}...")
                cleaned_text = cleaner.clean(raw_text)

                if not cleaned_text.strip():
                    log.info("Pusty tekst po czyszczeniu, ignoruję")
                    app.set_state("IDLE")
                    return

                log.info(f"Poczyszczony tekst: {cleaned_text[:80]}...")

                injector.inject(cleaned_text)

                history.add(raw_text, cleaned_text, duration, whisper_model)
                app.update_history(history.get_recent())

                log.info("Dyktowanie zakończone pomyślnie")
                app.set_state("IDLE")

            except TranscriptionError as e:
                log.error(f"Błąd transkrypcji: {e}")
                app.set_state("ERROR", str(e))
                _reset_to_idle(app)
            except CleaningError as e:
                log.error(f"Błąd czyszczenia: {e}")
                app.set_state("ERROR", str(e))
                _reset_to_idle(app)
            except Exception as e:
                log.error(f"Nieoczekiwany błąd: {e}")
                app.set_state("ERROR", f"Nieoczekiwany błąd: {str(e)[:50]}")
                _reset_to_idle(app)
            finally:
                lock_held.clear()
                processing_lock.release()

        thread = threading.Thread(target=process, daemon=True)
        thread.start()

    hotkey = HotkeyListener(
        on_press_callback=on_hotkey_press,
        on_release_callback=on_hotkey_release,
    )
    hotkey.start()
    log.info("WisprLocal uruchomiony. Skrót: ⌥+spacja (przytrzymaj i mów)")

    app.run()


def _reset_to_idle(app, delay=5):
    def reset():
        import time
        time.sleep(delay)
        app.set_state("IDLE")
    threading.Thread(target=reset, daemon=True).start()


if __name__ == "__main__":
    main()
