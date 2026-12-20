# -*- coding: utf-8 -*-
"""Paths and settings. No GUI code here."""
import copy
import json
import os

APP_NAME = "Notebook Library"
APP_VERSION = "2.5.0"
OLD_APP_FOLDERS = ("NoteKosha", "NoteDiary")   # names used before; their notes and settings are picked up

SOUND_KEYS = [
    "create", "delete", "open_note", "save", "autosave",
    "browse_note", "browse_notebook", "search_found", "search_none",
    "wrap", "bookmark", "loaded", "error",
]

SUPPORTED_LANGUAGES = ("en", "hi", "kn")


def resource_path(*parts):
    """Works both from source and from a PyInstaller build."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "resources", *parts)


def documents_dir():
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        # 5 = CSIDL_PERSONAL (My Documents)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
            return buf.value
    except Exception:
        pass
    return os.path.join(os.path.expanduser("~"), "Documents")


def _appdata():
    return os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")


def settings_dir():
    return os.path.join(_appdata(), "NotebookLibrary")


def old_settings_paths():
    return [os.path.join(_appdata(), name, "settings.json") for name in OLD_APP_FOLDERS]


def default_data_dir():
    """Documents\\NotebookLibrary. If only an older folder (NoteKosha, NoteDiary) exists,
    keep using it so nobody has to move their notes by hand."""
    new = os.path.join(documents_dir(), "NotebookLibrary")
    if not os.path.isdir(new):
        for name in OLD_APP_FOLDERS:
            old = os.path.join(documents_dir(), name)
            if os.path.isdir(old):
                return old
    return new


def detect_language():
    """Pick Kannada or Hindi if Windows is set to it, otherwise English."""
    try:
        import ctypes
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        if lang_id == 0x4B:
            return "kn"
        if lang_id == 0x39:
            return "hi"
    except Exception:
        pass
    return "en"


def default_settings():
    return {
        "language": detect_language(),
        "data_dir": default_data_dir(),
        "daily_notebook": "Daily Notes",
        "date_format": "iso",          # iso | dmy | long
        "time_24h": False,
        "open_today_on_start": False,
        "global_hotkey": True,
        "sort_notes": "name",          # name | newest
        "note_format": "txt",          # txt | rtf : the kind of file new notes are saved as
        "confirm_delete": True,
        "cursor_at_end": True,
        "remember_position": True,
        "quick_timestamp": True,
        "autosave_minutes": 0,
        "font_size": 12,
        "open_reading_mode": False,     # open notes read-only so nothing is typed by accident
        "note_windows": False,          # True: every note in a window of its own (before 2.5);
                                        # False: notes are tabs in the main window
        "speak": True,
        "sounds": True,
        "sound_volume": 60,             # 10..100, percent of the file's own level
        "sounds_enabled": {key: True for key in SOUND_KEYS},
        "search_history": [],           # main-window searches, newest first
    }


class Settings:
    def __init__(self, path=None):
        self._allow_legacy = path is None
        self.path = path or os.path.join(settings_dir(), "settings.json")
        self.data = default_settings()
        self.load()

    def load(self):
        stored = None
        candidates = [self.path]
        if self._allow_legacy:
            candidates.extend(old_settings_paths())   # settings from before the rename
        for candidate in candidates:
            try:
                with open(candidate, "r", encoding="utf-8") as f:
                    stored = json.load(f)
                break
            except (OSError, ValueError):
                continue
        if stored is None:
            return
        if not isinstance(stored, dict):
            return
        defaults = default_settings()
        for key, default in defaults.items():
            if key not in stored:
                continue
            value = stored[key]
            if isinstance(default, bool):
                ok = isinstance(value, bool)
            elif isinstance(default, int):
                ok = isinstance(value, int) and not isinstance(value, bool)
            elif isinstance(default, dict):
                ok = isinstance(value, dict)
                if ok:
                    merged = copy.deepcopy(default)
                    merged.update({k: bool(v) for k, v in value.items() if k in default})
                    value = merged
            else:
                ok = isinstance(value, type(default))
            if ok:
                self.data[key] = value
        if self.data["language"] not in SUPPORTED_LANGUAGES:
            self.data["language"] = "en"
        if self.data["note_format"] not in ("txt", "rtf"):
            self.data["note_format"] = "txt"
        if self.data["sort_notes"] not in ("name", "newest"):
            self.data["sort_notes"] = "name"
        if self.data["date_format"] not in ("iso", "dmy", "long"):
            self.data["date_format"] = "iso"
        self.data["search_history"] = [h.strip() for h in self.data["search_history"]
                                       if isinstance(h, str) and h.strip()][:25]
        self.data["font_size"] = max(8, min(48, self.data["font_size"]))
        self.data["autosave_minutes"] = max(0, min(60, self.data["autosave_minutes"]))
        self.data["sound_volume"] = max(10, min(100, self.data["sound_volume"]))

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value
