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
"""
import threading
import time

import wx

from . import search_tools as S
from . import textutil
from . import ui_common as C
from .i18n import T
from .storage import LARGE_NOTE_BYTES, StorageError
from .ui_dialogs import FindDialog

CHUNK_CHARS = 400000          # how much text is put into the (hidden) box in one step
NUMBER_LIMIT = 3000000        # above this many characters "match 3 of 17" is skipped (too slow)


class NoteEditor(wx.Dialog):
    def __init__(self, parent, ctx, notebook, title, text, find_text=None, cursor_end=True,
                 position=None, reading=False):
        """`text` is the note text, or None for a large note that must be loaded in the background."""
        super().__init__(parent, title=T("editor_title", title), size=(780, 580),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER | wx.MAXIMIZE_BOX)
        self.ctx = ctx
        self.notebook = notebook
        self.note_title = title
        self.modified = False
        self.reading = reading
        self.loading = text is None
        self.goto = None                   # (notebook, title) when the person asked for another note
        self.timer = None
        self._closed = False
        self._cancel_load = False
        self._pm = None                    # PosMap: cached text + position conversion, cleared on every change
        self._plain = False                # the rich box is used for every note: it has the
                                           # keys screen reader users know (Ctrl+Shift+Down ...)
        self._menu_actions = {}
        self._menu_pick = None
        self._last_block_msg = 0.0
        self._rtf_ok = False               # the person agreed to save an RTF from another program as plain RTF
        self.find_opts = {"query": find_text or "", "case": False, "word": False,
                          "regex": False, "replacement": "", "special": None, "custom": False}
        self._start = dict(find_text=find_text, cursor_end=cursor_end, position=position)

        label = wx.StaticText(self, label=T("editor_label"))
        self.text = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_RICH2)
        try:
            self.text.SetMaxLength(0)      # no 32 KB limit
        except Exception:
            pass
        font = self.text.GetFont()
        font.SetPointSize(ctx.settings["font_size"])
        self.text.SetFont(font)

        self.status = wx.StaticText(self, label="")
        self.gauge = wx.Gauge(self, range=100, size=(-1, 14))
        self.status.Hide()
        self.gauge.Hide()

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.ALL, 8)
        sizer.Add(self.text, 1, wx.LEFT | wx.RIGHT | wx.EXPAND, 8)
        sizer.Add(self.status, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        sizer.Add(self.gauge, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 8)
        self.SetSizer(sizer)
        self.CentreOnParent()

        self.text.Bind(wx.EVT_TEXT, self.on_text)
        self.text.Bind(wx.EVT_CHAR, self.on_char)
        self.text.Bind(wx.EVT_CONTEXT_MENU, lambda e: self.show_menu())
        self.Bind(wx.EVT_CONTEXT_MENU, lambda e: self.show_menu())
        self.Bind(wx.EVT_MENU, self._on_menu)
        self.Bind(wx.EVT_CLOSE, self.on_close)
        self.Bind(wx.EVT_CHAR_HOOK, self.on_key)
        self.Bind(wx.EVT_ACTIVATE, self.on_activate)

        minutes = ctx.settings["autosave_minutes"]
        if minutes:
            self.timer = wx.Timer(self)
            self.Bind(wx.EVT_TIMER, self.on_timer, self.timer)
            self.timer.Start(minutes * 60 * 1000)

        if self.loading:
            self._begin_large_load()
        else:
            self.text.ChangeValue(text)
            self._after_loaded()

    # ---------- titles and mode ----------
    def _update_title(self):
        if self.modified:
            key = "editor_title_modified"
        elif self.reading:
            key = "editor_title_reading"
        else:
            key = "editor_title"
        self.SetTitle(T(key, self.note_title))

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
        self.Layout()
        self.SetTitle(T("editor_title_loading", self.note_title))
        try:
            size_kb = max(1, self.ctx.storage.note_size(self.notebook, self.note_title) // 1024)
        except (StorageError, OSError):
            size_kb = 0
        self._set_status(T("msg_loading", size_kb), 0)
        self.ctx.say(T("msg_loading", size_kb))
        self.SetFocus()                    # Escape, F10 (menu: Close) and Alt+F4 work while loading
        threading.Thread(target=self._read_worker, daemon=True).start()

    def _read_worker(self):
        try:
            data = self.ctx.storage.read_note(self.notebook, self.note_title)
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
            self._closed = True
            self._stop_timer()
            self.EndModal(wx.ID_CANCEL)
            return
        self._chunks = chunks
        self._ready_pm = posmap
        self._last_percent = -1
        self._total = sum(len(c) for c in chunks) or 1
        self._done_chars = 0
        self._next_milestone = 25
        self.text.ChangeValue("")
        wx.CallLater(1, self._feed)

    def _feed(self):
        if self._closed or self._cancel_load:
            return
        try:
            if self._chunks:
                piece = self._chunks.pop(0)
                self.text.AppendText(piece)
                self._done_chars += len(piece)
                percent = int(100 * self._done_chars / self._total)
                if percent != self._last_percent:
                    self._last_percent = percent
                    self._set_status(T("msg_loading_progress", percent), percent)
                if percent >= self._next_milestone and self._chunks:
                    self.ctx.say(T("msg_loading_progress", percent), False)
                    self._next_milestone += 25
                wx.CallLater(1, self._feed)
            else:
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
        self._pm = self._ready_pm
        self._ready_pm = None
        self.modified = False
        self.status.Hide()
        self.gauge.Hide()
        self.text.Enable(True)
        self.text.Show()
        self.Layout()
        self._after_loaded()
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
            wx.CallAfter(self.restore_focus)
        event.Skip()

    def restore_focus(self):
        """Put the keyboard focus back in the text box (or on the window while loading),
        unless it is already somewhere in this window."""
        if self._closed:
            return
        try:
            focus = wx.Window.FindFocus()
            if focus is not None and focus.GetTopLevelParent() is self:
                return
            if self.loading:
                self.SetFocus()
            else:
                self.text.SetFocus()
        except RuntimeError:
            pass      # the window was closed meanwhile

    def _after_loaded(self):
        """Put the caret in the right place and give the text box the focus."""
        self._apply_reading()
        start = self._start
        value = self._value()
        self.text.SetFocus()
        if start["find_text"]:
            self.find_opts["query"] = start["find_text"]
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
        if not self.modified:
            self.modified = True
            self._update_title()
        event.Skip()

    def on_timer(self, event):
        if self.modified and not self.loading:
            self.save(quiet=True)

    def on_key(self, event):
        key = event.GetKeyCode()
        ctrl = event.ControlDown() and not event.AltDown()
        shift = event.ShiftDown()
        alt = event.AltDown()
        if key == wx.WXK_ESCAPE and not event.ControlDown() and not alt and not shift:
            self.Close()
            return
        if (key == wx.WXK_F10 and not ctrl and not alt) or key == wx.WXK_WINDOWS_MENU:
            self.show_menu()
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

    def on_close(self, event):
        if self.loading:
            self._cancel_load = True
            self._closed = True
            self._stop_timer()
            self.EndModal(wx.ID_CANCEL)
            return
        if self.modified:
            answer = C.ask_save_changes(self, T("ask_save_changes"), T("save_changes_title"))
            if answer == "cancel":
                if event.CanVeto():
                    event.Veto()
                return
            if answer == "save" and not self.save():
                if event.CanVeto():
                    event.Veto()
                return
        self._finish(wx.ID_CANCEL)

    def _stop_timer(self):
        if self.timer is not None:
            self.timer.Stop()
            self.timer = None

    def _finish(self, code):
        self._closed = True
        self._stop_timer()
        if not self.loading:
            try:
                self.ctx.storage.set_position(self.notebook, self.note_title, self._caret())
            except Exception:
                pass
        self.EndModal(code)

    # ---------- the note menu (replaces the Save / Save and done / Close buttons) ----------
    def show_menu(self):
        """A popup menu with every command, grouped in categories. Press F10, the Applications
        key or Shift+F10 in the note to open it; Escape closes the menu."""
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
            add(menu, "mn_close", "Esc", self.Close)
            self._popup(menu)
            return

        add(menu, "mn_save", "Ctrl+S", self.save)
        add(menu, "mn_done", "Ctrl+Enter", self.done)
        add(menu, "mn_close", "Esc", self.Close)
        menu.AppendSeparator()

        edit = wx.Menu()
        add(edit, "mn_undo", "Ctrl+Z", self.text.Undo)
        add(edit, "mn_cut", "Ctrl+X", self.text.Cut)
        add(edit, "mn_copy", "Ctrl+C", self.text.Copy)
        add(edit, "mn_paste", "Ctrl+V", self.text.Paste)
        add(edit, "mn_select_all", "Ctrl+A", self.text.SelectAll)
        add(edit, "mn_copy_line", "Ctrl+Shift+C", self.copy_line)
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
        self.PopupMenu(menu, wx.Point(24, 24))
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

    # ---------- actions ----------
    def _may_write_rtf(self, quiet):
        """An RTF note made by another program (WordPad, Word ...) can hold bold text, colours
        or pictures. The editor keeps only the text, so ask once before the file is rewritten.
        Auto-save never rewrites such a file on its own."""
        if self._rtf_ok:
            return True
        try:
            foreign = self.ctx.storage.is_foreign_rtf(self.notebook, self.note_title)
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
            self.ctx.storage.write_note(self.notebook, self.note_title, value)
        except (StorageError, OSError) as exc:
            self.ctx.play("error")
            C.show_error(self, C.error_text(exc))
            return False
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
        value = self._value()
        line, _col, total = textutil.line_col(value, self._caret())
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
        value = self._value()
        index = textutil.index_of_line(value, number)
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

    def _find(self, backwards, announce=True, from_start=False):
        pattern = self._pattern()
        if pattern is None:
            return False
        value = self._value()
        a, b = self._selection()
        if from_start:
            match, wrapped = S.find_next(value, pattern, 0)
        elif backwards:
            match, wrapped = S.find_prev(value, pattern, a)
        else:
            match, wrapped = S.find_next(value, pattern, b)
        if match is None:
            self.ctx.play("search_none")
            if announce:
                self.ctx.say(T("msg_not_found", self._qname()))
            return False
        self._select(match.start(), match.end())
        self.ctx.play("wrap" if wrapped else "search_found")
        if announce:
            line, _c, _t = textutil.line_col(value, match.start())
            snippet = S.snippet_at(value, match.start()) or T("msg_blank_line")
            if len(value) <= NUMBER_LIMIT:
                number, total = S.match_number(value, pattern, match)
                text = T("msg_match", number, total, line, snippet)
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
        n = S.count_matches(self._value(), pattern)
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
        value = self._value()
        hits = S.find_all(value, pattern)
        if not hits:
            self.ctx.play("search_none")
            self.ctx.say(T("msg_not_found", self._qname()))
            self.text.SetFocus()
            return
        self.ctx.play("search_found")
        labels = [T("find_all_item", h.line, h.snippet or T("msg_blank_line")) for h in hits]
        index = C.ask_choice(self, T("find_all_title"),
                             T("find_all_prompt", len(hits), self._qname()), labels)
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
        self._pm = None
        self._set_caret(caret)
        self.ctx.play("create")
        self.ctx.say(T("msg_replaced", n))

    # ---------- bookmarks ----------
    def _bookmarks(self):
        try:
            return self.ctx.storage.get_bookmarks(self.notebook, self.note_title)
        except Exception:
            return []

    def toggle_bookmark(self):
        value = self._value()
        line, _c, _t = textutil.line_col(value, self._caret())
        try:
            added = self.ctx.storage.toggle_bookmark(self.notebook, self.note_title, line)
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
        value = self._value()
        line, _c, _t = textutil.line_col(value, self._caret())
        wrapped = False
        if step > 0:
            later = [m for m in marks if m > line]
            target = later[0] if later else marks[0]
            wrapped = not later
        else:
            earlier = [m for m in marks if m < line]
            target = earlier[-1] if earlier else marks[-1]
            wrapped = not earlier
        index = textutil.index_of_line(value, target)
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
        value = self._value()
        labels = []
        for m in marks:
            index = textutil.index_of_line(value, m)
            start, end = textutil.line_bounds(value, index)
            labels.append(T("find_all_item", m, value[start:end].strip() or T("msg_blank_line")))
        index = C.ask_choice(self, T("bm_title"), T("bm_prompt", len(marks)), labels)
        self.text.SetFocus()
        if index is not None:
            self._jump_to_line(marks[index])

    # ---------- previous / next note ----------
    def go_neighbour(self, step):
        title = self.ctx.storage.neighbour_note(self.notebook, self.note_title, step,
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
