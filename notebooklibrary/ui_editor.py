# -*- coding: utf-8 -*-
"""The note editor window.

Made for reading and searching long notes with a screen reader:
  * Large notes are read from disk in the background and put into the text box in small
    pieces, so the window never freezes. Progress is spoken, and a sound tells you when
    the note is ready.
  * Find with options (match case, whole word, regular expression), match numbers
    ("match 3 of 17"), a list of all matches, replace and replace all, count.
  * Bookmarks, previous and next note (yesterday / tomorrow for daily notes),
    reading mode (read-only), and "where am I" with percent.
  * No buttons to tab through: Save, Save and done and Close (and every other command)
    are in a popup note menu. Open it with F10, the Applications key or Shift+F10.
  * A note is a pane (NotePanel). By default it opens as a tab in the main window, next to
    the tree (one window in Alt+Tab, F6 moves between the tree and the note, Control+Tab
    between notes). In Settings it can open in a window of its own instead (NoteFrame),
    with its own taskbar button and Alt+Tab entry. Neither locks the main window.
"""
import sys
import threading
import time
from types import SimpleNamespace

import wx

from . import search_tools as S
from . import textutil
from . import ctxmenu
from . import ui_common as C
from .i18n import T
from .storage import LARGE_NOTE_BYTES, StorageError
from .ui_dialogs import FindDialog

CHUNK_CHARS = 8000000         # text put into the (hidden) box in one step: one step for
                              # nearly every note (one SetValue is far quicker than appending)
UNDO_LIMIT = 100              # the rich edit box's own default number of undo steps


