# -*- coding: utf-8 -*-
"""Search, deleted notes and settings windows."""
import threading
from datetime import datetime

import wx

from . import i18n
from . import search_tools as S
from . import ctxmenu
from . import ui_common as C
from .config import SOUND_KEYS
from .i18n import T
from .storage import StorageError, clean_name

SOUND_LABELS = {
    "create": "snd_create",
    "delete": "snd_delete",
    "open_note": "snd_open_note",
    "save": "snd_save",
    "browse_note": "snd_browse_note",
    "browse_notebook": "snd_browse_notebook",
    "search_found": "snd_search_found",
    "search_none": "snd_search_none",
    "autosave": "snd_autosave",
    "wrap": "snd_wrap",
    "bookmark": "snd_bookmark",
    "loaded": "snd_loaded",
    "error": "snd_error",
}


class FindDialog(wx.Dialog):
    """Find (and replace) inside a note.

    The window, in Tab order:
      Find what            an edit box that is always there and always editable
      (Replace with)       only in Replace
      Search mode          Normal text | Regular expression
      Match case, Whole word only
      Insert pattern...    the same menu as the Applications key in the Find what box
      Find next, Find previous, (Replace, Replace all), Cancel

    In the Find what box the Applications key, Shift+F10 or a right click opens a menu with
    the usual edit commands and "Insert regular expression": building blocks (any digit,
    start of line ...) and ready-made searches (number, date, email, Kannada word ...).
    The chosen pattern is put in at the cursor, next to whatever the person typed, and the
    search mode becomes "Regular expression" by itself. When that happens in normal-text
    mode, the text already typed is protected first (a dot stays a dot), so for example
    "page " + Number becomes the search  page \\d+ .

    After ShowModal(), `action` is None (cancelled) or one of next, prev, replace,
    replace_all; options() gives what was chosen.
    """

    MODES = ["normal", "regex"]

    def __init__(self, parent, ctx, opts, replace=False):
        super().__init__(parent, title=T("replace_title" if replace else "find_title"))
        self.ctx = ctx
        self.action = None
        self.replace_mode = replace
        self._actions = {}
        self._pick = None
        self._caret = None

        query = opts.get("query", "")
        regex = bool(opts.get("regex"))
        special = opts.get("special")
        if special:                       # a search saved by an older version of the dialog
            query = special.get("regex", query)
            regex = True

        sizer = wx.BoxSizer(wx.VERTICAL)
        label_q = wx.StaticText(self, label=T("find_what"))
        self.q = wx.TextCtrl(self, value=query, size=(460, -1), style=wx.TE_PROCESS_ENTER)
        sizer.Add(label_q, 0, wx.LEFT | wx.TOP, 10)
        sizer.Add(self.q, 0, wx.ALL | wx.EXPAND, 8)

        self.r = None
        if replace:
            label_r = wx.StaticText(self, label=T("replace_with"))
            self.r = wx.TextCtrl(self, value=opts.get("replacement", ""), size=(460, -1))
            sizer.Add(label_r, 0, wx.LEFT, 10)
            sizer.Add(self.r, 0, wx.ALL | wx.EXPAND, 8)

        label_m = wx.StaticText(self, label=T("find_mode"))
        self.mode = wx.Choice(self, choices=[T("mode_normal"), T("mode_regex")])
        self.mode.SetSelection(1 if regex else 0)
        sizer.Add(label_m, 0, wx.LEFT, 10)
        sizer.Add(self.mode, 0, wx.ALL | wx.EXPAND, 8)

        self.case = wx.CheckBox(self, label=T("opt_case"))
        self.case.SetValue(bool(opts.get("case")))
        self.word = wx.CheckBox(self, label=T("opt_word"))
        self.word.SetValue(bool(opts.get("word")))
        for box in (self.case, self.word):
            sizer.Add(box, 0, wx.LEFT | wx.TOP, 12)

        buttons = []
        self.btn_insert = wx.Button(self, label=T("btn_insert_pattern"))
        self.btn_insert.Bind(wx.EVT_BUTTON, lambda e: self.show_insert_menu(from_button=True))
        buttons.append(self.btn_insert)
        self.btn_next = self._button("next", "btn_find_next", buttons)
        self._button("prev", "btn_find_prev", buttons)
        if replace:
            self._button("replace", "btn_replace", buttons)
            self._button("replace_all", "btn_replace_all", buttons)
        cancel = wx.Button(self, wx.ID_CANCEL, T("cancel"))
        buttons.append(cancel)
        self.btn_next.SetDefault()
        sizer.Add(C.button_row(*buttons), 0, wx.ALIGN_RIGHT | wx.ALL, 8)
        C.finish(self, sizer)

        self.Bind(wx.EVT_MENU, self._on_menu)
        self.q.Bind(wx.EVT_TEXT_ENTER, lambda e: self._choose("next"))
        # Applications key, Shift+F10 and right click in the Find what box
        self.q.Bind(wx.EVT_CONTEXT_MENU, lambda e: self.show_insert_menu(from_button=False))
        self.mode.Bind(wx.EVT_CHOICE, self.on_mode)
        self.q.SetFocus()
        self.q.SelectAll()

    # ----- search mode -----
    def is_regex(self):
        return self.mode.GetSelection() == 1

    def on_mode(self, event):
        self.ctx.say(T("msg_mode", self.mode.GetStringSelection()), False)

    # ----- the insert menu -----
    def show_insert_menu(self, from_button):
        """Edit commands and every pattern that can be put into the Find what box."""
        from . import patterns
        self._caret = self.q.GetSelection()
        self._actions = {}
        menu = wx.Menu()

        def add(target, label, fn):
            item_id = wx.NewIdRef()
            target.Append(item_id, label)
            self._actions[int(item_id)] = fn

        if not from_button:
            add(menu, T("mn_undo"), self.q.Undo)
            add(menu, T("mn_cut"), self.q.Cut)
            add(menu, T("mn_copy"), self.q.Copy)
            add(menu, T("mn_paste"), self.q.Paste)
            add(menu, T("mn_select_all"), self.q.SelectAll)
            menu.AppendSeparator()
            inserts = wx.Menu()
            menu.AppendSubMenu(inserts, T("mn_insert_regex"))
        else:
            inserts = menu

        basic = wx.Menu()
        for key, regex in patterns.BASICS:
            add(basic, T("pt_" + key) + ("    " + regex if len(regex) <= 6 else ""),
                lambda k=key, rx=regex: self._insert(k, rx))
        inserts.AppendSubMenu(basic, T("pc_basic"))
        for cat, items in patterns.CATEGORIES:
            sub = wx.Menu()
            for key, regex, force_case in items:
                add(sub, T("pt_" + key),
                    lambda k=key, rx=regex, fc=force_case:
                    self._insert(k, "(?-i:" + rx + ")" if fc else rx))
            inserts.AppendSubMenu(sub, T("pc_" + cat))
        typed = wx.Menu()
        for key in patterns.TYPED_KEYS:
            add(typed, T("pt_" + key), lambda k=key: self._insert_typed(k))
        inserts.AppendSubMenu(typed, T("pc_typed"))

        if from_button:
            self.PopupMenu(menu, self.btn_insert.GetPosition())
        else:
            self.PopupMenu(menu, self.q.GetPosition())
        menu.Destroy()

    def _on_menu(self, event):
        fn = self._actions.get(event.GetId())
        if fn is not None:
            self._pick = fn
            wx.CallAfter(self._run_pick)       # run after the menu has fully closed

    def _run_pick(self):
        fn, self._pick = self._pick, None
        if fn is not None:
            try:
                fn()
            except RuntimeError:
                pass

    def _insert(self, key, regex):
        """Put a pattern into the Find what box where the cursor was and switch to
        regular-expression mode. A selection is replaced, except by "group", which
        puts brackets around it."""
        from .search_tools import escape_plain
        value = self.q.GetValue()
        start, end = self._caret if self._caret else (len(value), len(value))
        start, end = max(0, min(start, len(value))), max(0, min(end, len(value)))
        before, chosen, after = value[:start], value[start:end], value[end:]
        if not self.is_regex():
            # what was typed as plain text must keep meaning plain text
            before, chosen, after = escape_plain(before), escape_plain(chosen), escape_plain(after)
            self.mode.SetSelection(1)
            switched = True
        else:
            switched = False
        if key == "group":
            piece = "(" + chosen + ")"
        else:
            piece = regex
        self.q.ChangeValue(before + piece + after)
        self.q.SetFocus()
        self.q.SetInsertionPoint(len(before) + (len(piece) - 1 if key == "group" and not chosen
                                                 else len(piece)))
        self._caret = None
        message = T("msg_pattern_inserted", T("pt_" + key))
        if switched:
            message += " " + T("msg_mode", T("mode_regex"))
        self.ctx.say(message)

    def _insert_typed(self, key):
        from . import patterns
        answer = C.ask_text(self, T("pt_" + key), T("pi_" + key), "")
        if answer is None or not answer.strip():
            self.q.SetFocus()
            return
        self._insert(key, "(?:" + patterns.typed_regex(key, answer) + ")")

    # ----- buttons -----
    def _button(self, action, key, bucket):
        button = wx.Button(self, label=T(key))
        button.Bind(wx.EVT_BUTTON, lambda e, a=action: self._choose(a))
        bucket.append(button)
        return button

    def _choose(self, action):
        if not self.q.GetValue():
            self.ctx.say(T("msg_type_search"))
            self.q.SetFocus()
            return
        if self.is_regex():
            from . import search_tools as S
            try:
                S.build_pattern(self.q.GetValue(), self.case.GetValue(), self.word.GetValue(), True)
            except S.PatternError:
                self.ctx.play("error")
                self.ctx.say(T("msg_bad_pattern"))
                self.q.SetFocus()
                return
        self.action = action
        self.EndModal(wx.ID_OK)

    def options(self):
        regex = self.is_regex()
        return {"query": self.q.GetValue(), "case": self.case.GetValue(),
                "word": self.word.GetValue(), "regex": regex,
                "replacement": self.r.GetValue() if self.r is not None else "",
                "special": None, "custom": regex}


