# -*- coding: utf-8 -*-
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from notebooklibrary import search_tools as S  # noqa: E402
from notebooklibrary import textutil  # noqa: E402

KN = "ನೋಟ್\u200cಕೋಶ ನೋಟ್ ಕೋಶದಲ್ಲಿ note Note notes"


class SearchTests(unittest.TestCase):
    def test_case(self):
        text = "note Note NOTE"
        self.assertEqual(S.count_matches(text, S.build_pattern("note")), 3)
        self.assertEqual(S.count_matches(text, S.build_pattern("note", match_case=True)), 1)

    def test_whole_word_english(self):
        hits = S.find_all("note notes denote note", S.build_pattern("note", whole_word=True))
        self.assertEqual([(h.start, h.end) for h in hits], [(0, 4), (18, 22)])

    def test_whole_word_kannada_does_not_cut_words(self):
        # "ಕೋಶ" appears inside two longer words, so it must not match as a whole word
        self.assertEqual(S.find_all(KN, S.build_pattern("ಕೋಶ", whole_word=True)), [])
        # but it is found without the option
        self.assertEqual(len(S.find_all(KN, S.build_pattern("ಕೋಶ"))), 2)
        hits = S.find_all(KN, S.build_pattern("ನೋಟ್", whole_word=True))
        self.assertEqual(len(hits), 1)

    def test_whole_word_hindi_danda(self):
        hits = S.find_all("नोट। नोटबुक", S.build_pattern("नोट", whole_word=True))
        self.assertEqual(len(hits), 1)       # the danda ends a word, "नोटबुक" does not match

    def test_regex_and_errors(self):
        self.assertEqual(S.count_matches("a1 b22 c333", S.build_pattern(r"\d+", regex=True)), 3)
        with self.assertRaises(S.PatternError):
            S.build_pattern("(", regex=True)
        with self.assertRaises(S.PatternError):
            S.build_pattern("")
        # special characters are plain text when regex is off
        self.assertEqual(S.count_matches("a(b) a(b)", S.build_pattern("(b)")), 2)

    def test_find_next_prev_and_wrap(self):
        text = "x one x two x"
        p = S.build_pattern("x")
        m, w = S.find_next(text, p, 0)
        self.assertEqual((m.start(), w), (0, False))
        m, w = S.find_next(text, p, 3)
        self.assertEqual((m.start(), w), (6, False))
        m, w = S.find_next(text, p, 13)
        self.assertEqual((m.start(), w), (0, True))
        m, w = S.find_prev(text, p, 6)
        self.assertEqual((m.start(), w), (0, False))
        m, w = S.find_prev(text, p, 0)
        self.assertEqual((m.start(), w), (12, True))
        self.assertEqual(S.find_next("abc", S.build_pattern("z"), 0), (None, False))

    def test_zero_length_regex_is_skipped(self):
        p = S.build_pattern("x*", regex=True)
        self.assertEqual(S.count_matches("abc", p), 0)

    def test_match_number_and_all(self):
        text = "a\nfoo\nbar foo\nfoo"
        p = S.build_pattern("foo")
        hits = S.find_all(text, p)
        self.assertEqual([h.line for h in hits], [2, 3, 4])
        self.assertEqual(hits[1].snippet, "bar foo")
        m, _ = S.find_next(text, p, 5)
        self.assertEqual(S.match_number(text, p, m), (2, 3))

    def test_replace_all(self):
        p = S.build_pattern("cat")
        self.assertEqual(S.replace_all("Cat cat", p, "dog"), ("dog dog", 2))
        # backslashes in the replacement are kept as typed when regex is off
        self.assertEqual(S.replace_all("cat", p, r"\1"), (r"\1", 1))
        pr = S.build_pattern(r"(\w+)@", regex=True)
        self.assertEqual(S.replace_all("me@x", pr, r"\1 at ", regex=True), ("me at x", 1))


class TextUtilTests(unittest.TestCase):
    def test_u16_with_and_without_astral(self):
        plain = "abc\ndef"
        self.assertFalse(textutil.has_astral(plain))
        self.assertEqual(textutil.to_u16(plain, 5), 5)
        emoji = "a😀b"
        self.assertTrue(textutil.has_astral(emoji))
        self.assertEqual(textutil.to_u16(emoji, 2), 3)
        self.assertEqual(textutil.from_u16(emoji, 3), 2)

    def test_lines(self):
        text = "one\ntwo\nthree"
        self.assertEqual(textutil.index_of_line(text, 3), 8)
        self.assertEqual(textutil.index_of_line(text, 99), 8)
        self.assertEqual(textutil.line_col(text, 5), (2, 2, 3))
        self.assertEqual(textutil.percent(50, 200), 25)

    def test_chunks_cut_at_line_ends(self):
        text = ("hello world\n" * 20000)
        chunks = textutil.split_chunks(text, 5000)
        self.assertEqual("".join(chunks), text)
        self.assertTrue(all(c.endswith("\n") for c in chunks))
        self.assertEqual(textutil.split_chunks(""), [])
        one_line = "x" * 50000
        self.assertEqual("".join(textutil.split_chunks(one_line, 1000)), one_line)


if __name__ == "__main__":
    unittest.main()


class PosMapTests(unittest.TestCase):
    @staticmethod
    def native_len(text, index):
        """What the Windows edit box really counts: \\n is \\r\\n, characters above U+FFFF are 2 units."""
        prefix = text[:index].replace("\n", "\r\n")
        return len(prefix.encode("utf-16-le", "surrogatepass")) // 2

    def check(self, text, plain):
        pm = textutil.PosMap(text, plain=plain)
        for index in range(len(text) + 1):
            native = pm.to_native(index)
            if plain:
                self.assertEqual(native, self.native_len(text, index), (text, index))
            self.assertEqual(pm.from_native(native), index, (text, index, native))

    def test_plain_edit_box_counts_line_breaks_twice(self):
        for text in ("", "abc", "ab\ncd", "\n\n", "x\n", "ನೋಟ್\nಬುಕ್\n\nಲೈಬ್ರರಿ", "a\n" * 50):
            self.check(text, True)

    def test_rich_box_counts_line_breaks_once(self):
        for text in ("", "ab\ncd", "ನೋಟ್\nಬುಕ್"):
            self.check(text, False)

    def test_characters_above_ffff(self):
        for plain in (True, False):
            self.check("a😀b\nc😀\nd", plain)

    def test_position_between_cr_and_lf_is_safe(self):
        pm = textutil.PosMap("ab\ncd", plain=True)
        self.assertEqual(pm.from_native(3), 3)       # between \r and \n: stays inside the text
        self.assertEqual(pm.from_native(999), 5)     # past the end: clamped

    def test_big_text_is_fast(self):
        text = "ಇದು ಒಂದು ಸಾಲು\n" * 400000               # about 5 MB
        t0 = time.time()
        pm = textutil.PosMap(text, plain=True)
        for _ in range(2000):
            pm.from_native(pm.to_native(2500000))
        self.assertLess(time.time() - t0, 5)