def _set_undo_limit(ctrl, steps):
    """EM_SETUNDOLIMIT on the Windows rich edit box (0 also empties the undo history)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.user32.SendMessageW(ctrl.GetHandle(), 0x0400 + 82, steps, 0)
    except (AttributeError, OSError):
        pass
INDEX_NOTICE_CHARS = 2000000  # searching a note bigger than this says "searching" first


class NotePanel(wx.Panel):
    def __init__(self, parent, host, ctx, notebook, title, text, find=None, cursor_end=True,
                 position=None, reading=False, on_closed=None):
        """`text` is the note text, or None for a large note that must be loaded in the background.

        `host` holds the pane: a NoteFrame (a window of its own) or the main window's tabs.
        It has note_title_changed(note, text), show_note(note), remove_note(note) and,
        for tabs, other_note(note, step) and focus_tree().

        `find` is text to find when the note opens, or a dict of find options (query, case,
        word, regex) from the search of all notes. `on_closed(info)` is called after the
        note has closed; `info.result` is wx.ID_OK, wx.ID_CANCEL or wx.ID_FORWARD (the
        person asked for the note in `info.goto`)."""
        super().__init__(parent)
        self.host = host
        self.title_text = T("editor_title", title)
        self.ctx = ctx
        self.storage = ctx.storage         # the notes folder this note lives in, even if the
                                           # folder in Settings is changed while it is open
        self.on_closed = on_closed
        self.result = None
        self.notebook = notebook
        self.note_title = title
        self.modified = False
        self.reading = reading
        self.loading = text is None
        self.goto = None                   # (notebook, title) when the person asked for another note
        self.timer = None
        self._closed = False
        self._cancel_load = False
        self.load_seconds = {}             # how long each step of loading a large note took
        self._pm = None                    # PosMap: cached text + position conversion, cleared on every change
        self._plain = False                # the rich box is used for every note: it has the
                                           # keys screen reader users know (Ctrl+Shift+Down ...)
        self._menu_actions = {}
        self._menu_pick = None
        self._last_block_msg = 0.0
        self._rtf_ok = False               # the person agreed to save an RTF from another program as plain RTF
        self._index = None                 # MatchIndex of the last search, valid for one text
        self.find_opts = {"query": "", "case": False, "word": False,
                          "regex": False, "replacement": "", "special": None, "custom": False}
        if isinstance(find, dict):
            for key in ("query", "case", "word", "regex"):
                if key in find:
                    self.find_opts[key] = find[key]
        elif find:
            self.find_opts["query"] = find
        self._start = dict(find=bool(self.find_opts["query"]), cursor_end=cursor_end, position=position)

        self.panel = panel = self
        label = wx.StaticText(panel, label=T("editor_label"))
        self.text = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_RICH2)
        try:
            self.text.SetMaxLength(0)      # no 32 KB limit
        except Exception:
            pass
        C.fast_rich_text(self.text, ctx.settings["font_size"])

        self.status = wx.StaticText(panel, label="")
        self.gauge = wx.Gauge(panel, range=100, size=(-1, 14))
        self.status.Hide()
        self.gauge.Hide()

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.ALL, 8)
        sizer.Add(self.text, 1, wx.LEFT | wx.RIGHT | wx.EXPAND, 8)
        sizer.Add(self.status, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        sizer.Add(self.gauge, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 8)
        panel.SetSizer(sizer)

        self.text.Bind(wx.EVT_TEXT, self.on_text)
        self.text.Bind(wx.EVT_CHAR, self.on_char)
        self.text.Bind(wx.EVT_CONTEXT_MENU, self.show_menu)
        self.Bind(wx.EVT_CONTEXT_MENU, self.show_menu)
        self.Bind(wx.EVT_MENU, self._on_menu)
        # key events go up from the focused control to its parents: the pane sees every key
        # typed in it, before the main window's menu shortcuts
        self.Bind(wx.EVT_CHAR_HOOK, self.on_key)
        self._autosaving = False
        self._autosave_failed = False

        minutes = ctx.settings["autosave_minutes"]
        if minutes:
            self.timer = wx.Timer(self)
            self.Bind(wx.EVT_TIMER, self.on_timer, self.timer)
            self.timer.Start(minutes * 60 * 1000)

        if self.loading:
            self._begin_large_load()
        else:
            self.text.ChangeValue(text)
            # the text is known: no need to read it back from the box (slow for big notes)
            self._pm = textutil.PosMap(text, plain=self._plain)
            self._after_loaded()

    # ---------- titles and mode ----------
    def _update_title(self):
        if self.modified:
            key = "editor_title_modified"
        elif self.reading:
            key = "editor_title_reading"
        else:
            key = "editor_title"
        self._set_title(T(key, self.note_title))

    def _set_title(self, text):
        self.title_text = text
        try:
            self.host.note_title_changed(self, text)
        except RuntimeError:
            pass

    def _apply_reading(self):
        self.text.SetEditable(not self.reading)
        self._update_title()

    def toggle_reading(self):
        if self.loading:
            return
        self.reading = not self.reading
        self._apply_reading()
        self.ctx.play("bookmark")
        self.ctx.say(T("msg_reading_on") if self.reading else T("msg_reading_off"))

    def on_char(self, event):
        """In reading mode, tell the person why typing does nothing (at most every 4 seconds)."""
        if self.reading and not self.loading and not event.ControlDown() and event.GetKeyCode() >= 32:
            now = time.monotonic()
            if now - self._last_block_msg > 4:
                self._last_block_msg = now
                self.ctx.say(T("msg_reading_blocked"))
            return
        event.Skip()

    # ---------- loading ----------
    def _begin_large_load(self):
        """Read the file in a worker thread, then fill the box in pieces."""
        self.text.Hide()                   # a hidden box costs nothing while it is being filled
        self.text.Enable(False)
        self.status.Show()
        self.gauge.Show()
        self.panel.Layout()
        self._set_title(T("editor_title_loading", self.note_title))
        try:
            size_kb = max(1, self.storage.note_size(self.notebook, self.note_title) // 1024)
        except (StorageError, OSError):
            size_kb = 0
        self._set_status(T("msg_loading", size_kb), 0)
        self.ctx.say(T("msg_loading", size_kb))
        self.SetFocus()                    # Escape, F10 (menu: Close) and Alt+F4 work while loading
        self._t_step = time.monotonic()
        threading.Thread(target=self._read_worker, daemon=True).start()

    def _timed(self, step):
        """Seconds each loading step took (read, fill, show), for the tests and error reports."""
        now = time.monotonic()
        self.load_seconds[step] = round(now - self._t_step, 2)
        self._t_step = now

    def _read_worker(self):
        try:
            data = self.storage.read_note(self.notebook, self.note_title)
            data = data.replace("\r\n", "\n").replace("\r", "\n")
            chunks = textutil.split_chunks(data, CHUNK_CHARS)
            # Everything slow is prepared here, away from the window: the position tables
            # are built now, so the window never has to read the whole text back later.
            posmap = textutil.PosMap(data, plain=False)
            error = None
        except (StorageError, OSError) as exc:
            chunks, posmap, error = None, None, exc
        wx.CallAfter(self._on_read, chunks, posmap, error)

    def _on_read(self, chunks, posmap, error):
        if self._closed or self._cancel_load:
            return
        if error is not None:
            self.ctx.play("error")
            C.show_error(self, C.error_text(error))
            self._end(wx.ID_CANCEL)
            return
        self._timed("read")
        self._chunks = chunks
        self._ready_pm = posmap
        self._last_percent = -1
        self._total = sum(len(c) for c in chunks) or 1
        self._done_chars = 0
        self._next_milestone = 25
        self.text.ChangeValue("")
        # The hidden box still has its small first size. Laid out at that width and then
        # widened, the rich edit box wraps a large note twice, which took most of the time
        # (11 of 13 seconds for 2.6 million characters). So it gets its real width first.
        self.text.Show()
        self.panel.Layout()
        self.text.Hide()
        # Frozen, the box neither draws nor scrolls to the end after every piece (AppendText
        # does that otherwise, and it makes the rich edit box lay out the whole text each time).
        # No undo is recorded while it is filled: Ctrl+Z must never take the loaded text away.
        self.text.Freeze()
        _set_undo_limit(self.text, 0)
        wx.CallAfter(self._feed)

    def _feed(self):
        if self._closed or self._cancel_load:
            return
        try:
            if self._chunks:
                piece = self._chunks.pop(0)
                if self._done_chars == 0:
                    self.text.ChangeValue(piece)
                else:
                    self.text.AppendText(piece)
                self._done_chars += len(piece)
                percent = int(100 * self._done_chars / self._total)
                if percent != self._last_percent:
                    self._last_percent = percent
                    self._set_status(T("msg_loading_progress", percent), percent)
                if percent >= self._next_milestone and self._chunks:
                    self.ctx.say(T("msg_loading_progress", percent), False)
                    self._next_milestone += 25
                wx.CallAfter(self._feed)   # keys and the screen are handled in between
            else:
                self._timed("fill")
                self._finish_load()
        except RuntimeError:
            pass      # the window was closed while loading

    def _set_status(self, message, percent):
        self.status.SetLabel(message)
        self.gauge.SetValue(max(0, min(100, percent)))

    def _finish_load(self):
        """The text is in the box. Show it, give it the keyboard focus, and announce it.

        Nothing here reads the text back from the box (that is slow for big notes):
        the text and its position tables were prepared in the background thread."""
        self.loading = False
        if self.text.IsFrozen():
            self.text.Thaw()
        _set_undo_limit(self.text, UNDO_LIMIT)
        self._pm = self._ready_pm
        self._ready_pm = None
        self.modified = False
        self.status.Hide()
        self.gauge.Hide()
        self.text.Enable(True)
        self.text.Show()
        self.panel.Layout()
        self._after_loaded()
        self._timed("show")
        self.ctx.play("loaded")
        self.ctx.say(T("msg_loaded", self._pm.text.count("\n") + 1))
        wx.CallAfter(self._claim_focus)

    def _claim_focus(self):
        """Make sure the keyboard really is in the text box once the window has settled."""
        if self._closed or self.loading:
            return
        try:
            if not self.text.HasFocus():
                self.text.SetFocus()
        except RuntimeError:
            pass

    def on_activate(self, event):
        """Back from another program: the keyboard goes back into this window."""
        if event.GetActive() and not self._closed:
            if not self.IsEnabled():
                # A question or message is open over this note, and Windows activated the
                # locked note window instead (taskbar, Alt+Tab): bring the question forward.
                wx.CallAfter(C.raise_open_dialog, self)
            else:
                wx.CallAfter(self.restore_focus)
        event.Skip()

    def restore_focus(self):
        """Put the keyboard focus back in the text box (or on the window while loading),
        unless it is already somewhere in this window."""
        if self._closed:
            return
        try:
            focus = wx.Window.FindFocus()
            if self.contains(focus):
                return
            if self.loading:
                self.SetFocus()
            else:
                self.text.SetFocus()
        except RuntimeError:
            pass      # the window was closed meanwhile

    def contains(self, win):
        """True if `win` is this pane or a control in it."""
        while win is not None:
            if win is self:
                return True
            if win.IsTopLevel():
                return False
            win = win.GetParent()
        return False

    def _after_loaded(self):
        """Put the caret in the right place and give the text box the focus."""
        self._apply_reading()
        start = self._start
        value = self._value()
        self.text.SetFocus()
        if start["find"]:
            if self._find(False, announce=True, from_start=True):
                return
        if start["position"] is not None:
            self._set_caret(min(start["position"], len(value)))
        elif start["cursor_end"]:
            self._set_caret(len(value))
        else:
            self._set_caret(0)

    # ---------- caret helpers (the box counts UTF-16 units, and sometimes 2 per line break) ----------
    def _map(self):
        if self._pm is None:
            text = self.text.GetValue().replace("\r\n", "\n")
            self._pm = textutil.PosMap(text, plain=self._plain)
        return self._pm

    def _value(self):
        return self._map().text

    def _caret(self):
        return self._map().from_native(self.text.GetInsertionPoint())

    def _set_caret(self, index):
        self.text.SetInsertionPoint(self._map().to_native(index))
        self.text.ShowPosition(self.text.GetInsertionPoint())

    def _select(self, start, end):
        pm = self._map()
        a = pm.to_native(start)
        self.text.SetSelection(a, pm.to_native(end))
        self.text.ShowPosition(a)

    def _selection(self):
        pm = self._map()
        a, b = self.text.GetSelection()
        return pm.from_native(a), pm.from_native(b)

    # ---------- events ----------
    def on_text(self, event):
        if self.loading:           # filling the box: nothing to track
            event.Skip()
            return
        self._pm = None
        self._index = None
        if not self.modified:
            self.modified = True
            self._update_title()
        event.Skip()

    def on_timer(self, event):
        if self.modified and not self.loading and not self._autosaving:
            self._autosaving = True
            try:
                self.save(quiet=True)
            finally:
                self._autosaving = False

    def on_key(self, event):
        key = event.GetKeyCode()
        ctrl = event.ControlDown() and not event.AltDown()
        shift = event.ShiftDown()
        alt = event.AltDown()
        if ctrl and not shift and key == ord("W"):
            self.close_note()
            return
        if key == wx.WXK_ESCAPE and self.loading and not event.ControlDown() and not alt:
            self.close_note()               # Escape still stops loading a large note
            return
        if ctrl and shift and key == ord("T"):
            reopen = getattr(wx.GetApp(), "frame", None)
            if reopen is not None:
                reopen.on_reopen_closed()
            return
        if (key == wx.WXK_F10 and not ctrl and not alt) or key == wx.WXK_WINDOWS_MENU:
            self.show_menu()
            return
        if key == wx.WXK_F6 and not ctrl and not alt and hasattr(self.host, "focus_tree"):
            self.host.focus_tree()          # to the list of notes in the same window
            return
        if ctrl and key == wx.WXK_TAB and hasattr(self.host, "other_note"):
            self.host.other_note(self, -1 if shift else 1)
            return
        if self.loading:
            event.Skip()          # while loading only Escape, the menu and Alt+F4 work
            return
        if ctrl and key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
            self.done()
        elif ctrl and not shift and key == ord("S"):
            self.save()
        elif key == wx.WXK_F5 and not ctrl:
            self.insert_text(self.ctx.datetime_str())
        elif ctrl and not shift and key == ord("D"):
            self.insert_text(self.ctx.date_str())
        elif ctrl and not shift and key == ord("G"):
            self.go_to_line()
        elif ctrl and not shift and key == ord("F"):
            self.find_dialog(replace=False)
        elif ctrl and not shift and key == ord("H"):
            self.find_dialog(replace=True)
        elif key == wx.WXK_F3 and not ctrl:
            self.find_again(backwards=shift)
        elif ctrl and shift and key == ord("L"):
            self.list_all()
        elif ctrl and not shift and key == ord("I"):
            self.speak_info()
        elif ctrl and not shift and key == ord("R"):
            self.toggle_reading()
        elif ctrl and shift and key == ord("K"):
            self.delete_line()
        elif alt and not event.ControlDown() and not shift and key == wx.WXK_UP:
            self.move_line(-1)
        elif alt and not event.ControlDown() and not shift and key == wx.WXK_DOWN:
            self.move_line(1)
        elif ctrl and shift and key == ord("C"):
            self.copy_line()
        elif ctrl and shift and key == ord("A"):
            self.copy_all()
        elif ctrl and not shift and key == ord("B"):
            self.toggle_bookmark()
        elif key == wx.WXK_F2 and not ctrl:
            self.goto_bookmark(-1 if shift else 1)
        elif ctrl and shift and key == ord("B"):
            self.list_bookmarks()
        elif ctrl and key == wx.WXK_PAGEUP:
            self.go_neighbour(-1)
        elif ctrl and key == wx.WXK_PAGEDOWN:
            self.go_neighbour(1)
        else:
            event.Skip()

    def run_shortcut(self, name):
        """A shortcut the main window's menu caught while the keyboard was in this note."""
        if self.loading or self._closed:
            return
        if name == "find":
            self.find_dialog(replace=False)
        elif name == "insert_datetime":
            self.insert_text(self.ctx.datetime_str())
        elif name == "next_bookmark":
            self.goto_bookmark(1)
        elif name == "speak_info":
            self.speak_info()

    def close_note(self):
        """Close the note, asking about unsaved changes. Returns False if the person
        chose Cancel (or saving failed) and the note stays open."""
        if self._closed:
            return True
        if self.loading:
            self._cancel_load = True
            self._end(wx.ID_CANCEL)
            return True
        if self.modified:
            answer = C.ask_save_changes(self, T("ask_save_changes"), T("save_changes_title"))
            if answer == "cancel":
                wx.CallAfter(self.restore_focus)
                return False
            if answer == "save" and not self.save():
                return False
        self._finish(wx.ID_CANCEL)
        return True

    def on_close(self, event):
        """The window of a note in a window of its own is being closed (Alt+F4)."""
        if self._closed:
            event.Skip()
            return
        # a note that closes destroys its window itself (remove_note)
        if not self.close_note() and event.CanVeto():
            event.Veto()

    def _stop_timer(self):
        if self.timer is not None:
            self.timer.Stop()
            self.timer = None

    def _finish(self, code):
        if not self.loading:
            try:
                self.storage.set_position(self.notebook, self.note_title, self._caret())
            except Exception:
                pass
        self._end(code)

    def _end(self, code):
        """Close the window for good and tell the main window (which may refresh its tree
        or open the next note)."""
        if self._closed and self.result is not None:
            return
        self._closed = True
        self.result = code
        self._stop_timer()
        # what the main window needs to know, kept apart from the window that goes away
        info = SimpleNamespace(editor=self, key=self.key, result=code, goto=self.goto)
        if self.ctx.editors.get(self.key) is self:
            del self.ctx.editors[self.key]
        callback = self.on_closed
        self.host.remove_note(self)
        if callback is not None:
            wx.CallAfter(callback, info)

    @property
    def key(self):
        return (self.notebook, self.note_title)

    def bring_to_front(self):
        """Show this note again (it may be minimized or behind other programs)."""
        if self._closed:
            return
        self.host.show_note(self)
        wx.CallAfter(self.restore_focus)

    def search_for(self, find):
        """Find text (or find options from the search of all notes) from the top."""
        if self._closed or self.loading or not find:
            return
        if isinstance(find, dict):
            for key in ("query", "case", "word", "regex"):
                if key in find:
                    self.find_opts[key] = find[key]
        else:
            self.find_opts.update(query=find, case=False, word=False, regex=False)
        self.find_opts["special"] = None
        self._find(False, announce=True, from_start=True)

    def append_line(self, line):
        """Add a line at the end of the note (a quick note for today while today's note is
        open here), without moving the caret, and save quietly. Returns False if that is not
        possible right now (the note is still loading)."""
        if self._closed or self.loading:
            return False
        value = self._value()
        sep = "" if not value or value.endswith("\n") else "\n"
        a, b = self.text.GetSelection()
        self.text.AppendText(sep + line + "\n")
        self.text.SetSelection(a, b)
        self._pm = None
        self._index = None
        if not self.modified:
            self.modified = True
            self._update_title()
        self.save(quiet=True)
        return True

    # ---------- the note menu (replaces the Save / Save and done / Close buttons) ----------
    def show_menu(self, event=None):
        """A popup menu with every command, grouped in categories. Press F10, the Applications
        key or Shift+F10 in the note, or click with the right button, to open it; Escape closes
        the menu. It opens at the caret, or where the mouse clicked."""
        self._menu_event = event
        self._menu_actions = {}
        menu = wx.Menu()

        def add(target, key, shortcut, fn, check=None):
            label = T(key) + ("\t" + shortcut if shortcut else "")
            item_id = wx.NewIdRef()
            if check is None:
                target.Append(item_id, label)
            else:
                item = target.AppendCheckItem(item_id, label)
                item.Check(check)
            self._menu_actions[int(item_id)] = fn

        if self.loading:
            add(menu, "mn_close", "Esc", self._menu_close)
            self._popup(menu)
            return

        add(menu, "mn_save", "Ctrl+S", self.save)
        add(menu, "mn_done", "Ctrl+Enter", self.done)
        add(menu, "mn_close", "Ctrl+W", self._menu_close)
        menu.AppendSeparator()

        edit = wx.Menu()
        add(edit, "mn_undo", "Ctrl+Z", self.text.Undo)
        add(edit, "mn_redo", "Ctrl+Y", self.text.Redo)
        add(edit, "mn_cut", "Ctrl+X", self.text.Cut)
        add(edit, "mn_copy", "Ctrl+C", self.text.Copy)
        add(edit, "mn_paste", "Ctrl+V", self.text.Paste)
        add(edit, "mn_select_all", "Ctrl+A", self.text.SelectAll)
        add(edit, "mn_copy_line", "Ctrl+Shift+C", self.copy_line)
        add(edit, "mn_delete_line", "Ctrl+Shift+K", self.delete_line)
        add(edit, "mn_line_up", "Alt+Up", lambda: self.move_line(-1))
        add(edit, "mn_line_down", "Alt+Down", lambda: self.move_line(1))
        add(edit, "mn_copy_note", "Ctrl+Shift+A", self.copy_all)
        add(edit, "mn_ins_date", "Ctrl+D", lambda: self.insert_text(self.ctx.date_str()))
        add(edit, "mn_ins_datetime", "F5", lambda: self.insert_text(self.ctx.datetime_str()))
        menu.AppendSubMenu(edit, T("mn_edit"))

        search = wx.Menu()
        add(search, "mn_find", "Ctrl+F", lambda: self.find_dialog(False))
        add(search, "mn_find_next", "F3", lambda: self.find_again(False))
        add(search, "mn_find_prev", "Shift+F3", lambda: self.find_again(True))
        add(search, "mn_find_all", "Ctrl+Shift+L", self.list_all)
        add(search, "mn_replace", "Ctrl+H", lambda: self.find_dialog(True))
        add(search, "mn_goto", "Ctrl+G", self.go_to_line)
        menu.AppendSubMenu(search, T("mn_search"))

        marks = wx.Menu()
        add(marks, "mn_bm_toggle", "Ctrl+B", self.toggle_bookmark)
        add(marks, "mn_bm_next", "F2", lambda: self.goto_bookmark(1))
        add(marks, "mn_bm_prev", "Shift+F2", lambda: self.goto_bookmark(-1))
        add(marks, "mn_bm_list", "Ctrl+Shift+B", self.list_bookmarks)
        menu.AppendSubMenu(marks, T("mn_bookmarks"))

        go = wx.Menu()
        add(go, "mn_prev_note", "Ctrl+Page Up", lambda: self.go_neighbour(-1))
        add(go, "mn_next_note", "Ctrl+Page Down", lambda: self.go_neighbour(1))
        menu.AppendSubMenu(go, T("mn_go"))

        view = wx.Menu()
        add(view, "mn_reading", "Ctrl+R", self.toggle_reading, check=self.reading)
        add(view, "mn_where", "Ctrl+I", self.speak_info)
        menu.AppendSubMenu(view, T("mn_view"))
        self._popup(menu)

    def _popup(self, menu):
        self.text.PopupMenu(menu, ctxmenu.place(self.text, self._menu_event, None))
        menu.Destroy()
        wx.CallAfter(self._back_to_text)

    def _back_to_text(self):
        """After the menu closes, the keyboard goes back to the note (unless a command moved it)."""
        if self._closed or self.loading:
            return
        try:
            if self.FindFocus() in (None, self):
                self.text.SetFocus()
        except RuntimeError:
            pass

    def _on_menu(self, event):
        fn = self._menu_actions.get(event.GetId())
        if fn is not None:
            self._menu_pick = fn
            wx.CallAfter(self._run_menu_pick)  # run after the menu has fully closed

    def _run_menu_pick(self):
        fn, self._menu_pick = self._menu_pick, None
        if fn is None or self._closed:
            return
        try:
            fn()
        except RuntimeError:
            pass

    def _menu_close(self):
        self.close_note()

    # ---------- actions ----------
    def _may_write_rtf(self, quiet):
        """An RTF note made by another program (WordPad, Word ...) can hold bold text, colours
        or pictures. The editor keeps only the text, so ask once before the file is rewritten.
        Auto-save never rewrites such a file on its own."""
        if self._rtf_ok:
            return True
        try:
            foreign = self.storage.is_foreign_rtf(self.notebook, self.note_title)
        except (StorageError, OSError):
            foreign = False
        if foreign:
            if quiet:
                return False
            if not C.confirm(self, T("ask_rtf_plain"), T("save_changes_title"), default_no=False):
                self.text.SetFocus()
                return False
        self._rtf_ok = True
        return True

    def save(self, quiet=False):
        if not self._may_write_rtf(quiet):
            return False
        value = self._value()
        if len(value) > LARGE_NOTE_BYTES and not quiet:
            self.ctx.say(T("msg_saving_large"))
        try:
            self.storage.write_note(self.notebook, self.note_title, value)
        except (StorageError, OSError) as exc:
            self.ctx.play("error")
            # An autosave that keeps failing (file locked, drive gone) says so once,
            # not again every few minutes, until a save works again.
            if not (quiet and self._autosave_failed):
                C.show_error(self, C.error_text(exc))
            if quiet:
                self._autosave_failed = True
            return False
        self._autosave_failed = False
        self.modified = False
        self._update_title()
        self.ctx.play("autosave" if quiet else "save")
        if not quiet:
            self.ctx.say(T("msg_saved"))
        return True

    def done(self):
        if self.save():
            self._finish(wx.ID_OK)

    def insert_text(self, value):
        if self.reading:
            self.ctx.say(T("msg_reading_blocked"))
            return
        self.text.WriteText(value)
        self.ctx.say(T("msg_inserted", value))

    def speak_info(self):
        value = self._value()
        a, b = self._selection()
        if b > a:
            chunk = value[a:b]
            self.ctx.say(T("msg_selection", len(chunk.split()), len(chunk)))
            return
        caret = self._caret()
        line, col, total = textutil.line_col(value, caret)
        self.ctx.say(T("msg_position", line, total, col, textutil.percent(caret, len(value)),
                       len(value.split()), len(value)))

    def go_to_line(self):
        pm = self._map()
        line, total = pm.line_of(self._caret()), pm.line_count()
        answer = C.ask_text(self, T("goto_title"), T("goto_prompt", total), str(line))
        if answer is None:
            self.text.SetFocus()
            return
        try:
            number = int(answer.strip())
        except ValueError:
            self.ctx.say(T("msg_bad_number"))
            self.text.SetFocus()
            return
        self._jump_to_line(max(1, min(number, total)))

    def _jump_to_line(self, number):
        pm = self._map()
        value = pm.text
        index = pm.line_start(number)
        self._set_caret(index)
        start, end = textutil.line_bounds(value, index)
        self.ctx.say(T("msg_at_line", number, value[start:end] or T("msg_blank_line")))
        self.text.SetFocus()

    def copy_line(self):
        value = self._value()
        start, end = textutil.line_bounds(value, self._caret())
        line = value[start:end]
        if C.copy_to_clipboard(line):
            self.ctx.say(T("msg_line_copied", line) if line else T("msg_blank_line"))

    # ---------- line editing ----------
    def _line_text(self, index):
        value = self._value()
        start, end = textutil.line_bounds(value, index)
        return value[start:end]

    def _replace_range(self, start, end, new_text, caret):
        """Replace the text from `start` to `end` (one undo step) and put the caret at `caret`."""
        pm = self._map()
        a, b = pm.to_native(start), pm.to_native(end)
        if new_text:
            self.text.Replace(a, b, new_text)
        else:
            self.text.Remove(a, b)
        self._pm = None                    # the text changed: positions are worked out again
        self._set_caret(caret)

    def delete_line(self):
        """Control+Shift+K: delete the line the caret is on (Control+Z brings it back)."""
        if self.reading:
            self.ctx.say(T("msg_reading_blocked"))
            return
        value = self._value()
        start, end = textutil.line_bounds(value, self._caret())
        if end < len(value):
            cut_from, cut_to, caret = start, end + 1, start
        elif start > 0:
            cut_from, cut_to = start - 1, end      # the last line: its line break goes too
            caret = textutil.line_bounds(value, start - 1)[0]
        else:
            cut_from, cut_to, caret = start, end, start
        if cut_from == cut_to:
            self.ctx.play("wrap")
            self.ctx.say(T("msg_blank_line"))
            return
        self._replace_range(cut_from, cut_to, "", caret)
        line = self._line_text(self._caret())
        self.ctx.say(T("msg_line_deleted", line if line else T("msg_blank_line")))

    def move_line(self, step):
        """Alt+Up and Alt+Down: move the line the caret is on up or down by one line."""
        if self.reading:
            self.ctx.say(T("msg_reading_blocked"))
            return
        value = self._value()
        caret = self._caret()
        start, end = textutil.line_bounds(value, caret)
        column = caret - start
        line = value[start:end]
        if step < 0:
            if start == 0:
                self.ctx.play("wrap")
                self.ctx.say(T("msg_first_line"))
                return
            p_start, _p_end = textutil.line_bounds(value, start - 1)
            above = value[p_start:start - 1]
            self._replace_range(p_start, end, line + "\n" + above, p_start + column)
        else:
            if end >= len(value):
                self.ctx.play("wrap")
                self.ctx.say(T("msg_last_line"))
                return
            _n_start, n_end = textutil.line_bounds(value, end + 1)
            below = value[end + 1:n_end]
            self._replace_range(start, n_end, below + "\n" + line, start + len(below) + 1 + column)
        self.ctx.say(T("msg_line_moved_up" if step < 0 else "msg_line_moved_down",
                       line if line else T("msg_blank_line")))

    def copy_all(self):
        if C.copy_to_clipboard(self._value()):
            self.ctx.say(T("msg_all_copied"))

    # ---------- find ----------
    def _qname(self):
        """What to say for the current search: the name of a ready-made search, or the text."""
        special = self.find_opts.get("special")
        return special["label"] if special else self.find_opts["query"]

    def _pattern(self):
        o = self.find_opts
        try:
            return S.build_pattern(o["query"], o["case"], o["word"], o["regex"])
        except S.PatternError:
            self.ctx.play("error")
            self.ctx.say(T("msg_bad_pattern"))
            return None

    def find_dialog(self, replace=False):
        a, b = self._selection()
        value = self._value()
        if 0 < b - a <= 80 and "\n" not in value[a:b] and not self.find_opts["regex"]:
            self.find_opts["query"] = value[a:b]
        dlg = FindDialog(self, self.ctx, self.find_opts, replace)
        dlg.ShowModal()
        action, options = dlg.action, dlg.options()
        dlg.Destroy()
        self.text.SetFocus()
        if action is None or not options["query"]:
            return
        self.find_opts = options
        if action == "next":
            self._find(False)
        elif action == "prev":
            self._find(True)
        elif action == "all":
            self.list_all()
        elif action == "count":
            self.count()
        elif action == "replace":
            self.replace_current()
        elif action == "replace_all":
            self.replace_all()

    def find_again(self, backwards=False):
        if not self.find_opts["query"]:
            self.find_dialog()
            return
        self._find(backwards)

    def _match_index(self, pattern):
        """All matches of the search, found once per text and search (see MatchIndex)."""
        pm = self._map()
        idx = self._index
        if (idx is not None and idx.text is pm.text and idx.pattern.pattern == pattern.pattern
                and idx.pattern.flags == pattern.flags):
            return idx
        if len(pm.text) > INDEX_NOTICE_CHARS:
            self.ctx.say(T("msg_working"))
        with wx.BusyCursor():
            idx = S.MatchIndex(pm.text, pattern)
        self._index = idx
        return idx

    def _find(self, backwards, announce=True, from_start=False):
        pattern = self._pattern()
        if pattern is None:
            return False
        idx = self._match_index(pattern)
        value = idx.text
        a, b = self._selection()
        if from_start:
            i, wrapped = idx.next_after(0)
        elif backwards:
            i, wrapped = idx.prev_before(a)
        else:
            i, wrapped = idx.next_after(b)
        if i is None:
            self.ctx.play("search_none")
            if announce:
                self.ctx.say(T("msg_not_found", self._qname()))
            return False
        start, end = idx.span(i)
        self._select(start, end)
        self.ctx.play("wrap" if wrapped else "search_found")
        if announce:
            line = self._map().line_of(start)
            snippet = S.snippet_at(value, start) or T("msg_blank_line")
            if idx.complete:
                text = T("msg_match", idx.number(i), len(idx), line, snippet)
            else:
                text = T("msg_found", line, snippet)
            if wrapped:
                text = T("msg_wrapped_back" if backwards else "msg_wrapped") + " " + text
            self.ctx.say(text)
        return True

    def count(self):
        pattern = self._pattern()
        if pattern is None:
            return
        n = len(self._match_index(pattern))
        if n == 0:
            self.ctx.play("search_none")
            self.ctx.say(T("msg_not_found", self._qname()))
        else:
            self.ctx.play("search_found")
            self.ctx.say(T("msg_count", n, self._qname()))

    def list_all(self):
        if not self.find_opts["query"]:
            self.find_dialog()
            return
        pattern = self._pattern()
        if pattern is None:
            return
        idx = self._match_index(pattern)
        hits = idx.hits()
        if not hits:
            self.ctx.play("search_none")
            self.ctx.say(T("msg_not_found", self._qname()))
            self.text.SetFocus()
            return
        self.ctx.play("search_found")
        labels = [T("find_all_item", h.line, h.snippet or T("msg_blank_line")) for h in hits]
        index = C.ask_choice(self, T("find_all_title"),
                             T("find_all_prompt", len(idx), self._qname()), labels)
        self.text.SetFocus()
        if index is None:
            return
        hit = hits[index]
        self._select(hit.start, hit.end)
        self.ctx.say(T("msg_found", hit.line, hit.snippet or T("msg_blank_line")))

    # ---------- replace ----------
    def _expand(self, match, replacement):
        if self.find_opts["regex"]:
            return match.expand(replacement)
        return replacement

    def replace_current(self):
        if self.reading:
            self.ctx.say(T("msg_reading_blocked"))
            return
        pattern = self._pattern()
        if pattern is None:
            return
        value = self._value()
        a, b = self._selection()
        match = pattern.fullmatch(value, a, b) if b > a else None
        if match is not None:
            try:
                new = self._expand(match, self.find_opts["replacement"])
            except (S.re.error, IndexError):
                self.ctx.play("error")
                self.ctx.say(T("msg_bad_pattern"))
                return
            self.text.WriteText(new)
            self.ctx.say(T("msg_replaced", 1), False)
        self._find(False)

    def replace_all(self):
        if self.reading:
            self.ctx.say(T("msg_reading_blocked"))
            return
        pattern = self._pattern()
        if pattern is None:
            return
        value = self._value()
        try:
            new_value, n = S.replace_all(value, pattern, self.find_opts["replacement"],
                                         self.find_opts["regex"])
        except S.PatternError:
            self.ctx.play("error")
            self.ctx.say(T("msg_bad_pattern"))
            return
        if n == 0:
            self.ctx.play("search_none")
            self.ctx.say(T("msg_not_found", self._qname()))
            return
        if not C.confirm(self, T("ask_replace_all", n, self._qname(),
                                 self.find_opts["replacement"]), T("btn_replace_all"), default_no=False):
            self.text.SetFocus()
            return
        caret = min(self._caret(), len(new_value))
        self.ctx.say(T("msg_working"))
        # Replacing through the selection keeps Control+Z working (one undo step).
        self.text.SetSelection(0, self.text.GetLastPosition())
        self.text.WriteText(new_value)
        self._pm = textutil.PosMap(new_value, plain=self._plain)   # known: no read-back
        self._index = None
        self._set_caret(caret)
        self.ctx.play("create")
        self.ctx.say(T("msg_replaced", n))

    # ---------- bookmarks ----------
    def _bookmarks(self):
        try:
            return self.storage.get_bookmarks(self.notebook, self.note_title)
        except Exception:
            return []

    def toggle_bookmark(self):
        pm = self._map()
        value = pm.text
        line = pm.line_of(self._caret())
        try:
            added = self.storage.toggle_bookmark(self.notebook, self.note_title, line)
        except (StorageError, OSError) as exc:
            C.show_error(self, C.error_text(exc))
            return
        self.ctx.play("bookmark")
        if added:
            start, end = textutil.line_bounds(value, self._caret())
            self.ctx.say(T("msg_bm_added", line, value[start:end] or T("msg_blank_line")))
        else:
            self.ctx.say(T("msg_bm_removed", line))

    def goto_bookmark(self, step):
        marks = self._bookmarks()
        if not marks:
            self.ctx.play("search_none")
            self.ctx.say(T("msg_bm_none"))
            return
        pm = self._map()
        value = pm.text
        line = pm.line_of(self._caret())
        wrapped = False
        if step > 0:
            later = [m for m in marks if m > line]
            target = later[0] if later else marks[0]
            wrapped = not later
        else:
            earlier = [m for m in marks if m < line]
            target = earlier[-1] if earlier else marks[-1]
            wrapped = not earlier
        index = pm.line_start(target)
        self._set_caret(index)
        start, end = textutil.line_bounds(value, index)
        self.ctx.play("wrap" if wrapped else "bookmark")
        self.ctx.say(T("msg_bm_at", target, value[start:end] or T("msg_blank_line")))

    def list_bookmarks(self):
        marks = self._bookmarks()
        if not marks:
            self.ctx.play("search_none")
            self.ctx.say(T("msg_bm_none"))
            return
        pm = self._map()
        value = pm.text
        labels = []
        for m in marks:
            index = pm.line_start(m)
            start, end = textutil.line_bounds(value, index)
            labels.append(T("find_all_item", m, value[start:end].strip() or T("msg_blank_line")))
        index = C.ask_choice(self, T("bm_title"), T("bm_prompt", len(marks)), labels)
        self.text.SetFocus()
        if index is not None:
            self._jump_to_line(marks[index])

    # ---------- previous / next note ----------
    def go_neighbour(self, step):
        title = self.storage.neighbour_note(self.notebook, self.note_title, step,
                                                self.ctx.settings["sort_notes"])
        if title is None:
            self.ctx.play("wrap")
            self.ctx.say(T("msg_no_next_note") if step > 0 else T("msg_no_prev_note"))
            return
        if self.modified:
            answer = C.ask_save_changes(self, T("ask_save_changes"), T("save_changes_title"))
            if answer == "cancel":
                self.text.SetFocus()
                return
            if answer == "save" and not self.save():
                return
        self.goto = (self.notebook, title)
        self._finish(wx.ID_FORWARD)


