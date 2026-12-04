# -*- coding: utf-8 -*-
"""Short sound effects for events, with a volume setting.

wx.adv.Sound has no volume control, so for any volume below 100 % a quieter copy of
the file is written once into the settings folder and played from there.
"""
import array
import os
import time
import wave

from .config import resource_path, settings_dir

# Very fast browsing (holding an arrow key) should not make a machine-gun of ticks.
MIN_GAP = {"browse_note": 0.05, "browse_notebook": 0.05}


def scale_wav(src, dst, percent):
    """Write a copy of a 16-bit wav file at `percent` of its volume. Returns True on success."""
    try:
        with wave.open(src, "rb") as r:
            params = r.getparams()
            if params.sampwidth != 2:
                return False
            frames = r.readframes(params.nframes)
        samples = array.array("h")
        samples.frombytes(frames)
        factor = percent / 100.0
        scaled = array.array("h", (int(v * factor) for v in samples))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with wave.open(dst, "wb") as w:
            w.setparams(params)
            w.writeframes(scaled.tobytes())
        return True
    except (OSError, wave.Error, EOFError):
        return False


class SoundPlayer:
    def __init__(self, settings):
        self.settings = settings
        self._cache = {}
        self._last = {}

    def _path_for(self, key):
        original = resource_path("sounds", key + ".wav")
        if not os.path.exists(original):
            return None
        percent = int(self.settings["sound_volume"])
        if percent >= 100:
            return original
        copy = os.path.join(settings_dir(), "sound-cache", str(percent), key + ".wav")
        if os.path.exists(copy) or scale_wav(original, copy, percent):
            return copy
        return original

    def play(self, key, force=False):
        if not force:
            if not self.settings["sounds"]:
                return
            if not self.settings["sounds_enabled"].get(key, True):
                return
        gap = MIN_GAP.get(key)
        now = time.monotonic()
        if gap and now - self._last.get(key, 0) < gap:
            return
        self._last[key] = now
        try:
            import wx.adv
            cache_key = (key, int(self.settings["sound_volume"]))
            sound = self._cache.get(cache_key)
            if sound is None:
                path = self._path_for(key)
                if path is None:
                    return
                sound = wx.adv.Sound(path)
                if not sound.IsOk():
                    return
                self._cache[cache_key] = sound
            sound.Play(wx.adv.SOUND_ASYNC)
        except Exception:
            pass