HISTORY_SIZE = 25


class SearchDialog(wx.Dialog):
    """Search the titles and text of all notes.

    In Tab order: Search for (with the search history), Clear history, Search in (titles and
    text / titles / text), Notebooks (all / only the selected one), Match case, Whole word
    only, Regular expression, Search, the results, Open, Close.
    The search runs in a background thread; a new search or closing the window stops it.
    Each result says how many times the text was found in that note."""
    WHERE = ["both", "titles", "text"]

    def __init__(self, parent, ctx, notebook=None):
        super().__init__(parent, title=T("search_title"), size=(700, 560),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        self.ctx = ctx
        self.notebook = notebook
        self.results = []
        self.chosen = None
        self.query = ""
        self._opts = {}
        self._closed = False
        self._busy = False
        self._generation = 0

        label_q = wx.StaticText(self, label=T("search_for"))
        # an edit box with the earlier searches: Up / Down arrow or Alt+Down to pick one
        self.q = wx.ComboBox(self, choices=list(ctx.settings["search_history"]),
                             style=wx.CB_DROPDOWN | wx.TE_PROCESS_ENTER)
        self.btn_clear = wx.Button(self, label=T("btn_clear_history"))
        self.btn_clear.Enable(bool(ctx.settings["search_history"]))
        label_w = wx.StaticText(self, label=T("search_in"))
        self.where = wx.Choice(self, choices=[T("search_both"), T("search_titles"), T("search_text")])
        self.where.SetSelection(0)
        label_s = wx.StaticText(self, label=T("search_scope"))
        scopes = [T("search_all_notebooks")]
        if notebook:
            scopes.append(T("search_one_notebook", notebook))
        self.scope = wx.Choice(self, choices=scopes)
        self.scope.SetSelection(0)
        self.case = wx.CheckBox(self, label=T("search_case"))
        self.word = wx.CheckBox(self, label=T("search_word"))
        self.regex = wx.CheckBox(self, label=T("search_regex"))
        self.btn_search = wx.Button(self, label=T("btn_search"))
        label_r = wx.StaticText(self, label=T("search_results"))
        self.list = wx.ListBox(self, style=wx.LB_SINGLE)
        self.btn_open = wx.Button(self, wx.ID_OK, T("btn_open"))
        self.btn_close = wx.Button(self, wx.ID_CANCEL, T("btn_close"))
        self.btn_open.SetDefault()

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label_q, 0, wx.LEFT | wx.TOP, 8)
        sizer.Add(self.q, 0, wx.ALL | wx.EXPAND, 8)
        sizer.Add(self.btn_clear, 0, wx.LEFT | wx.BOTTOM, 8)
        grid = wx.FlexGridSizer(2, 2, 6, 8)
        grid.AddGrowableCol(1)
        grid.Add(label_w, 0, wx.ALIGN_CENTER_VERTICAL)
        grid.Add(self.where, 1, wx.EXPAND)
        grid.Add(label_s, 0, wx.ALIGN_CENTER_VERTICAL)
        grid.Add(self.scope, 1, wx.EXPAND)
        sizer.Add(grid, 0, wx.LEFT | wx.RIGHT | wx.EXPAND, 8)
        checks = wx.BoxSizer(wx.HORIZONTAL)
        for box in (self.case, self.word, self.regex):
            checks.Add(box, 0, wx.ALL, 6)
        sizer.Add(checks, 0, wx.LEFT, 4)
        sizer.Add(self.btn_search, 0, wx.LEFT | wx.BOTTOM, 8)
        sizer.Add(label_r, 0, wx.LEFT, 8)
        sizer.Add(self.list, 1, wx.ALL | wx.EXPAND, 8)
        sizer.Add(C.button_row(self.btn_open, self.btn_close), 0, wx.ALIGN_RIGHT | wx.ALL, 5)
        self.SetSizer(sizer)
        self.CentreOnParent()

        self.q.Bind(wx.EVT_TEXT_ENTER, lambda e: self.do_search())
        self.btn_search.Bind(wx.EVT_BUTTON, lambda e: self.do_search())
        self.btn_clear.Bind(wx.EVT_BUTTON, self.on_clear_history)
        self.btn_open.Bind(wx.EVT_BUTTON, self.on_open)
        self.list.Bind(wx.EVT_LISTBOX_DCLICK, self.on_open)
        ctxmenu.for_list(self.list, lambda chosen: [
            (T("btn_open") + "\tEnter", lambda: self.on_open(None), chosen)], lambda: len(self.results))
        self.Bind(wx.EVT_WINDOW_DESTROY, self._on_destroy)
        self.Bind(wx.EVT_CLOSE, self._on_close)
        self.q.SetFocus()

    def _on_destroy(self, event):
        if event.GetEventObject() is self:
            self._closed = True
        event.Skip()

    def _on_close(self, event):
        self._closed = True            # a running search stops
        event.Skip()

    def find_options(self):
        """What to find in the opened note: the same text with the same options."""
        if not self._opts:
            return None
        return dict(self._opts)

    def do_search(self):
        """Search in a background thread so big notes cannot freeze the window. Starting a
        new search while one is running stops the old one."""
        query = self.q.GetValue()
        if not query.strip():
            self.ctx.say(T("msg_type_search"))
            self.q.SetFocus()
            return
        regex = self.regex.GetValue()
        if not regex:
            query = query.strip()
        opts = {"query": query, "case": self.case.GetValue(), "word": self.word.GetValue(),
                "regex": regex}
        try:
            S.build_pattern(query, opts["case"], opts["word"], regex)
        except S.PatternError:
            self.ctx.play("error")
            self.ctx.say(T("msg_bad_pattern"))
            self.q.SetFocus()
            return
        self.query = query
        self._opts = opts
        self._remember(query)
        where = self.WHERE[max(0, self.where.GetSelection())]
        notebook = self.notebook if self.scope.GetSelection() == 1 else None
        self._generation += 1
        generation = self._generation
        self._busy = True
        self.ctx.say(T("msg_searching"))

        def stop():
            return self._closed or generation != self._generation

        def work():
            try:
                found = self.ctx.storage.search(query, where, cancelled=stop, case=opts["case"],
                                                word=opts["word"], regex=regex, notebook=notebook)
                error = None
            except (StorageError, OSError, S.PatternError) as exc:
                found, error = [], exc
            wx.CallAfter(self._show_results, generation, found, error)

        threading.Thread(target=work, daemon=True).start()

    # ----- history -----
    def _remember(self, query):
        """Newest search first, no repeats, at most HISTORY_SIZE entries, saved at once."""
        history = [h for h in self.ctx.settings["search_history"] if h.casefold() != query.casefold()]
        history.insert(0, query)
        del history[HISTORY_SIZE:]
        self.ctx.settings["search_history"] = history
        self.ctx.settings.save()
        self.q.Set(history)
        self.q.ChangeValue(query)
        self.q.SetInsertionPointEnd()
        self.btn_clear.Enable(True)

    def on_clear_history(self, event):
        if not C.confirm(self, T("ask_clear_history"), T("btn_clear_history")):
            self.q.SetFocus()
            return
        value = self.q.GetValue()
        self.ctx.settings["search_history"] = []
        self.ctx.settings.save()
        self.q.Clear()
        self.q.ChangeValue(value)
        self.btn_clear.Enable(False)
        self.ctx.say(T("msg_history_cleared"))
        self.q.SetFocus()

    def _label(self, r):
        line = "%s, %s" % (r.notebook, r.title)
        if r.count:
            line += " (%s)" % (T("search_one_match") if r.count == 1 else T("search_matches", r.count))
        if r.snippet:
            line += ": " + r.snippet
        return line

    def _show_results(self, generation, found, error):
        if self._closed or generation != self._generation:
            return
        try:
            self._busy = False
            if error is not None:
                self.ctx.play("error")
                if isinstance(error, S.PatternError):
                    self.ctx.say(T("msg_bad_pattern"))
                else:
                    C.show_error(self, C.error_text(error))
                return
            self.results = found
            self.list.Set([self._label(r) for r in self.results])
            if self.results:
                self.ctx.play("search_found")
                self.list.SetSelection(0)
                self.list.SetFocus()
                count = len(self.results)
                message = T("msg_results_one") if count == 1 else T("msg_results_many", count)
                total = sum(r.count for r in self.results)
                if total > 1:
                    message += " " + T("msg_results_total", total)
                wx.CallLater(400, self._say_later, message)
            else:
                self.ctx.play("search_none")
                self.ctx.say(T("msg_results_none"))
                self.q.SetFocus()
        except RuntimeError:
            pass

    def _say_later(self, message):
        if not self._closed:
            self.ctx.say(message, False)

    def on_open(self, event):
        index = self.list.GetSelection()
        if index == wx.NOT_FOUND or index >= len(self.results):
            self.ctx.say(T("msg_nothing_selected"))
            return
        self.chosen = self.results[index]
        self._closed = True
        self.EndModal(wx.ID_OK)