class NoteFrame(wx.Frame):
    """A note in a window of its own (Settings, Notes: open notes in separate windows)."""

    def __init__(self, ctx, notebook, title, text, **kwargs):
        # No parent: an unowned window is never hidden or minimized together with the main
        # window, and Windows lists it in the taskbar and in Alt+Tab.
        super().__init__(None, title=T("editor_title", title), size=(780, 580))
        sizer = wx.BoxSizer(wx.VERTICAL)
        self.SetSizer(sizer)
        self.note = NotePanel(self, self, ctx, notebook, title, text, **kwargs)
        sizer.Add(self.note, 1, wx.EXPAND)
        self.Layout()
        main = wx.GetApp().GetTopWindow() if wx.GetApp() else None
        self.CentreOnScreen()
        if main is not None and main.IsShown() and not main.IsIconized():
            self.SetPosition(main.GetPosition() + wx.Point(30, 30))
        self.Bind(wx.EVT_CLOSE, self.note.on_close)
        self.Bind(wx.EVT_ACTIVATE, self.note.on_activate)

    # ----- host of the note -----
    def note_title_changed(self, note, text):
        self.SetTitle(text)

    def show_note(self, note):
        if self.IsIconized():
            self.Iconize(False)
        self.Show()
        self.Raise()

    def remove_note(self, note):
        self.Hide()
        self.Destroy()
