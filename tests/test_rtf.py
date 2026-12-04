# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notebooklibrary import patterns
from notebooklibrary import search_tools as S
from notebooklibrary.rtf import RtfError, rtf_to_text


class RtfTest(unittest.TestCase):
    def test_plain_paragraphs(self):
        data = (b"{\\rtf1\\ansi\\deff0{\\fonttbl{\\f0 Arial;}}{\\colortbl;\\red0\\green0\\blue0;}"
                b"\\pard\\b Hello\\b0  world\\par Second\\tab line\\line third\\par}")
        self.assertEqual(rtf_to_text(data), "Hello world\nSecond\tline\nthird")

    def test_unicode_kannada(self):
        # "ನಮಸ್ಕಾರ" as WordPad writes it: \uN followed by one ? for old readers
        word = "ನಮಸ್ಕಾರ"
        body = "".join("\\u%d?" % ord(c) for c in word)
        data = ("{\\rtf1\\ansi\\uc1 " + body + "\\par}").encode("ascii")
        self.assertEqual(rtf_to_text(data), word)

    def test_negative_and_uc2(self):
        data = b"{\\rtf1\\uc2\\u-3955 xxok\\par}"  # -3955 -> U+F08D ; two chars skipped
        self.assertEqual(rtf_to_text(data), "ok")

    def test_codepage_bytes(self):
        data = b"{\\rtf1\\ansi\\ansicpg1252 caf\\'e9\\par}"
        self.assertEqual(rtf_to_text(data), "café")

    def test_font_charset(self):
        data = (b"{\\rtf1\\ansi{\\fonttbl{\\f1\\fcharset204 Arial;}}"
                b"\\f1 \\'cf\\'f0\\'e8\\par}")
        self.assertEqual(rtf_to_text(data), "При")

    def test_hidden_groups(self):
        data = (b"{\\rtf1{\\info{\\title Secret}}{\\*\\generator Msftedit;}"
                b"{\\field{\\*\\fldinst HYPERLINK \"x\"}{\\fldrslt link}} text\\par}")
        self.assertEqual(rtf_to_text(data), "link text")

    def test_windows_richtextbox(self):
        # as written by the Windows RichTextBox (WordPad engine), with a negative \cpg
        data = (b"{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fnil\\fcharset0 Sans;}"
                b"{\\f1\\fswiss\\fcharset0\\cpg-8534 Mangal;}}\r\n\\viewkind4\\uc1\\pard\\f0\\fs17"
                b"\\u3240?\\u3246?\\par\r\n\\f1\\u2344?\\u2350?\\par\r\n\\f0 Hello\\par\r\n}")
        self.assertEqual(rtf_to_text(data), "ನಮ\nनम\nHello")

    def test_escapes(self):
        self.assertEqual(rtf_to_text(b"{\\rtf1 a\\{b\\}c\\\\d}"), "a{b}c\\d")

    def test_not_rtf(self):
        with self.assertRaises(RtfError):
            rtf_to_text(b"just text")


class CombinedPatternTest(unittest.TestCase):
    """Ready-made patterns put inside a person's own expression must still work."""

    def test_word_then_number(self):
        p = S.build_pattern(r"page\s*" + patterns.lookup("number")[0], regex=True)
        self.assertEqual(p.search("see page 12 now").group(), "page 12")

    def test_repeated_inside_expression(self):
        rx = r"(a|b) " + patterns.lookup("repeated")[0]
        p = S.build_pattern(rx, regex=True)
        self.assertEqual(p.search("a the the end").group(), "a the the")

    def test_escape_plain(self):
        text = "a.b (c) [d] 1+1=2? x*y ^$ | \\ {e} ಮನೆ space"
        p = S.build_pattern(S.escape_plain(text), regex=True)
        self.assertEqual(p.search("--" + text + "--").group(), text)
        self.assertEqual(S.escape_plain("page 1.5"), r"page 1\.5")

    def test_kannada_word_after_word(self):
        rx = "ಮನೆ " + patterns.lookup("kannada")[0]
        p = S.build_pattern(rx, regex=True)
        self.assertEqual(p.search("ಮನೆ ಕಟ್ಟಿದೆ.").group(),
                         "ಮನೆ ಕಟ್ಟಿದೆ")


if __name__ == "__main__":
    unittest.main()
