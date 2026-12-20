# -*- coding: utf-8 -*-
"""The Start menu manuals are written from the program's own help text."""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import make_manuals  # noqa: E402
from notebooklibrary import i18n  # noqa: E402


class ManualTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_one_page_per_language_with_headings_and_shortcuts(self):
        paths = make_manuals.write_manuals(self.tmp)
        self.assertEqual([os.path.basename(p) for p in paths],
                         ["manual-%s.html" % code for code, _name in i18n.LANGS])
        for (code, _name), path in zip(i18n.LANGS, paths):
            with open(path, encoding="utf-8") as f:
                page = f.read()
            self.assertIn('<html lang="%s">' % code, page)
            self.assertGreaterEqual(page.count("<h2>"), 8, code)
            self.assertGreaterEqual(page.count("<li>"), 20, code)
            self.assertIn("<strong>Control+N</strong>", page)
            self.assertNotIn("&lt;", page)          # the help text has no markup of its own

    def test_language_is_restored(self):
        i18n.set_language("hi")
        try:
            make_manuals.write_manuals(self.tmp)
            self.assertEqual(i18n.get_language(), "hi")
        finally:
            i18n.set_language("en")

    def test_text_is_escaped(self):
        html = make_manuals._blocks_to_html("A <b> & C")
        self.assertEqual(html, "<p>A &lt;b&gt; &amp; C</p>")


if __name__ == "__main__":
    unittest.main()
