import rumps


class WisprMenuBar(rumps.App):
    ICON_IDLE = "🎤"
    ICON_RECORDING = "🔴"
    ICON_PROCESSING = "⏳"
    ICON_ERROR = "⚠️"

    def __init__(self):
        super().__init__("WisprLocal", title=self.ICON_IDLE)
        self.state = "IDLE"
        self._history_items = []
        self._error_message = None

    def set_state(self, state, error_message=None):
        self.state = state
        if state == "IDLE":
            self.title = self.ICON_IDLE
            self._error_message = None
        elif state == "RECORDING":
            self.title = self.ICON_RECORDING
        elif state == "PROCESSING":
            self.title = self.ICON_PROCESSING
        elif state == "ERROR":
            self.title = self.ICON_ERROR
            self._error_message = error_message

    def update_history(self, history_entries):
        self._history_items = history_entries
        self._rebuild_menu()

    def _rebuild_menu(self):
        self.menu.clear()

        if self._error_message:
            self.menu.add(rumps.MenuItem(f"Błąd: {self._error_message}"))
            self.menu.add(rumps.separator)

        if self._history_items:
            self.menu.add(rumps.MenuItem("Ostatnie dyktowania:"))
            self.menu.add(rumps.separator)
            for entry in self._history_items:
                text = entry["cleaned_text"]
                label = text[:50] + "..." if len(text) > 50 else text
                item = rumps.MenuItem(label, callback=self._copy_history_item)
                item.representedObject = text
                self.menu.add(item)
            self.menu.add(rumps.separator)

        self.menu.add(rumps.MenuItem("Zamknij", callback=self._quit))

    def _copy_history_item(self, sender):
        import pyperclip
        pyperclip.copy(sender.representedObject)

    def _quit(self, _):
        rumps.quit_application()
