# -*- coding: utf-8 -*-
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from notebooklibrary.storage import Storage, StorageError, clean_name, unique_name  # noqa: E402


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.st = Storage(os.path.join(self.tmp.name, "notes"))
        self.st.ensure_root()

    def tearDown(self):
        self.tmp.cleanup()

    def test_names(self):
        for bad in ["", "  ", "a/b", "a:b", "con", "NUL.txt", ".hidden", "x.", "q?"]:
            with self.assertRaises(StorageError, msg=bad):
                clean_name(bad)
        self.assertEqual(clean_name("  ಕನ್ನಡ ಟಿಪ್ಪಣಿ "), "ಕನ್ನಡ ಟಿಪ್ಪಣಿ")
        self.assertEqual(clean_name("हिंदी नोट"), "हिंदी नोट")

    def test_unique(self):
        self.assertEqual(unique_name("a", lambda n: n in ("a", "a (2)")), "a (3)")

    def test_notes_roundtrip_unicode(self):
        self.st.create_notebook("ಡೈರಿ")
        self.st.create_note("ಡೈರಿ", "आज", "ನಮಸ್ಕಾರ\nहेलो")
        self.assertEqual(self.st.read_note("ಡೈರಿ", "आज"), "ನಮಸ್ಕಾರ\nहेलो")
        self.assertEqual([n.title for n in self.st.list_notes("ಡೈರಿ")], ["आज"])
        with self.assertRaises(StorageError):
            self.st.create_note("ಡೈರಿ", "आज")
        with self.assertRaises(StorageError):
            self.st.create_note("none", "x")

    def test_append_rename_move(self):
        self.st.create_notebook("A")
        self.st.create_notebook("B")
        self.st.append_to_note("A", "n", "one")
        self.st.append_to_note("A", "n", "two")
        self.assertEqual(self.st.read_note("A", "n"), "one\ntwo\n")
        self.st.rename_note("A", "n", "m")
        self.st.create_note("B", "m", "x")
        final = self.st.move_note("A", "m", "B")
        self.assertEqual(final, "m (2)")
        self.st.rename_notebook("B", "C")
        self.assertEqual(self.st.list_notebooks(), ["A", "C"])

    def test_positions_follow_renames(self):
        self.st.create_notebook("A")
        self.st.create_notebook("B")
        self.st.create_note("A", "n", "hello world")
        self.assertIsNone(self.st.get_position("A", "n"))
        self.st.set_position("A", "n", 7)
        self.assertEqual(self.st.get_position("A", "n"), 7)
        self.st.rename_note("A", "n", "m")
        self.assertEqual(self.st.get_position("A", "m"), 7)
        self.st.move_note("A", "m", "B")
        self.assertEqual(self.st.get_position("B", "m"), 7)
        self.st.rename_notebook("B", "C")
        self.assertEqual(self.st.get_position("C", "m"), 7)
        self.assertEqual(self.st.list_notebooks(), ["A", "C"])

    def test_trash_restore(self):
        self.st.create_notebook("A")
        self.st.create_note("A", "n", "hello")
        self.st.delete_note("A", "n")
        self.assertEqual(self.st.list_notes("A"), [])
        self.st.create_note("A", "n", "new one")
        items = self.st.list_trash()
        self.assertEqual(len(items), 1)
        self.assertEqual(self.st.restore_trash(items[0].id), ("A", "n (2)"))
        self.assertEqual(self.st.read_note("A", "n (2)"), "hello")
        self.st.delete_notebook("A")
        self.assertEqual(self.st.list_notebooks(), [])
        self.st.restore_trash(self.st.list_trash()[0].id)
        self.assertEqual(self.st.list_notebooks(), ["A"])
        self.st.delete_notebook("A")
        self.st.empty_trash()
        self.assertEqual(self.st.list_trash(), [])
        with self.assertRaises(StorageError):
            self.st.restore_trash("../x")

    def test_search(self):
        self.st.create_notebook("A")
        self.st.create_note("A", "Shopping", "milk\nBread and eggs\n")
        self.st.create_note("A", "Bread plan", "none")
        both = self.st.search("bread")
        self.assertEqual(len(both), 2)
        text_only = self.st.search("bread", "text")
        self.assertEqual(len(text_only), 1)
        self.assertEqual(text_only[0].line, 2)
        self.assertEqual(self.st.search("zzz"), [])
        self.assertEqual(len(self.st.search("bread", "titles")), 1)

    def test_export_import(self):
        self.st.create_notebook("A")
        self.st.create_notebook("Empty")
        self.st.create_note("A", "n", "ಹಲೋ")
        dest = os.path.join(self.tmp.name, "b.nbl")
        self.assertEqual(self.st.export_archive(dest), (2, 1))
        other = Storage(os.path.join(self.tmp.name, "other"))
        other.ensure_root()
        res = other.import_archive(dest)
        self.assertEqual((res["notebooks"], res["notes"]), (2, 1))
        self.assertEqual(other.read_note("A", "n"), "ಹಲೋ")
        res = other.import_archive(dest, "skip")
        self.assertEqual(res["skipped"], 1)
        res = other.import_archive(dest, "both")
        self.assertEqual(other.read_note("A", "n (2)"), "ಹಲೋ")
        res = other.import_archive(dest, "replace")
        self.assertEqual(len(other.list_trash()), 1)

    def test_import_old_addon_format_and_unsafe(self):
        path = os.path.join(self.tmp.name, "old.nbl")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("Diary/", "")
            z.writestr("Diary/Chapter one", "hello")
            z.writestr("../evil.txt", "x")
            z.writestr("Diary/sub/deep", "x")
            z.writestr("C:/x/y", "x")
        res = self.st.import_archive(path)
        self.assertEqual(self.st.read_note("Diary", "Chapter one"), "hello")
        self.assertGreaterEqual(res["ignored"], 3)
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, "evil.txt")))
        bad = os.path.join(self.tmp.name, "bad.nbl")
        with open(bad, "wb") as f:
            f.write(b"not a zip")
        with self.assertRaises(StorageError):
            self.st.import_archive(bad)


if __name__ == "__main__":
    unittest.main()
