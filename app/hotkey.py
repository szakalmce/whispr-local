import logging
from pynput import keyboard

log = logging.getLogger("wisprlocal")

# Prawy Command — hold to talk, bez wpisywania znaków
TRIGGER_KEY = keyboard.Key.cmd_r


class HotkeyListener:
    def __init__(self, on_press_callback, on_release_callback):
        self._on_press = on_press_callback
        self._on_release = on_release_callback
        self._active = False

    def start(self):
        listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release,
        )
        listener.daemon = True
        listener.start()
        log.info("Hotkey: przytrzymaj PRAWY CMD żeby nagrywać, puść żeby wysłać")

    def _on_key_press(self, key):
        if key == TRIGGER_KEY and not self._active:
            self._active = True
            self._on_press()

    def _on_key_release(self, key):
        if key == TRIGGER_KEY and self._active:
            self._active = False
            self._on_release()
