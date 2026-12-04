# -*- coding: utf-8 -*-
"""RTF files inside the notes folder are notes too."""
import os
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notebooklibrary import search_tools as S
from notebooklibrary.rtf import RTF_GENERATOR, rtf_to_text, text_to_rtf
from notebooklibrary.storage import Storage, StorageError

KANNADA = "ನಮಸ್ಕಾರ"
WORDPAD = (b"{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fnil\\fcharset0 Calibri;}}\r\n"
           b"\\viewkind4\\uc1\\pard\\b Bold\\b0  line\\par\r\n\\u3240?\\u3246?\\par\r\n}")


class RoundTripTest(unittest.TestCase):
    def test_round_trip(self):
        for text in ["", "a", "a\n", "a\n\n", "  x  \n\ty", KANNADA + "\n{x}\\y",
                     "emoji \U0001F600 ok", "नमस्ते"]:
            self.assertEqual(rtf_to_text(text_to_rtf(text)), text, repr(text))

    def test_generator_mark(self):
        self.assertIn(RTF_GENERATOR, text_to_rtf("x"))


class RtfNotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.st = Storage(os.path.join(self.tmp.name, "notes"))
        self.st.ensure_root()
        self.st.create_notebook("Book")
        self.folder = os.path.join(self.st.root, "Book")

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, data):
        with open(os.path.join(self.folder, name), "wb") as f:
            f.write(data)

    def test_listed_and_read(self):
        self.put("Letter.rtf", WORDPAD)
        titles = [n.title for n in self.st.list_notes("Book")]
        self.assertEqual(titles, ["Letter"])
        self.assertEqual(self.st.read_note("Book", "Letter"), "Bold line\nನಮ")
        self.assertEqual(self.st.note_format_of("Book", "Letter"), "rtf")
        self.assertTrue(self.st.is_foreign_rtf("Book", "Letter"))
        self.assertEqual(self.st.note_stats("Book", "Letter")["format"], "rtf")

    def test_save_keeps_rtf(self):
        self.put("Letter.rtf", WORDPAD)
        self.st.write_note("Book", "Letter", KANNADA)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "Letter.txt")))
        self.assertEqual(self.st.read_note("Book", "Letter"), KANNADA)
        self.assertFalse(self.st.is_foreign_rtf("Book", "Letter"))

    def test_default_txt_and_rtf_setting(self):
        self.st.create_note("Book", "Plain", "x")
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "Plain.txt")))
        self.st.note_format = "rtf"
        self.st.create_note("Book", "Rich", KANNADA)
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "Rich.rtf")))
        self.assertEqual(self.st.read_note("Book", "Rich"), KANNADA)
        # an existing .txt note stays .txt when saved with the RTF setting on
        self.st.write_note("Book", "Plain", "y")
        self.assertEqual(sorted(os.listdir(self.folder)), ["Plain.txt", "Rich.rtf"])

    def test_no_duplicate_title_across_kinds(self):
        self.st.create_note("Book", "Same")
        self.st.note_format = "rtf"
        with self.assertRaises(StorageError):
            self.st.create_note("Book", "Same")

    def test_both_kinds_with_same_name(self):
        self.put("Plan.txt", b"text one")
        self.put("Plan.rtf", WORDPAD)
        titles = sorted(n.title for n in self.st.list_notes("Book"))
        self.assertEqual(titles, ["Plan", "Plan.rtf"])
        self.assertEqual(self.st.read_note("Book", "Plan"), "text one")
        self.assertEqual(self.st.read_note("Book", "Plan.rtf"), "Bold line\nನಮ")

    def test_rename_move_delete_restore_keep_kind(self):
        self.put("A.rtf", WORDPAD)
        self.assertEqual(self.st.rename_note("Book", "A", "B"), "B")
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "B.rtf")))
        self.st.create_notebook("Other")
        self.assertEqual(self.st.move_note("Book", "B", "Other"), "B")
        self.assertTrue(os.path.isfile(os.path.join(self.st.root, "Other", "B.rtf")))
        self.st.delete_note("Other", "B")
        self.assertEqual(self.st.list_notes("Other"), [])
        item = self.st.list_trash()[0]
        self.assertEqual(self.st.restore_trash(item.id), ("Other", "B"))
        self.assertTrue(os.path.isfile(os.path.join(self.st.root, "Other", "B.rtf")))

    def test_rename_to_existing_other_kind_refused(self):
        self.put("A.rtf", WORDPAD)
        self.st.create_note("Book", "B")
        with self.assertRaises(StorageError):
            self.st.rename_note("Book", "A", "B")

    def test_search_finds_text_in_rtf(self):
        self.put("Letter.rtf", WORDPAD)
        hits = self.st.search("bold")
        self.assertEqual([(h.title, h.in_text) for h in hits], [("Letter", True)])

    def test_backup_keeps_rtf(self):
        self.put("Letter.rtf", WORDPAD)
        self.st.create_note("Book", "Plain", KANNADA)
        dest = os.path.join(self.tmp.name, "b.nbl")
        self.assertEqual(self.st.export_archive(dest), (1, 2))
        with zipfile.ZipFile(dest) as z:
            self.assertEqual(sorted(z.namelist()), ["Book/", "Book/Letter.rtf", "Book/Plain.txt"])
        other = Storage(os.path.join(self.tmp.name, "other"))
        other.ensure_root()
        res = other.import_archive(dest)
        self.assertEqual(res["notes"], 2)
        with open(os.path.join(other.root, "Book", "Letter.rtf"), "rb") as f:
            self.assertEqual(f.read(), WORDPAD)
        self.assertEqual(other.read_note("Book", "Plain"), KANNADA)

    def test_add_rtf_file(self):
        src = os.path.join(self.tmp.name, "in.rtf")
        with open(src, "wb") as f:
            f.write(WORDPAD)
        self.assertEqual(self.st.add_rtf_file("Book", "Imported", src), "Imported")
        self.assertEqual(self.st.read_note("Book", "Imported"), "Bold line\nನಮ")
        bad = os.path.join(self.tmp.name, "bad.rtf")
        with open(bad, "wb") as f:
            f.write(b"not rtf")
        from notebooklibrary.rtf import RtfError
        with self.assertRaises(RtfError):
            self.st.add_rtf_file("Book", "Bad", bad)

    def test_plain_text_named_rtf(self):
        self.put("Odd.rtf", "just text ಅ".encode("utf-8"))
        self.assertEqual(self.st.read_note("Book", "Odd"), "just text ಅ")

    def test_quick_note_into_rtf(self):
        self.st.note_format = "rtf"
        self.st.append_to_note("Book", "Day", "one")
        self.st.append_to_note("Book", "Day", "two")
        self.assertEqual(self.st.read_note("Book", "Day"), "one\ntwo\n")


class EncodingTest(unittest.TestCase):
    def test_damaged_utf8_stays_utf8(self):
        from notebooklibrary.storage import _decode
        data = (KANNADA * 50).encode("utf-8") + b"\xff"
        self.assertTrue(_decode(data).startswith(KANNADA))

    def test_utf16(self):
        from notebooklibrary.storage import _decode
        self.assertEqual(_decode("﻿ab".encode("utf-16-le")), "ab")

    def test_ansi(self):
        from notebooklibrary.storage import _decode
        self.assertEqual(_decode(b"caf\xe9"), "café")


class FindPrevTest(unittest.TestCase):
    def test_whole_word_backwards_not_half_word(self):
        word = "ರಾಮ"           # ರಾಮ
        text = word + " " + word + "ನ"     # "ರಾಮ ರಾಮನ"
        p = S.build_pattern(word, whole_word=True)
        # caret in the middle of the second word, right after ರಾಮ
        m, wrapped = S.find_prev(text, p, len(text) - 1)
        self.assertEqual((m.start(), wrapped), (0, False))


if __name__ == "__main__":
    unittest.main()
