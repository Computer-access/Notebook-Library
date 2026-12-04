# -*- coding: utf-8 -*-
import array
import os
import shutil
import sys
import tempfile
import time
import unittest
import wave

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

from notebooklibrary import config, textutil  # noqa: E402
from notebooklibrary import search_tools as S  # noqa: E402
from notebooklibrary.sounds import scale_wav  # noqa: E402
from notebooklibrary.storage import LARGE_NOTE_BYTES, Storage  # noqa: E402

SOUNDS = os.path.join(ROOT, "notebooklibrary", "resources", "sounds")


class StorageNewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.st = Storage(self.tmp.name)
        self.st.ensure_root()
        self.st.create_notebook("Daily")

    def tearDown(self):
        self.tmp.cleanup()

    def test_bookmarks_toggle_and_follow_rename(self):
        self.st.create_note("Daily", "2026-11-01", "a\nb\nc")
        self.assertTrue(self.st.toggle_bookmark("Daily", "2026-11-01", 3))
        self.assertTrue(self.st.toggle_bookmark("Daily", "2026-11-01", 1))
        self.assertEqual(self.st.get_bookmarks("Daily", "2026-11-01"), [1, 3])
        self.assertFalse(self.st.toggle_bookmark("Daily", "2026-11-01", 3))
        self.st.rename_note("Daily", "2026-11-01", "first")
        self.assertEqual(self.st.get_bookmarks("Daily", "first"), [1])
        self.assertEqual(self.st.get_bookmarks("Daily", "2026-11-01"), [])
        self.st.create_notebook("Other")
        self.st.move_note("Daily", "first", "Other")
        self.assertEqual(self.st.get_bookmarks("Other", "first"), [1])
        self.st.toggle_bookmark("Other", "first", 1)
        self.assertEqual(self.st.get_bookmarks("Other", "first"), [])

    def test_neighbour_note(self):
        for d in ("2026-11-01", "2026-11-02", "2026-11-03"):
            self.st.create_note("Daily", d)
        self.assertEqual(self.st.neighbour_note("Daily", "2026-11-02", -1), "2026-11-01")
        self.assertEqual(self.st.neighbour_note("Daily", "2026-11-02", 1), "2026-11-03")
        self.assertIsNone(self.st.neighbour_note("Daily", "2026-11-01", -1))
        self.assertIsNone(self.st.neighbour_note("Daily", "2026-11-03", 1))
        self.assertIsNone(self.st.neighbour_note("Daily", "missing", 1))

    def test_large_note_stats_do_not_read_the_file(self):
        small = self.st.create_note("Daily", "small", "one two three\nfour")
        stats = self.st.note_stats("Daily", small)
        self.assertFalse(stats["large"])
        self.assertEqual((stats["words"], stats["lines"]), (4, 2))
        self.st.create_note("Daily", "big", "word " * (LARGE_NOTE_BYTES // 4))
        stats = self.st.note_stats("Daily", "big")
        self.assertTrue(stats["large"])
        self.assertIsNone(stats["words"])
        self.assertGreater(self.st.note_size("Daily", "big"), LARGE_NOTE_BYTES)

    def test_big_file_round_trip_and_fast_helpers(self):
        line = "ಇದು ಒಂದು ಪರೀಕ್ಷಾ ಸಾಲು number %d\n"
        text = "".join(line % i for i in range(150000))        # about 6 MB of Kannada text
        self.st.create_note("Daily", "huge", text)
        t0 = time.time()
        back = self.st.read_note("Daily", "huge")
        self.assertEqual(back.replace("\r\n", "\n"), text)
        astral = textutil.has_astral(back)
        self.assertFalse(astral)
        for _ in range(200):                                    # many caret conversions
            textutil.to_u16(back, 3000000, astral)
            textutil.from_u16(back, 3000000, astral)
        chunks = textutil.split_chunks(back.replace("\r\n", "\n"), 120000)
        self.assertGreater(len(chunks), 30)
        hits = S.find_all(back, S.build_pattern("number 149999"))
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].line, 150000)
        self.assertLess(time.time() - t0, 20)

    def test_search_can_be_cancelled(self):
        for i in range(5):
            self.st.create_note("Daily", "n%d" % i, "hello")
        self.assertEqual(len(self.st.search("hello")), 5)
        self.assertEqual(self.st.search("hello", cancelled=lambda: True), [])


class SettingsTests(unittest.TestCase):
    def test_volume_is_clamped_and_new_sound_keys_exist(self):
        tmp = tempfile.TemporaryDirectory()
        try:
            path = os.path.join(tmp.name, "settings.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write('{"sound_volume": 500, "sounds_enabled": {"save": false}}')
            s = config.Settings(path)
            self.assertEqual(s["sound_volume"], 100)
            self.assertFalse(s["sounds_enabled"]["save"])
            for key in ("autosave", "wrap", "bookmark", "loaded", "error"):
                self.assertTrue(s["sounds_enabled"][key])
        finally:
            tmp.cleanup()


class SoundFileTests(unittest.TestCase):
    def read(self, key):
        with wave.open(os.path.join(SOUNDS, key + ".wav"), "rb") as w:
            self.assertEqual((w.getnchannels(), w.getsampwidth(), w.getframerate()), (1, 2, 44100))
            data = array.array("h")
            data.frombytes(w.readframes(w.getnframes()))
            return data, w.getnframes() / 44100.0

    def test_every_sound_exists_is_short_soft_and_click_free(self):
        for key in config.SOUND_KEYS:
            data, seconds = self.read(key)
            peak = max(abs(v) for v in data) / 32767.0
            self.assertLess(seconds, 0.6, key)
            self.assertLess(peak, 0.2, key)             # quieter than -14 dBFS
            self.assertLess(abs(data[0]), 400, key)     # starts near zero
            self.assertLess(abs(data[-1]), 400, key)    # ends near zero

    def test_browse_and_save_sounds_are_softer_than_create(self):
        peak = lambda k: max(abs(v) for v in self.read(k)[0])
        self.assertLess(peak("save"), peak("create"))
        self.assertLess(peak("autosave"), peak("save"))
        self.assertLess(peak("browse_note"), peak("open_note"))

    def test_scale_wav(self):
        tmp = tempfile.TemporaryDirectory()
        try:
            dst = os.path.join(tmp.name, "x", "save.wav")
            self.assertTrue(scale_wav(os.path.join(SOUNDS, "save.wav"), dst, 50))
            a = max(abs(v) for v in self.read("save")[0])
            with wave.open(dst, "rb") as w:
                b = array.array("h")
                b.frombytes(w.readframes(w.getnframes()))
            self.assertAlmostEqual(max(abs(v) for v in b) / a, 0.5, delta=0.02)
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