class TrashDialog(wx.Dialog):
    def __init__(self, parent, ctx):
        super().__init__(parent, title=T("trash_title"), size=(660, 460),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        self.ctx = ctx
        self.items = []
        label = wx.StaticText(self, label=T("trash_label"))
        self.list = wx.ListBox(self, style=wx.LB_SINGLE)
        self.btn_restore = wx.Button(self, label=T("btn_restore"))
        self.btn_delete = wx.Button(self, label=T("btn_delete_forever"))
        self.btn_empty = wx.Button(self, label=T("btn_empty_trash"))
        self.btn_close = wx.Button(self, wx.ID_CANCEL, T("btn_close"))
        self.btn_restore.SetDefault()

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.ALL, 8)
        sizer.Add(self.list, 1, wx.LEFT | wx.RIGHT | wx.EXPAND, 8)
        sizer.Add(C.button_row(self.btn_restore, self.btn_delete, self.btn_empty, self.btn_close),
                  0, wx.ALIGN_RIGHT | wx.ALL, 5)
        self.SetSizer(sizer)
        self.CentreOnParent()

        self.btn_restore.Bind(wx.EVT_BUTTON, self.on_restore)
        self.btn_delete.Bind(wx.EVT_BUTTON, self.on_delete)
        self.btn_empty.Bind(wx.EVT_BUTTON, self.on_empty)
        ctxmenu.for_list(self.list, lambda chosen: [
            (T("btn_restore") + "\tEnter", lambda: self.on_restore(None), chosen),
            (T("btn_delete_forever"), lambda: self.on_delete(None), chosen), None,
            (T("btn_empty_trash"), lambda: self.on_empty(None), bool(self.items))], lambda: len(self.items))
        self.reload()
        self.list.SetFocus()

    def _label(self, item):
        when = item.deleted.replace("T", " ")
        try:
            when = self.ctx.datetime_str(datetime.fromisoformat(item.deleted))
        except ValueError:
            pass
        if item.kind == "note":
            return T("trash_note", item.title, item.notebook, when)
        return T("trash_notebook", item.notebook, when)

    def reload(self, keep=0):
        self.items = self.ctx.storage.list_trash()
        self.list.Clear()
        for item in self.items:
            self.list.Append(self._label(item))
        if self.items:
            self.list.SetSelection(min(keep, len(self.items) - 1))
        else:
            self.ctx.say(T("msg_trash_empty"))
        for button in (self.btn_restore, self.btn_delete, self.btn_empty):
            button.Enable(bool(self.items))

    def _selected(self):
        index = self.list.GetSelection()
        if index == wx.NOT_FOUND or index >= len(self.items):
            return None, 0
        return self.items[index], index

    def on_restore(self, event):
        item, index = self._selected()
        if item is None:
            return
        try:
            nb, title = self.ctx.storage.restore_trash(item.id)
        except (StorageError, OSError) as exc:
            C.show_error(self, C.error_text(exc))
            return
        self.ctx.play("create")
        self.ctx.say(T("msg_restored", title or nb))
        self.reload(index)
        self.list.SetFocus()

    def on_delete(self, event):
        item, index = self._selected()
        if item is None:
            return
        if not C.confirm(self, T("ask_delete_forever"), T("btn_delete_forever")):
            self.list.SetFocus()
            return
        self.ctx.storage.purge_trash(item.id)
        self.ctx.play("delete")
        self.reload(index)
        self.list.SetFocus()

    def on_empty(self, event):
        if not C.confirm(self, T("ask_empty_trash"), T("btn_empty_trash")):
            self.list.SetFocus()
            return
        self.ctx.storage.empty_trash()
        self.ctx.play("delete")
        self.reload()


