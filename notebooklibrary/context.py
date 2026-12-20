# -*- coding: utf-8 -*-
"""Shared objects used by all windows."""
import os
from datetime import datetime

from . import i18n
from .config import Settings, settings_dir, default_data_dir
from .sounds import SoundPlayer
from .speech import Speaker
from .storage import Storage

DATE_FORMATS = {"iso": "%Y-%m-%d", "dmy": "%d-%m-%Y", "long": "%d %b %Y"}


class AppContext:
    def __init__(self):
        self.settings = Settings()
        self.editors = {}          # (notebook, title) -> the open note window
        self.closed_notes = []        # (notebook, title) of notes closed lately, newest last
        i18n.set_language(self.settings["language"])
        self.speaker = Speaker()
        self.sounds = SoundPlayer(self.settings)
        self.storage = self._make_storage(self.settings["data_dir"])
        try:
            self.storage.ensure_root()
        except OSError:
            fallback = os.path.join(settings_dir(), "Notes")
            self.settings["data_dir"] = fallback
            self.storage = self._make_storage(fallback)
            self.storage.ensure_root()
        self.settings.save()

    def _make_storage(self, path):
        return Storage(path, self.settings["note_format"])

    def set_note_format(self, fmt):
        """'txt' or 'rtf': the kind of file new notes are saved as."""
        self.settings["note_format"] = fmt
        self.storage.note_format = fmt

    # ----- open notes -----
    def open_editor(self, nb, title):
        """The window of a note that is open, or None."""
        ed = self.editors.get((nb, title))
        if ed is None:
            for (n, t), win in self.editors.items():
                if n.casefold() == nb.casefold() and t.casefold() == title.casefold():
                    return win
        return ed

    def notebook_has_open_notes(self, nb):
        return any(n.casefold() == nb.casefold() for (n, _t) in self.editors)

    # ----- output -----
    def say(self, text, interrupt=True):
        if self.settings["speak"]:
            self.speaker.speak(text, interrupt)

    def play(self, key):
        self.sounds.play(key)

    # ----- data folder -----
    def set_data_dir(self, path):
        """Switch to another notes folder. Raises OSError if it cannot be used."""
        store = self._make_storage(path)
        store.ensure_root()
        self.storage = store
        self.settings["data_dir"] = path

    def reset_data_dir(self):
        self.set_data_dir(default_data_dir())

    # ----- dates -----
    def date_str(self, when=None):
        when = when or datetime.now()
        fmt = DATE_FORMATS.get(self.settings["date_format"], DATE_FORMATS["iso"])
        return when.strftime(fmt)

    def time_str(self, when=None):
        when = when or datetime.now()
        return when.strftime("%H:%M" if self.settings["time_24h"] else "%I:%M %p")

    def datetime_str(self, when=None):
        when = when or datetime.now()
        return "%s %s" % (self.date_str(when), self.time_str(when))

    def stamp_str(self, timestamp):
        return self.datetime_str(datetime.fromtimestamp(timestamp))

    def today_title(self):
        return self.date_str()
