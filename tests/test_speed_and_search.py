# -*- coding: utf-8 -*-
"""Version 2.2: faster big notes (RTF, line table, match index) and the new search options."""
import os
import sys
import tempfile
import time
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

from notebooklibrary import rtf, textutil  # noqa: E402
from notebooklibrary import search_tools as S  # noqa: E402
from notebooklibrary.storage import Storage, TextCache  # noqa: E402

LINE = "ಕನ್ನಡ ಪಠ್ಯ ಇಲ್ಲಿ ಮತ್ತು English words {0} हिन्दी पाठ\n"


class RtfSpeedTests(unittest.TestCase):
    def test_big_rtf_round_trip_is_exact_and_quick(self):
        text = "".join(LINE.format(i) for i in range(40000)) + "tab\there {braces} back\\slash 😀"
        t0 = time.time()
        data = rtf.text_to_rtf(text)
        back = rtf.rtf_to_text(data)
        self.assertEqual(back, text)
        self.assertLess(time.time() - t0, 15)

    def test_writer_output_unchanged(self):
        # the same bytes as before the speed-up (letter by letter)
        self.assertEqual(rtf.text_to_rtf("a\nಕ\t{x}\\", size=12).split(b"fs24 ", 1)[1],
                         b"a\\par\r\n\\u3221?\\tab \\{x\\}\\\\\\par\r\n}\r\n")

    def test_reader_mixed_runs(self):
        cases = {
            b"{\\rtf1 \\u3221?\\u3240?x\\par y}": "ಕನx\ny",
            b"{\\rtf1 \\u3221 ?a}": "ಕa",
            b"{\\rtf1 \\u3221 xa}": "ಕa",                 # the space ends the word, x is the fallback
            b"{\\rtf1 \\uc0 \\u3221 a}": "ಕa",
            b"{\\rtf1 {\\*\\foo \\u3221?}b}": "b",          # an unknown optional group stays hidden
            b"{\\rtf1 \\u-3221?}": "",
            b"{\\rtf1 a\\tab b\\line c\\pard d}": "a\tb\ncd",
            b"{\\rtf1 \\'e9\\u3221?}": "éಕ",
        }
        for data, want in cases.items():
            self.assertEqual(rtf.rtf_to_text(data), want, data)


class LineTableTests(unittest.TestCase):
    def test_line_start_and_line_of(self):
        text = "a\nbb\n\nccc"
        pm = textutil.PosMap(text)
        for n in range(0, 7):
            self.assertEqual(pm.line_start(n), textutil.index_of_line(text, n))
        for i in range(len(text) + 1):
            self.assertEqual(pm.line_of(i), textutil.line_col(text, i)[0])
        self.assertEqual(pm.line_count(), 4)


class MatchIndexTests(unittest.TestCase):
    def setUp(self):
        self.text = "a cat. the cat\ncatalog cat"
        self.p = S.build_pattern("cat", whole_word=True)
        self.idx = S.MatchIndex(self.text, self.p)

    def test_same_as_find_next_and_prev(self):
        for pos in range(len(self.text) + 1):
            m, wrapped = S.find_next(self.text, self.p, pos)
            i, w2 = self.idx.next_after(pos)
            self.assertEqual(self.idx.span(i), m.span(), pos)
            self.assertEqual(w2, wrapped, pos)
            m, wrapped = S.find_prev(self.text, self.p, pos)
            i, w2 = self.idx.prev_before(pos)
            self.assertEqual(self.idx.span(i), m.span(), pos)
            self.assertEqual(w2, wrapped, pos)

    def test_numbers_count_and_hits(self):
        self.assertEqual(len(self.idx), 3)
        self.assertEqual(self.idx.number(2), 3)
        self.assertEqual([h.line for h in self.idx.hits()], [1, 1, 2])
        empty = S.MatchIndex("dog", self.p)
        self.assertEqual(empty.next_after(0), (None, False))
        self.assertEqual(empty.prev_before(3), (None, False))

    def test_limit_marks_incomplete(self):
        idx = S.MatchIndex("x" * 50, S.build_pattern("x"), limit=10)
        self.assertEqual(len(idx), 10)
        self.assertFalse(idx.complete)

    def test_big_text_is_quick(self):
        text = "".join(LINE.format(i) for i in range(100000))
        t0 = time.time()
        idx = S.MatchIndex(text, S.build_pattern("English", whole_word=True))
        self.assertEqual(len(idx), 100000)
        for k in range(1000):
            idx.next_after(k * 5000)
        self.assertLess(time.time() - t0, 10)


class SearchOptionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.st = Storage(self.tmp.name)
        self.st.ensure_root()
        self.st.create_notebook("A")
        self.st.create_notebook("B")
        self.st.create_note("A", "one", "ಮನೆ ಕಟ್ಟಿದೆ\nಮನೆಯಲ್ಲಿ\nಮನೆ")
        self.st.create_note("B", "two", "Cat cat CAT\ncatalog")
        self.st.create_note("B", "rtf note", "ಮನೆ in RTF", fmt="rtf")

    def tearDown(self):
        self.tmp.cleanup()

    def test_counts_and_first_line(self):
        hits = {r.title: r for r in self.st.search("cat")}
        self.assertEqual(hits["two"].count, 4)
        self.assertEqual(hits["two"].line, 1)

    def test_case_word_regex_and_notebook(self):
        self.assertEqual(self.st.search("cat", case=True)[0].count, 2)
        self.assertEqual(self.st.search("cat", word=True)[0].count, 3)
        hits = {r.title: r.count for r in self.st.search("ಮನೆ", word=True)}
        self.assertEqual(hits, {"one": 2, "rtf note": 1})   # ಮನೆಯಲ್ಲಿ is another word
        self.assertEqual([r.title for r in self.st.search("ಮನೆ", notebook="A")], ["one"])
        self.assertEqual(self.st.search(r"^cat", regex=True)[0].count, 2)   # each line start
        self.assertEqual(self.st.search(r"^cat", regex=True, case=True)[0].count, 1)
        with self.assertRaises(S.PatternError):
            self.st.search("(", regex=True)

    def test_titles_only(self):
        self.assertEqual([r.title for r in self.st.search("rtf", where="titles")], ["rtf note"])
        self.assertEqual(self.st.search("rtf", where="titles")[0].count, 0)

    def test_cache_sees_changes(self):
        self.assertEqual(len(self.st.search("zebra")), 0)
        self.st.write_note("B", "two", "zebra")
        self.assertEqual(len(self.st.search("zebra")), 1)
        stats = self.st.note_stats("B", "two")
        self.assertEqual(stats["words"], 1)
        self.st.write_note("B", "two", "zebra and lion")
        self.assertEqual(self.st.note_stats("B", "two")["words"], 3)


class TextCacheTests(unittest.TestCase):
    def test_limit(self):
        tmp = tempfile.TemporaryDirectory()
        try:
            cache = TextCache(limit=100)
            paths = []
            for i in range(5):
                p = os.path.join(tmp.name, "n%d.txt" % i)
                with open(p, "w", encoding="utf-8") as f:
                    f.write("x" * 20)
                paths.append(p)
                cache.get(p)
            self.assertLessEqual(cache._chars, 100)
            big = os.path.join(tmp.name, "big.txt")
            with open(big, "w", encoding="utf-8") as f:
                f.write("y" * 90)
            self.assertEqual(cache.get(big)[0], "y" * 90)   # read, but too big to keep
            self.assertNotIn(big, cache._items)
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