class SettingsDialog(wx.Dialog):
    DATE_FORMATS = ["iso", "dmy", "long"]
    SORTS = ["name", "newest"]
    FORMATS = ["txt", "rtf"]
    AUTOSAVE = [0, 1, 2, 5, 10]

    def __init__(self, parent, ctx):
        super().__init__(parent, title=T("settings_title"),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
        self.ctx = ctx
        self.data_dir = ctx.settings["data_dir"]
        s = ctx.settings

        self.book = wx.Notebook(self)
        self._build_general(s)
        self._build_notes(s)
        self._build_sound(s)

        ok = wx.Button(self, wx.ID_OK, T("ok"))
        cancel = wx.Button(self, wx.ID_CANCEL, T("cancel"))
        ok.SetDefault()
        ok.Bind(wx.EVT_BUTTON, self.on_ok)

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.book, 1, wx.ALL | wx.EXPAND, 8)
        sizer.Add(C.button_row(ok, cancel), 0, wx.ALIGN_RIGHT | wx.ALL, 5)
        self.SetSizerAndFit(sizer)
        self.SetMinSize((560, 460))
        self.SetSize((620, 520))
        self.CentreOnParent()
        self.book.SetFocus()

    # ----- small layout helpers -----
    def _page(self, title):
        panel = wx.Panel(self.book)
        sizer = wx.BoxSizer(wx.VERTICAL)
        panel.SetSizer(sizer)
        self.book.AddPage(panel, title)
        return panel, sizer

    @staticmethod
    def _field(panel, sizer, text, control_factory):
        label = wx.StaticText(panel, label=text)
        control = control_factory()
        sizer.Add(label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        sizer.Add(control, 0, wx.ALL | wx.EXPAND, 6)
        return control

    @staticmethod
    def _check(panel, sizer, text, value):
        box = wx.CheckBox(panel, label=text)
        box.SetValue(bool(value))
        sizer.Add(box, 0, wx.ALL, 10)
        return box

    # ----- pages -----
    def _build_general(self, s):
        panel, sizer = self._page(T("tab_general"))

        self.lang = self._field(panel, sizer, T("set_language"), lambda: wx.Choice(
            panel, choices=[name for _code, name in i18n.LANGS]))
        codes = [code for code, _name in i18n.LANGS]
        self.lang.SetSelection(codes.index(s["language"]) if s["language"] in codes else 0)

        self.folder = self._field(panel, sizer, T("set_folder"), lambda: wx.TextCtrl(
            panel, value=self.data_dir, style=wx.TE_READONLY))
        browse = wx.Button(panel, label=T("btn_browse"))
        browse.Bind(wx.EVT_BUTTON, self.on_browse)
        sizer.Add(browse, 0, wx.LEFT | wx.BOTTOM, 10)

        self.daily = self._field(panel, sizer, T("set_daily_notebook"), lambda: wx.TextCtrl(
            panel, value=s["daily_notebook"]))

        now = datetime.now()
        examples = {"iso": now.strftime("%Y-%m-%d"), "dmy": now.strftime("%d-%m-%Y"),
                    "long": now.strftime("%d %b %Y")}
        self.date_format = self._field(panel, sizer, T("set_date_format"), lambda: wx.Choice(
            panel, choices=[examples[k] for k in self.DATE_FORMATS]))
        self.date_format.SetSelection(self.DATE_FORMATS.index(s["date_format"])
                                      if s["date_format"] in self.DATE_FORMATS else 0)

        self.time24 = self._check(panel, sizer, T("set_time24"), s["time_24h"])
        self.open_today = self._check(panel, sizer, T("set_open_today"), s["open_today_on_start"])
        self.hotkey = self._check(panel, sizer, T("set_hotkey"), s["global_hotkey"])

    def _build_notes(self, s):
        panel, sizer = self._page(T("tab_notes"))

        self.sort = self._field(panel, sizer, T("set_sort"), lambda: wx.Choice(
            panel, choices=[T("sort_name"), T("sort_newest")]))
        self.sort.SetSelection(self.SORTS.index(s["sort_notes"]) if s["sort_notes"] in self.SORTS else 0)

        self.note_format = self._field(panel, sizer, T("set_note_format"), lambda: wx.Choice(
            panel, choices=[T("format_txt"), T("format_rtf")]))
        self.note_format.SetSelection(self.FORMATS.index(s["note_format"])
                                      if s["note_format"] in self.FORMATS else 0)

        self.confirm_delete = self._check(panel, sizer, T("set_confirm_delete"), s["confirm_delete"])
        self.cursor_end = self._check(panel, sizer, T("set_cursor_end"), s["cursor_at_end"])
        self.remember = self._check(panel, sizer, T("set_remember"), s["remember_position"])
        self.quick_stamp = self._check(panel, sizer, T("set_quick_stamp"), s["quick_timestamp"])
        self.reading_default = self._check(panel, sizer, T("set_reading_default"), s["open_reading_mode"])
        self.note_windows = self._check(panel, sizer, T("set_note_windows"), s["note_windows"])

        labels = [T("autosave_off"), T("autosave_1")] + [T("autosave_n", n) for n in self.AUTOSAVE[2:]]
        self.autosave = self._field(panel, sizer, T("set_autosave"), lambda: wx.Choice(panel, choices=labels))
        minutes = s["autosave_minutes"]
        self.autosave.SetSelection(self.AUTOSAVE.index(minutes) if minutes in self.AUTOSAVE else 0)

        self.font_size = self._field(panel, sizer, T("set_font_size"), lambda: wx.SpinCtrl(
            panel, value=str(s["font_size"]), min=8, max=48, initial=s["font_size"]))

    def _build_sound(self, s):
        panel, sizer = self._page(T("tab_sound"))
        self.speak = self._check(panel, sizer, T("set_speak"), s["speak"])
        self.sounds = self._check(panel, sizer, T("set_sounds"), s["sounds"])
        self.volume = self._field(panel, sizer, T("set_volume"), lambda: wx.SpinCtrl(
            panel, value=str(s["sound_volume"]), min=10, max=100, initial=s["sound_volume"]))
        self.sound_list = self._field(panel, sizer, T("set_sound_list"), lambda: wx.CheckListBox(
            panel, choices=[T(SOUND_LABELS[k]) for k in SOUND_KEYS]))
        for i, key in enumerate(SOUND_KEYS):
            self.sound_list.Check(i, bool(s["sounds_enabled"].get(key, True)))
        if SOUND_KEYS:
            self.sound_list.SetSelection(0)
        ctxmenu.for_ticks(self.sound_list, [(T("btn_test_sound"), lambda: self.on_test_sound(None))])
        test = wx.Button(panel, label=T("btn_test_sound"))
        test.Bind(wx.EVT_BUTTON, self.on_test_sound)
        sizer.Add(test, 0, wx.LEFT | wx.BOTTOM, 10)

    # ----- events -----
    def on_browse(self, event):
        dlg = wx.DirDialog(self, T("choose_folder"), defaultPath=self.data_dir,
                           style=wx.DD_DEFAULT_STYLE)
        if dlg.ShowModal() == wx.ID_OK:
            self.data_dir = dlg.GetPath()
            self.folder.SetValue(self.data_dir)
        dlg.Destroy()

    def on_test_sound(self, event):
        index = self.sound_list.GetSelection()
        if index != wx.NOT_FOUND:
            settings = self.ctx.settings
            saved = settings["sound_volume"]
            settings["sound_volume"] = self.volume.GetValue()     # let the person hear the new level
            try:
                self.ctx.sounds.play(SOUND_KEYS[index], force=True)
            finally:
                settings["sound_volume"] = saved

    def on_ok(self, event):
        try:
            daily = clean_name(self.daily.GetValue())
        except StorageError as exc:
            C.show_error(self, C.error_text(exc))
            self.daily.SetFocus()
            return
        s = self.ctx.settings
        if self.data_dir != s["data_dir"]:
            try:
                self.ctx.set_data_dir(self.data_dir)
            except OSError as exc:
                C.show_error(self, T("err_folder", str(exc)))
                return
        s["language"] = i18n.LANGS[self.lang.GetSelection()][0]
        s["daily_notebook"] = daily
        s["date_format"] = self.DATE_FORMATS[self.date_format.GetSelection()]
        s["time_24h"] = self.time24.GetValue()
        s["open_today_on_start"] = self.open_today.GetValue()
        s["global_hotkey"] = self.hotkey.GetValue()
        s["sort_notes"] = self.SORTS[max(0, self.sort.GetSelection())]
        self.ctx.set_note_format(self.FORMATS[max(0, self.note_format.GetSelection())])
        s["confirm_delete"] = self.confirm_delete.GetValue()
        s["cursor_at_end"] = self.cursor_end.GetValue()
        s["remember_position"] = self.remember.GetValue()
        s["quick_timestamp"] = self.quick_stamp.GetValue()
        s["autosave_minutes"] = self.AUTOSAVE[self.autosave.GetSelection()]
        s["font_size"] = self.font_size.GetValue()
        s["open_reading_mode"] = self.reading_default.GetValue()
        s["note_windows"] = self.note_windows.GetValue()
        s["sound_volume"] = max(10, min(100, self.volume.GetValue()))
        s["speak"] = self.speak.GetValue()
        s["sounds"] = self.sounds.GetValue()
        s["sounds_enabled"] = {key: self.sound_list.IsChecked(i) for i, key in enumerate(SOUND_KEYS)}
        s.save()
        i18n.set_language(s["language"])
        event.Skip()
