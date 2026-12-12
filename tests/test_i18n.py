# -*- coding: utf-8 -*-
import glob
import os
import re
import string
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

from notebooklibrary import i18n  # noqa: E402


def fields(text):
    return sorted(set(f[1] for f in string.Formatter().parse(text) if f[1] is not None))


class I18nTests(unittest.TestCase):
    def test_all_languages_filled(self):
        for key, entry in i18n.STRINGS.items():
            self.assertEqual(len(entry), 3, key)
            for text in entry:
                self.assertTrue(text.strip(), key)

    def test_placeholders_match(self):
        for key, entry in i18n.STRINGS.items():
            base = fields(entry[0])
            for text in entry[1:]:
                self.assertEqual(fields(text), base, key)

    def test_hindi_kannada_have_script(self):
        # Every non-technical Hindi/Kannada text should contain native letters.
        for key, (en, hi, kn) in i18n.STRINGS.items():
            if re.fullmatch(r"[A-Za-z0-9 ]+", en) and en in ("OK",):
                continue
            self.assertTrue(re.search(r"[\u0900-\u097F]", hi), key)
            self.assertTrue(re.search(r"[\u0C80-\u0CFF]", kn), key)

    def test_every_used_key_exists(self):
        used = set()
        for path in glob.glob(os.path.join(ROOT, "notebooklibrary", "*.py")):
            with open(path, encoding="utf-8") as fh:
                src = fh.read()
            used |= set(re.findall(r'\bT\("([a-z0-9_]+)"', src))
            used |= set(re.findall(r'_add\(\w+, "([a-z0-9_]+)"', src))
        used |= {"snd_" + k for k in "create delete open_note save autosave browse_note browse_notebook search_found search_none wrap bookmark loaded error".split()}
        used = {k for k in used if not k.endswith("_")}      # prefixes such as T("pt_" + key)
        missing = sorted(k for k in used if k not in i18n.STRINGS)
        self.assertEqual(missing, [])

    def test_mnemonics_unique_per_menu(self):
        groups = {
            "file": "menu_today menu_quick menu_export_all menu_export_notebook menu_export_note menu_import menu_open_folder menu_exit".split(),
            "note": "menu_open menu_new_note menu_new_notebook menu_rename menu_move menu_delete menu_trash".split(),
            "tools": "menu_search menu_refresh menu_settings".split(),
            "help": "menu_help menu_shortcuts menu_about".split(),
            "bar": "menu_file menu_note menu_tools menu_help_menu".split(),
            "editor_menu": "mn_save mn_done mn_close mn_edit mn_search mn_bookmarks mn_go mn_view".split(),
            "editor_edit": "mn_undo mn_cut mn_copy mn_paste mn_select_all mn_copy_line mn_copy_note mn_ins_date mn_ins_datetime".split(),
            "editor_search": "mn_find mn_find_next mn_find_prev mn_find_all mn_replace mn_goto".split(),
            "editor_bookmarks": "mn_bm_toggle mn_bm_next mn_bm_prev mn_bm_list".split(),
            "editor_go": "mn_prev_note mn_next_note".split(),
            "editor_view": "mn_reading mn_where".split(),
            "search": "search_for btn_clear_history search_in search_scope search_case search_word search_regex btn_search search_results btn_open btn_close".split(),
            "trash": "trash_label btn_restore btn_delete_forever btn_empty_trash btn_close".split(),
            "general": "set_language set_folder btn_browse set_daily_notebook set_date_format set_time24 set_open_today set_hotkey".split(),
            "notes": "set_sort set_confirm_delete set_cursor_end set_remember set_quick_stamp set_reading_default set_autosave set_font_size".split(),
            "find": "find_what opt_case opt_word btn_patterns btn_find_next btn_find_prev btn_find_all btn_count".split(),
            "replace": "find_what replace_with opt_case opt_word btn_patterns btn_find_next btn_find_prev btn_find_all btn_count btn_replace btn_replace_all".split(),
            "sound": "set_speak set_sounds set_volume set_sound_list btn_test_sound".split(),
        }
        for name, keys in groups.items():
            for idx in range(3):
                letters = []
                for k in keys:
                    m = re.findall(r"&(\w)", i18n.STRINGS[k][idx])
                    self.assertEqual(len(m), 1, (k, idx))
                    letters.append(m[0].lower())
                self.assertEqual(len(letters), len(set(letters)), (name, idx, letters))

    def test_every_ready_made_search_has_a_name(self):
        from notebooklibrary import patterns
        for cat, items in patterns.CATEGORIES:
            self.assertIn("pc_" + cat, i18n.STRINGS)
            for key, _rx, _fc in items:
                self.assertIn("pt_" + key, i18n.STRINGS)
        for key in patterns.TYPED_KEYS:
            self.assertIn("pt_" + key, i18n.STRINGS)
            self.assertIn("pi_" + key, i18n.STRINGS)

    def test_T_formats(self):
        i18n.set_language("kn")
        self.assertIn("5", i18n.T("tree_nb_many", "A", 5))
        i18n.set_language("en")


if __name__ == "__main__":
    unittest.main()
