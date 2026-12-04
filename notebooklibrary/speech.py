# -*- coding: utf-8 -*-
"""Speak messages through the user's screen reader (NVDA, JAWS ...).

Uses accessible_output2 if it is installed. If no screen reader is running,
it falls back to the Windows SAPI voice. If neither works, it stays silent.
"""


class Speaker:
    def __init__(self):
        self._auto = None
        self._sapi = None
        try:
            from accessible_output2.outputs.auto import Auto
            self._auto = Auto()
        except Exception:
            self._auto = None

    def _get_sapi(self):
        if self._sapi is None:
            try:
                import win32com.client
                self._sapi = win32com.client.Dispatch("SAPI.SpVoice")
            except Exception:
                self._sapi = False
        return self._sapi

    def speak(self, text, interrupt=True):
        if not text:
            return
        if self._auto is not None:
            try:
                if self._auto.get_first_available_output() is not None:
                    self._auto.speak(text, interrupt=interrupt)
                    try:
                        self._auto.braille(text)
                    except Exception:
                        pass
                    return
            except Exception:
                pass
        sapi = self._get_sapi()
        if sapi:
            try:
                # 1 = speak asynchronously, 2 = stop what is being said first
                sapi.Speak(text, 1 | (2 if interrupt else 0))
            except Exception:
                pass

    def stop(self):
        if self._auto is not None:
            try:
                self._auto.silence()
            except Exception:
                pass
