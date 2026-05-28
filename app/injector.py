import logging
import time
import pyperclip
from pynput.keyboard import Controller, Key
from AppKit import NSWorkspace, NSApplicationActivateIgnoringOtherApps

log = logging.getLogger("wisprlocal")


class Injector:
    def __init__(self):
        self._keyboard = Controller()
        self._target_app = None

    def save_active_app(self):
        self._target_app = NSWorkspace.sharedWorkspace().frontmostApplication()
        if self._target_app:
            log.info(f"Zapamiętano aktywną aplikację: {self._target_app.localizedName()}")

    def inject(self, text):
        if not text:
            return

        previous_clipboard = ""
        try:
            previous_clipboard = pyperclip.paste()
        except Exception:
            pass

        pyperclip.copy(text)
        log.info("Tekst skopiowany do schowka")

        # Przywróć fokus na aplikację docelową
        if self._target_app:
            log.info(f"Przywracam fokus na: {self._target_app.localizedName()}")
            self._target_app.activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
            time.sleep(0.5)

            # Sprawdź czy fokus wrócił
            current = NSWorkspace.sharedWorkspace().frontmostApplication()
            log.info(f"Aktualnie aktywna: {current.localizedName()}")

        # Wklej
        self._keyboard.press(Key.cmd)
        self._keyboard.press("v")
        self._keyboard.release("v")
        self._keyboard.release(Key.cmd)
        log.info("Wysłano Cmd+V")

        time.sleep(0.2)

        try:
            pyperclip.copy(previous_clipboard)
        except Exception:
            pass
