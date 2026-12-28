# -*- coding: utf-8 -*-
"""Window tests. They need wxPython, so they run on Windows (build.bat and the GitHub
build); elsewhere they are skipped.

They check that a note is a window of its own: the main window stays enabled and usable,
a note opened twice is brought to the front, a quick note goes into today's open note,
an open note cannot be renamed or deleted, and big notes load and search quickly.
"""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

try:
    import wx
except ImportError:          # pragma: no cover - only on machines without wxPython
    wx = None


def _pump(until, seconds=20):
    end = time.time() + seconds
    while time.time() < end:
        wx.Yield()
        if until():
            return True
        time.sleep(0.02)
    wx.Yield()
    return until()


@unittest.skipIf(wx is None or sys.platform != "win32", "needs wxPython on Windows")
class NoteWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.old_appdata = os.environ.get("APPDATA")
        os.environ["APPDATA"] = os.path.join(cls.tmp, "appdata")
        os.makedirs(os.path.join(cls.tmp, "appdata", "NotebookLibrary"))
        with open(os.path.join(cls.tmp, "appdata", "NotebookLibrary", "settings.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"language": "en", "data_dir": os.path.join(cls.tmp, "notes"),
                       "speak": False, "sounds": False, "global_hotkey": False,
                       "open_today_on_start": False}, f)
        cls.app = wx.App(False)

    @classmethod
    def tearDownClass(cls):
        if cls.old_appdata is None:
            os.environ.pop("APPDATA", None)
        else:
            os.environ["APPDATA"] = cls.old_appdata
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        from notebooklibrary import i18n
        from notebooklibrary.context import AppContext
        from notebooklibrary.ui_main import MainFrame
        i18n.set_language("en")
        self.ctx = AppContext()
        self.st = self.ctx.storage
        for nb in self.st.list_notebooks():
            shutil.rmtree(os.path.join(self.st.root, nb), ignore_errors=True)
        self.st.create_notebook("Work")
        self.st.create_note("Work", "Plan", "first line\nsecond line\n")
        self.frame = MainFrame(self.ctx)
        self.app.frame = self.frame
        self.app.SetTopWindow(self.frame)
        self.frame.Show()
        wx.Yield()

    def tearDown(self):
        from notebooklibrary import ui_common
        for ed in list(self.ctx.editors.values()):
            ed.modified = False
            ed.close_note()
        _pump(lambda: not self.ctx.editors, 5)
        self.frame.shutdown()
        self.frame.Destroy()
        wx.Yield()
        self.assertTrue(ui_common)

    def _open(self, nb, title, **kw):
        ed = self.frame.open_note(nb, title, **kw)
        self.assertIsNotNone(ed)
        t0 = time.time()
        loaded = _pump(lambda: not ed.loading, 120)
        self.assertTrue(loaded, f"still loading after {time.time() - t0:.0f} s: "
                        f"{getattr(ed, '_done_chars', 0)} of {getattr(ed, '_total', 0)} characters in, "
                        f"{len(getattr(ed, '_chunks', None) or [])} pieces left")
        return ed

    def test_note_opens_as_a_tab_in_the_main_window(self):
        ed = self._open("Work", "Plan")
        self.assertIs(ed.GetTopLevelParent(), self.frame)    # one window: one Alt+Tab entry
        self.assertTrue(self.frame.tabs.IsShown())
        self.assertEqual(self.frame.tab_notes(), [ed])
        self.assertTrue(self.frame.IsEnabled())           # the list of notes is not locked
        self.assertIs(self.ctx.open_editor("Work", "Plan"), ed)
        again = self.frame.open_note("Work", "Plan")
        self.assertIs(again, ed)                          # shown, not opened twice
        self.assertEqual(self.frame.tabs.GetPageCount(), 1)
        self.assertEqual(self.frame.tabs.GetPageText(0), "Note: Plan")
        self.assertTrue(ed.close_note())
        self.assertTrue(_pump(lambda: not self.ctx.editors and self.frame.tabs.GetPageCount() == 0))
        self.assertFalse(self.frame.tabs.IsShown())       # no note: the list has the whole window

    def test_tabs_switch_and_close(self):
        self.st.create_note("Work", "Zebra", "z")
        plan = self._open("Work", "Plan")
        zebra = self._open("Work", "Zebra")
        self.assertEqual(self.frame.tab_notes(), [plan, zebra])
        self.assertIs(self.frame.current_note(), zebra)
        self.frame.other_note(zebra, 1)                   # Control+Tab: round to the first
        self.assertIs(self.frame.current_note(), plan)
        self.frame.other_note(plan, -1)                   # Control+Shift+Tab
        self.assertIs(self.frame.current_note(), zebra)
        zebra.text.AppendText(" more")
        self.assertTrue(zebra.modified)
        self.assertIn("(not saved)", self.frame.tabs.GetPageText(1))
        from notebooklibrary import ui_common as C
        old = C.ask_save_changes
        C.ask_save_changes = lambda *a: "cancel"
        try:
            self.assertFalse(zebra.close_note())           # Cancel keeps the tab
        finally:
            C.ask_save_changes = old
        self.assertEqual(self.frame.tabs.GetPageCount(), 2)
        zebra.modified = False
        self.assertTrue(zebra.close_note())
        self.assertTrue(_pump(lambda: self.frame.tabs.GetPageCount() == 1))
        self.assertIs(self.frame.current_note(), plan)

    def test_note_in_a_window_of_its_own_when_chosen(self):
        self.ctx.settings["note_windows"] = True
        ed = self._open("Work", "Plan")
        window = ed.GetTopLevelParent()
        self.assertIsNot(window, self.frame)
        self.assertIsNone(window.GetParent())             # unowned: never hidden with the main window
        self.assertEqual(self.frame.tabs.GetPageCount(), 0)
        self.assertEqual(window.GetTitle(), "Note: Plan")
        self.frame.Iconize(True)
        wx.Yield()
        self.assertTrue(window.IsShown())                 # minimizing the main window hides no note
        self.frame.Iconize(False)
        self.assertTrue(ed.close_note())
        self.assertTrue(_pump(lambda: not self.ctx.editors))

    def test_open_note_cannot_be_renamed_or_deleted(self):
        ed = self._open("Work", "Plan")
        self.frame.refresh_tree(("note", "Work", "Plan"))
        self.frame.on_rename()
        self.frame.on_delete()
        self.assertTrue(self.st.note_exists("Work", "Plan"))
        self.frame.refresh_tree(("nb", "Work"))
        self.frame.on_delete()
        self.assertTrue(self.st.notebook_exists("Work"))
        ed.close_note()

    def test_quick_note_goes_into_open_today_note(self):
        from notebooklibrary import ui_common as C
        nb = self.ctx.settings["daily_notebook"]
        title = self.ctx.today_title()
        self.st.ensure_notebook(nb)
        self.st.create_note(nb, title, "morning\n")
        ed = self._open(nb, title)
        ed.text.SetInsertionPoint(0)

        class FakePrompt:
            def __init__(self, *a, **k):
                pass

            def value(self):
                return "call the bank"

            def Destroy(self):
                pass

        old = C.TextPrompt
        C.TextPrompt = FakePrompt
        old_modal = self.frame._modal
        self.frame._modal = lambda dlg: wx.ID_OK
        try:
            self.frame.on_quick_note()
        finally:
            C.TextPrompt = old
            self.frame._modal = old_modal
        self.assertIn("call the bank", ed.text.GetValue())
        self.assertEqual(ed.text.GetInsertionPoint(), 0)  # the caret did not move
        self.assertIn("call the bank", self.st.read_note(nb, title))
        self.assertTrue(self.st.read_note(nb, title).startswith("morning"))
        ed.close_note()

    def test_large_note_loads_and_finds_with_match_numbers(self):
        line = "ಕನ್ನಡ ಪಠ್ಯ ಮತ್ತು English words number {0}\n"
        text = "".join(line.format(i) for i in range(60000))
        self.st.create_note("Work", "Big", text)
        t0 = time.time()
        ed = self._open("Work", "Big")
        seconds = time.time() - t0
        # Printed for every build, so a slow computer can be seen without failing the build:
        # the time depends on the computer and on a screen reader reading along.
        sys.stderr.write("\nLarge note (2.6 million characters) opened in %.1f s: %s\n"
                         % (seconds, ed.load_seconds))
        # Windows' automatic font search took 2 minutes and more; anything near that is a bug.
        self.assertLess(seconds, 90, ed.load_seconds)
        self.assertEqual(set(ed.load_seconds), {"read", "fill", "show"})
        self.assertFalse(ed.text.CanUndo())          # Ctrl+Z cannot take the loaded text away
        import ctypes
        from notebooklibrary import ui_common as C
        options = ctypes.windll.user32.SendMessageW(ed.text.GetHandle(), 0x0400 + 121, 0, 0)
        if C._indic_font_name():
            self.assertFalse(options & C.IMF_AUTOFONT)
            self.assertEqual(ed.text.GetFont().GetFaceName(), "Nirmala UI")
        ed.find_opts.update(query="number 59999", case=False, word=False, regex=False)
        self.assertTrue(ed._find(False))
        a, b = ed._selection()
        self.assertEqual(ed._value()[a:b], "number 59999")
        ed.find_opts.update(query="English")
        idx = ed._match_index(ed._pattern())
        self.assertEqual(len(idx), 60000)
        self.assertIs(ed._match_index(ed._pattern()), idx)   # found once, used again
        ed._jump_to_line(30000)
        self.assertEqual(ed._map().line_of(ed._caret()), 30000)
        ed.close_note()

    def test_next_note_opens_in_the_same_tab_place(self):
        self.st.create_note("Work", "Zebra", "z")
        self.st.create_note("Work", "Other", "o")
        ed = self._open("Work", "Plan")
        other = self._open("Work", "Other")
        self.frame.show_note(ed)
        ed.go_neighbour(1)
        self.assertTrue(_pump(lambda: self.ctx.open_editor("Work", "Zebra") is not None))
        self.assertIsNone(self.ctx.open_editor("Work", "Plan"))
        z = self.ctx.open_editor("Work", "Zebra")
        _pump(lambda: not z.loading)
        self.assertTrue(_pump(lambda: self.frame.tab_notes() == [z, other]))
        z.close_note()
        other.close_note()

    def test_closing_the_main_window_asks_about_unsaved_notes(self):
        from notebooklibrary import ui_common as C
        ed = self._open("Work", "Plan")
        ed.text.AppendText("more")
        self.assertTrue(ed.modified)
        old = C.ask_save_changes
        C.ask_save_changes = lambda *a: "cancel"
        try:
            self.assertFalse(self.frame.close_notes())     # Cancel keeps everything open
            self.assertIs(self.ctx.open_editor("Work", "Plan"), ed)
            C.ask_save_changes = lambda *a: "save"
            self.assertTrue(self.frame.close_notes())
        finally:
            C.ask_save_changes = old
        self.assertIn("more", self.st.read_note("Work", "Plan"))
        self.assertTrue(_pump(lambda: not self.ctx.editors))

    def test_search_dialog_options_reach_the_note(self):
        from notebooklibrary.ui_dialogs import SearchDialog
        dlg = SearchDialog(self.frame, self.ctx, "Work")
        dlg.q.SetValue("SECOND")
        dlg.case.SetValue(False)
        dlg.scope.SetSelection(1)
        dlg.do_search()
        self.assertTrue(_pump(lambda: dlg.results))
        self.assertEqual(dlg.results[0].title, "Plan")
        self.assertEqual(dlg.results[0].count, 1)
        self.assertEqual(dlg.find_options()["query"], "SECOND")
        dlg.Destroy()

    # A message box that opens while another program is in front stays hidden behind it
    # and locks the window, so it waits until the person comes back.
    def _patch(self, active):
        from notebooklibrary import ui_common as C
        shown = []
        old = (C._app_is_active, C._show_now)
        C._app_is_active = lambda: active[0]
        C._show_now = lambda parent, text, title, icon: shown.append(text)
        self.addCleanup(lambda: (setattr(C, "_app_is_active", old[0]),
                                 setattr(C, "_show_now", old[1]),
                                 C._waiting_messages.clear()))
        return C, shown

    def test_message_waits_until_the_program_is_active(self):
        active = [False]
        C, shown = self._patch(active)
        C.show_error(self.frame, "disk full")
        C.show_error(self.frame, "disk full")          # the same message is kept once
        self.assertEqual(shown, [])
        self.assertEqual(len(C._waiting_messages), 1)
        active[0] = True
        C._flush_waiting_messages()
        self.assertEqual(shown, ["disk full"])
        self.assertEqual(C._waiting_messages, [])
        C.show_error(self.frame, "now")                 # active: shown at once
        self.assertEqual(shown, ["disk full", "now"])

    def test_failing_autosave_reports_once(self):
        C, shown = self._patch([True])
        ed = self._open("Work", "Plan")
        ed.text.AppendText("more")

        def fail(*a, **k):
            raise OSError("locked")
        old = ed.storage.write_note
        ed.storage.write_note = fail
        try:
            ed.on_timer(None)
            ed.on_timer(None)
            self.assertEqual(len(shown), 1)
            self.assertTrue(ed.modified)
        finally:
            ed.storage.write_note = old
        ed.on_timer(None)
        self.assertFalse(ed.modified)

    def test_line_editing(self):
        self.st.create_note("Work", "Lines", "one\ntwo\nthree")
        ed = self._open("Work", "Lines", cursor_end=False)
        ed._set_caret(ed._value().index("two"))
        ed.move_line(-1)                                  # Alt+Up
        self.assertEqual(ed._value(), "two\none\nthree")
        self.assertEqual(ed._caret(), 0)
        ed.move_line(-1)                                  # already the first line
        self.assertEqual(ed._value(), "two\none\nthree")
        ed.move_line(1)                                   # Alt+Down
        ed.move_line(1)
        self.assertEqual(ed._value(), "one\nthree\ntwo")
        self.assertEqual(ed._value()[ed._caret():], "two")
        ed.delete_line()                                  # Control+Shift+K on the last line
        self.assertEqual(ed._value(), "one\nthree")
        ed._set_caret(0)
        ed.delete_line()
        self.assertEqual(ed._value(), "three")
        ed.text.Undo()                                    # Control+Z brings the line back
        ed._pm = None
        self.assertEqual(ed._value(), "one\nthree")
        self.assertTrue(ed.modified)
        ed.modified = False
        ed.close_note()

    def test_reopen_closed_note(self):
        ed = self._open("Work", "Plan")
        self.assertTrue(ed.close_note())
        self.assertTrue(_pump(lambda: self.ctx.closed_notes == [("Work", "Plan")]))
        self.frame.on_reopen_closed()                     # Control+Shift+T
        again = self.ctx.open_editor("Work", "Plan")
        self.assertIsNotNone(again)
        _pump(lambda: not again.loading)
        self.assertEqual(self.ctx.closed_notes, [])
        again.close_note()

    @unittest.skipUnless(os.environ.get("GITHUB_ACTIONS") or os.environ.get("MENU_TESTS"),
                         "presses real keys: set MENU_TESTS=1 to run it, and touch nothing meanwhile")
    def test_menus_of_the_applications_key(self):
        """Every menu, opened with the Applications key, Shift+F10 and a right click."""
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import menuprobe
        from notebooklibrary import ui_common, ui_dialogs
        wrong, copied = [], []
        old_copy, ui_common.copy_to_clipboard = ui_common.copy_to_clipboard, copied.append

        def check(condition, name):
            print(("ok   " if condition else "FAIL ") + name, flush=True)
            if not condition:
                wrong.append(name)

        def drive(steps):
            for wait in steps:
                _pump(lambda: False, wait)

        three = menuprobe.threeWays
        frame = self.frame
        frame.Raise()
        _pump(lambda: False, 0.8)
        try:
            frame.tree.UnselectAll()
            frame.refresh_tree(("note", "Work", "Plan"))
            rect = frame.tree.GetBoundingRect(frame.tree.GetSelection(), True)
            at = wx.Point(rect.x + 10, rect.y + rect.height // 2)
            drive(three(check, "note in the tree", frame.tree,
                        ["Open", "Rename", "Move to Another Notebook", "Delete"], line=at))
            drive(three(check, "details", frame.info, ["Copy All the Text", "Select all", "Note"]))
            frame.refresh_tree(("nb", "Work"))
            drive(three(check, "notebook in the tree", frame.tree, ["New Note", "Rename", "Delete"],
                        line=wx.Point(at.x, at.y - rect.height)))
            ed = self._open("Work", "Plan")
            drive(three(check, "a note", ed.text, ["Save", "Close", "Edit", "Search", "Bookmarks"], own=False))
            ed.close_note()

            self.st.create_note("Work", "Old", "gone")
            self.st.delete_note("Work", "Old")
            trash = ui_dialogs.TrashDialog(frame, self.ctx)
            trash.Show()
            drive(three(check, "trash", trash.list, ["Restore", "Delete Forever", "Empty Trash", "Copy This Line"]))
            drive(menuprobe.openMenu("apps", choose="Restore"))
            check(not trash.items and self.st.note_exists("Work", "Old"), "Restore in the menu")
            trash.Destroy()

            search = ui_dialogs.SearchDialog(frame, self.ctx, "Work")
            search.Show()
            search.q.SetValue("line")
            search.do_search()
            _pump(lambda: search.results, 10)
            _pump(lambda: False, 0.6)
            drive(three(check, "search results", search.list, ["Open", "Copy This Line", "Copy All the Lines"]))
            drive(menuprobe.openMenu("shift+f10", choose="Copy This Line"))
            check(copied and "Plan" in copied[-1], f"Copy This Line: {copied[-1:]}")
            search.Destroy()

            settings = ui_dialogs.SettingsDialog(frame, self.ctx)
            settings.Show()
            settings.book.SetSelection(settings.book.GetPageCount() - 1)
            settings.sound_list.Check(0, True)
            drive(three(check, "sounds", settings.sound_list, ["Untick", "Test"]))
            drive(menuprobe.openMenu("apps", choose="Untick"))
            check(not settings.sound_list.IsChecked(0), "Untick in the menu")
            settings.Destroy()

            page = ui_common.TextViewer(frame, "Help", "one\ntwo\nthree")
            page.Show()
            drive(three(check, "help page", page.text, ["Copy All the Text", "Select all", "Close"]))
            page.Destroy()
        finally:
            ui_common.copy_to_clipboard = old_copy
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
