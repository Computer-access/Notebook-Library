# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from notebooklibrary import patterns as P  # noqa: E402
from notebooklibrary import search_tools as S  # noqa: E402

SAMPLES = {
    "number": ("a 12 b", "12"), "decimal": ("x 3.14 y", "3.14"), "year": ("in 2026.", "2026"),
    "amount": ("pay Rs. 500 now", "Rs. 500"), "percent": ("up 45% ok", "45%"),
    "date_slash": ("on 14/11/2026!", "14/11/2026"), "date_iso": ("2026-11-14", "2026-11-14"),
    "time": ("at 6:45 PM go", "6:45 PM"), "month": ("in March.", "March"),
    "email": ("mail a.b@x.co.in now", "a.b@x.co.in"),
    "web": ("see https://x.org/a?b=1 ok", "https://x.org/a?b=1"),
    "phone": ("call +91 98765 43210 now", "+91 98765 43210"),
    "blank_line": ("a\n\nb", "\n"), "long_line": ("a\n" + "x" * 210 + "\nb", "x" * 210),
    "numbered_line": ("1. one\n2) two", "1. "), "extra_spaces": ("a   b", "   "),
    "trailing": ("a  \nb", "  "), "tab": ("a\tb", "\t"),
    "kannada": ("ok ನೋಟ್\u200cಬುಕ್ ok", "ನೋಟ್\u200cಬುಕ್"), "hindi": ("ok नोटबुक ok", "नोटबुक"),
    "english": ("ಅ hello ಅ", "hello"), "caps": ("a NASA b Nasa", "NASA"),
    "repeated": ("is the the end", "the the"),
}


class PatternTests(unittest.TestCase):
    def test_every_ready_made_search_works(self):
        keys = [k for _c, items in P.CATEGORIES for k, _r, _f in items]
        self.assertEqual(sorted(keys), sorted(SAMPLES))          # a sample for every search
        for _cat, items in P.CATEGORIES:
            for key, regex, force_case in items:
                text, want = SAMPLES[key]
                pattern = S.build_pattern(regex, match_case=force_case, regex=True)
                hits = S.find_all(text, pattern)
                self.assertTrue(hits, key)
                self.assertEqual(text[hits[0].start:hits[0].end], want, key)

    def test_capital_words_are_case_sensitive(self):
        regex, force = P.lookup("caps")
        self.assertTrue(force)
        pattern = S.build_pattern(regex, match_case=force, regex=True)
        self.assertEqual(len(S.find_all("NASA Nasa nasa ISRO", pattern)), 2)

    def test_typed_searches(self):
        def run(key, typed, text):
            pattern = S.build_pattern(P.typed_regex(key, typed), regex=True)
            return [text[h.start:h.end] for h in S.find_all(text, pattern)]
        self.assertEqual(run("lines_start", "Dear", "x\nDear sir\nz"), ["Dear sir"])
        self.assertEqual(run("lines_end", "!", "hi!\nno"), ["hi!"])
        self.assertEqual(run("any_of", "ರಾಮ, ಕೃಷ್ಣ", "ರಾಮನ ಕೃಷ್ಣ ರಾಮ"), ["ಕೃಷ್ಣ", "ರಾಮ"])
        self.assertEqual(run("words_start", "ನೋ", "ಅ ನೋಟ್ ಬೇರೆ"), ["ನೋಟ್"])
        self.assertEqual(run("words_end", "ing", "a running x singer"), ["running"])
        # special characters the person types are taken literally
        self.assertEqual(run("lines_start", "(a+", "(a+b\nab"), ["(a+b"])
        # nothing typed between the commas must not match everything
        self.assertEqual(run("any_of", " , ", "abc"), [])


if __name__ == "__main__":
    unittest.main()
