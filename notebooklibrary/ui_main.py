# -*- coding: utf-8 -*-
"""The main window: a tree of notebooks and notes, and the open notes as tabs beside it.

One window holds everything, so Alt+Tab lists Notebook Library once:
  * F6 moves between the list of notes and the open note,
  * Control+Tab and Control+Shift+Tab go to the next and previous open note,
  * Escape or Control+W closes the note.
In Settings, Notes, notes can open in windows of their own instead (as before 2.5)."""
import os
import subprocess
from datetime import datetime

import wx

from . import ui_common as C
from .config import APP_NAME, APP_VERSION
from .i18n import T
from .storage import LARGE_NOTE_BYTES, StorageError, clean_name
from .ui_dialogs import SearchDialog, SettingsDialog, TrashDialog
from .ui_editor import NoteFrame, NotePanel

HOTKEY_ID = 1


def _editor_closed(info):
    """Called after a note window has closed. The main window may have been rebuilt since
    the note was opened (for example after the language changed), so ask the app for it."""
    app = wx.GetApp()
    frame = getattr(app, "frame", None) if app else None
    if frame is not None:
        try:
            frame.on_editor_closed(info)
        except RuntimeError:
            pass


def _wordpad_path():
    """WordPad is missing from newer Windows 11 builds, so the menu only offers it if present."""
    base = os.environ.get("ProgramFiles", r"C:\Program Files")
    return os.path.join(base, "Windows NT", "Accessories", "wordpad.exe")


class MainFrame(wx.Frame):
    def __init__(self, ctx, select=None):
        super().__init__(None, title=APP_NAME, size=(720, 540))
        self.ctx = ctx
        self._loading = False
        self._modal_depth = 0
        self._hotkey_ok = False
        self._closing = False
        self._details_timer = None
        self._tab_index = {}               # where a closed tab was, for the next note

        self._build_menu()
        self._build_ui()
        self.Bind(wx.EVT_CLOSE, self.on_close)
        self.Bind(wx.EVT_HOTKEY, self.on_hotkey)
        self.Bind(wx.EVT_CHAR_HOOK, self.on_key)
        self.Centre()
        self.refresh_tree(select)
        self.register_hotkey()
        self.tree.SetFocus()

    # ================= building =================
    def _add(self, menu, key, accel, handler):
        label = T(key) + ("\t" + accel if accel else "")
        item = menu.Append(wx.ID_ANY, label)
        self.Bind(wx.EVT_MENU, handler, item)
        return item

    def _build_menu(self):
        bar = wx.MenuBar()

        f = wx.Menu()
        self._add(f, "menu_today", "Ctrl+T", self.on_today)
        self._add(f, "menu_quick", "Ctrl+Q", self.on_quick_note)
        self._add(f, "menu_reopen", "Ctrl+Shift+T", self.on_reopen_closed)
        self._add(f, "menu_open_rtf", "Ctrl+O", self.on_open_rtf)
        f.AppendSeparator()
        self._add(f, "menu_export_all", "Ctrl+E", self.on_export_all)
        self._add(f, "menu_export_notebook", "", self.on_export_notebook)
        self._add(f, "menu_export_note", "", self.on_export_note)
        self._add(f, "menu_import", "Ctrl+I", self.on_import)
        self._add(f, "menu_open_folder", "", self.on_open_folder)
        f.AppendSeparator()
        self._add(f, "menu_exit", "Alt+F4", lambda e: self.Close())
        bar.Append(f, T("menu_file"))

        n = wx.Menu()
        self._add(n, "menu_open", "", self.on_open_selected)
        self._add(n, "menu_new_note", "Ctrl+N", self.on_new_note)
        self._add(n, "menu_new_notebook", "Ctrl+Shift+N", self.on_new_notebook)
        self._add(n, "menu_rename", "F2", self.on_rename)
        self._add(n, "menu_move", "Ctrl+M", self.on_move)
        self._add(n, "menu_delete", "Delete", self.on_delete)
        n.AppendSeparator()
        self._add(n, "menu_trash", "Ctrl+Shift+D", self.on_trash)
        bar.Append(n, T("menu_note"))

        t = wx.Menu()
        self._add(t, "menu_search", "Ctrl+F", self.on_search)
        self._add(t, "menu_refresh", "F5", self.on_refresh)
        self._add(t, "menu_settings", "Ctrl+,", self.on_settings)
        bar.Append(t, T("menu_tools"))

        h = wx.Menu()
        self._add(h, "menu_help", "F1", self.on_help)
        self._add(h, "menu_shortcuts", "Shift+F1", self.on_shortcuts)
        self._add(h, "menu_about", "", self.on_about)
        bar.Append(h, T("menu_help_menu"))

        self.SetMenuBar(bar)

    def _build_ui(self):
        panel = wx.Panel(self)
        label_tree = wx.StaticText(panel, label=T("tree_label"))
        self.tree = wx.TreeCtrl(panel, style=wx.TR_DEFAULT_STYLE | wx.TR_HIDE_ROOT | wx.TR_SINGLE)
        label_info = wx.StaticText(panel, label=T("details_label"))
        self.info = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2,
                                size=(-1, 110))
        C.fast_rich_text(self.info)
        self.btn_today = wx.Button(panel, label=T("btn_today"))
        self.btn_quick = wx.Button(panel, label=T("btn_quick"))
        self.btn_exit = wx.Button(panel, label=T("btn_exit"))

        font = self.tree.GetFont()
        font.SetPointSize(max(10, self.ctx.settings["font_size"]))
        self.tree.SetFont(font)

        # the open notes: one tab each, shown when the first note opens
        self.tabs = wx.Notebook(panel)
        self.tabs.Hide()

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label_tree, 0, wx.LEFT | wx.TOP, 8)
        sizer.Add(self.tree, 1, wx.ALL | wx.EXPAND, 8)
        sizer.Add(label_info, 0, wx.LEFT, 8)
        sizer.Add(self.info, 0, wx.ALL | wx.EXPAND, 8)
        sizer.Add(C.button_row(self.btn_today, self.btn_quick, self.btn_exit),
                  0, wx.ALIGN_RIGHT | wx.ALL, 4)
        outer = wx.BoxSizer(wx.HORIZONTAL)
        outer.Add(sizer, 1, wx.EXPAND)
        outer.Add(self.tabs, 2, wx.EXPAND | wx.ALL, 8)
        panel.SetSizer(outer)
        self.main_panel = panel
        self.tabs.Bind(wx.EVT_NOTEBOOK_PAGE_CHANGED, self.on_tab_changed)

        self.tree.Bind(wx.EVT_TREE_SEL_CHANGED, self.on_sel_changed)
        self.tree.Bind(wx.EVT_TREE_ITEM_ACTIVATED, self.on_open_selected)
        # right click, Applications key and Shift+F10 on a note or notebook
        self.tree.Bind(wx.EVT_TREE_ITEM_MENU, self.on_item_menu)
        self.Bind(wx.EVT_MENU, self._on_popup_pick)
        self.Bind(wx.EVT_ACTIVATE, self.on_activate)
        self._popup_actions = {}
        self.btn_today.Bind(wx.EVT_BUTTON, self.on_today)
        self.btn_quick.Bind(wx.EVT_BUTTON, self.on_quick_note)
        self.btn_exit.Bind(wx.EVT_BUTTON, lambda e: self.Close())

    # ================= helpers =================
    def _modal(self, dlg):
        self._modal_depth += 1
        try:
            return dlg.ShowModal()
        finally:
            self._modal_depth -= 1

    def _guard(self, fn, *args, **kwargs):
        try:
            return True, fn(*args, **kwargs)
        except (StorageError, OSError) as exc:
            C.show_error(self, C.error_text(exc))
            return False, None

    def _key(self, item=None):
        try:
            item = item if item is not None else self.tree.GetSelection()
            if not item or not item.IsOk():
                return None
            return self.tree.GetItemData(item)
        except RuntimeError:
            return None

    def _nb_text(self, name, count):
        if count == 0:
            return T("tree_nb_empty", name)
        if count == 1:
            return T("tree_nb_one", name)
        return T("tree_nb_many", name, count)

    def _current_notebook(self):
        key = self._key()
        return key[1] if key else None

    # ================= tree =================
    def refresh_tree(self, select=None):
        if select is None:
            select = self._key()
        st = self.ctx.storage
        sort = self.ctx.settings["sort_notes"]

        expanded = set()
        root = self.tree.GetRootItem()
        if root and root.IsOk():
            child, cookie = self.tree.GetFirstChild(root)
            while child.IsOk():
                if self.tree.IsExpanded(child):
                    data = self.tree.GetItemData(child)
                    if data:
                        expanded.add(data[1])
                child, cookie = self.tree.GetNextChild(root, cookie)

        self._loading = True
        self.tree.Freeze()
        try:
            self.tree.DeleteAllItems()
            root = self.tree.AddRoot("root")
            target = None
            first = None
            try:
                notebooks = st.list_notebooks()
            except OSError:
                notebooks = []
            for nb in notebooks:
                try:
                    notes = st.list_notes(nb, sort)
                except (StorageError, OSError):
                    notes = []
                item = self.tree.AppendItem(root, self._nb_text(nb, len(notes)))
                self.tree.SetItemData(item, ("nb", nb))
                if first is None:
                    first = item
                if select == ("nb", nb):
                    target = item
                for note in notes:
                    child = self.tree.AppendItem(item, note.title)
                    self.tree.SetItemData(child, ("note", nb, note.title))
                    if select == ("note", nb, note.title):
                        target = child
                if nb in expanded:
                    self.tree.Expand(item)
            if target is None:
                target = first
            if target is not None:
                parent = self.tree.GetItemParent(target)
                if parent != root:
                    self.tree.Expand(parent)
                self.tree.SelectItem(target)
                self.tree.EnsureVisible(target)
        finally:
            self.tree.Thaw()
            self._loading = False
        self.update_details()

    def update_details(self):
        key = self._key()
        text = T("details_none")
        if key:
            st = self.ctx.storage
            try:
                if key[0] == "nb":
                    s = st.notebook_stats(key[1])
                    text = T("details_notebook", key[1], s["notes"],
                             self.ctx.stamp_str(s["created"]), self.ctx.stamp_str(s["modified"]))
                else:
                    s = st.note_stats(key[1], key[2])
                    if s["large"]:
                        text = T("details_note_large", key[2], key[1],
                                 self.ctx.stamp_str(s["created"]), self.ctx.stamp_str(s["modified"]),
                                 max(1, s["size"] // 1024))
                    else:
                        text = T("details_note", key[2], key[1],
                                 self.ctx.stamp_str(s["created"]), self.ctx.stamp_str(s["modified"]),
                                 s["words"], s["lines"])
                    if s.get("format") == "rtf":
                        text += "\n" + T("details_rtf")
            except (StorageError, OSError):
                text = T("details_none")
        self.info.ChangeValue(text)

    def _schedule_details(self):
        """Update the details box shortly after the arrow key stops, not on every key press."""
        if self._details_timer is not None:
            self._details_timer.Stop()
        self._details_timer = wx.CallLater(180, self._details_now)

    def _details_now(self):
        self._details_timer = None
        if not self._closing:
            try:
                self.update_details()
            except RuntimeError:
                pass

    def on_sel_changed(self, event):
        if self._loading or self._closing:
            return
        self._schedule_details()
        key = self._key()
        if key:
            self.ctx.play("browse_notebook" if key[0] == "nb" else "browse_note")
        event.Skip()

    # ================= notebooks and notes =================
    def on_new_notebook(self, event=None):
        name = C.ask_text(self, T("new_notebook"), T("ask_notebook_name"))
        if name is None:
            self.tree.SetFocus()
            return
        ok, created = self._guard(self.ctx.storage.create_notebook, name)
        if not ok:
            return
        self.ctx.play("create")
        self.ctx.say(T("msg_notebook_created", created))
        self.refresh_tree(("nb", created))
        self.tree.SetFocus()

    def on_new_note(self, event=None):
        st = self.ctx.storage
        nb = self._current_notebook()
        if nb is None:
            if C.confirm(self, T("ask_no_notebooks"), T("new_note"), default_no=False):
                self.on_new_notebook()
            return
        default = self.ctx.today_title()
        taken = lambda t: st.note_exists(nb, t)
        if taken(default):
            n = 2
            while taken("%s %d" % (default, n)):
                n += 1
            default = "%s %d" % (default, n)
        title = C.ask_text(self, T("new_note"), T("ask_note_title"), default)
        if title is None:
            self.tree.SetFocus()
            return
        ok, created = self._guard(st.create_note, nb, title)
        if not ok:
            return
        self.ctx.play("create")
        self.refresh_tree(("note", nb, created))
        self.open_note(nb, created)

    def open_note(self, nb, title, find=None, cursor_end=None, tab_index=None):
        """Open a note as a tab beside the tree (or, if Settings say so, in a window of its
        own). The list of notes stays usable, and going to another program and back never
        leaves a window disabled. A note that is open already is brought to the front.
        Large notes are loaded by the editor in the background.

        `find` is text to find, or find options from the search of all notes."""
        ctx = self.ctx
        st = ctx.storage
        open_ed = ctx.open_editor(nb, title)
        if open_ed is not None:
            open_ed.bring_to_front()
            if find:
                wx.CallAfter(open_ed.search_for, find)
            return open_ed
        try:
            size = st.note_size(nb, title)
        except (StorageError, OSError) as exc:
            ctx.play("error")
            C.show_error(self, C.error_text(exc))
            self.refresh_tree()
            return None
        large = size > LARGE_NOTE_BYTES
        text = None
        if not large:
            ok, text = self._guard(st.read_note, nb, title)
            if not ok:
                self.refresh_tree()
                return None
        use_end = ctx.settings["cursor_at_end"] if cursor_end is None else cursor_end
        position = None
        if not find and ctx.settings["remember_position"]:
            position = st.get_position(nb, title)
        ctx.play("open_note")
        options = dict(find=find, cursor_end=use_end, position=position,
                       reading=ctx.settings["open_reading_mode"], on_closed=_editor_closed)
        if ctx.settings["note_windows"]:
            window = NoteFrame(ctx, nb, title, text, **options)
            editor = window.note
            ctx.editors[(nb, title)] = editor
            window.Show()
            window.Raise()
            return editor
        self._show_tabs(True)
        editor = NotePanel(self.tabs, self, ctx, nb, title, text, **options)
        ctx.editors[(nb, title)] = editor
        count = self.tabs.GetPageCount()
        if tab_index is not None and 0 <= tab_index < count:
            self.tabs.InsertPage(tab_index, editor, editor.title_text, select=True)
        else:
            self.tabs.AddPage(editor, editor.title_text, select=True)
        if self.IsIconized():
            self.Iconize(False)
        self.Raise()
        wx.CallAfter(editor.restore_focus)
        return editor

    # ================= open notes as tabs =================
    def tab_notes(self):
        """The notes open as tabs in this window, from left to right."""
        return [self.tabs.GetPage(i) for i in range(self.tabs.GetPageCount())]

    def current_note(self):
        """The note in the selected tab, or None."""
        if not self.tabs.IsShown():
            return None
        page = self.tabs.GetCurrentPage()
        return page if isinstance(page, NotePanel) and not page._closed else None

    def _note_with_focus(self):
        """The tab note that has the keyboard focus, or None (the tree, a note window)."""
        page = self.current_note()
        if page is not None and page.contains(wx.Window.FindFocus()):
            return page
        return None

    def _show_tabs(self, show):
        if show == self.tabs.IsShown():
            return
        self.tabs.Show(show)
        if show and not self.IsMaximized():
            # make room for the note beside the tree
            width, height = self.GetSize()
            if width < 1000:
                try:
                    area = wx.Display(max(0, wx.Display.GetFromWindow(self))).GetClientArea()
                    width = min(1100, area.width)
                except Exception:
                    width = 1000
                self.SetSize(width, max(height, 600))
        self.main_panel.Layout()

    def note_title_changed(self, note, text):
        index = self.tabs.FindPage(note)
        if index != wx.NOT_FOUND:
            self.tabs.SetPageText(index, text)

    def show_note(self, note):
        index = self.tabs.FindPage(note)
        if index != wx.NOT_FOUND and self.tabs.GetSelection() != index:
            self.tabs.SetSelection(index)
        if self.IsIconized():
            self.Iconize(False)
        self.Raise()

    def remove_note(self, note):
        """The note has closed: its tab goes (after the event that closed it has ended)."""
        index = self.tabs.FindPage(note)
        if index != wx.NOT_FOUND:
            self._tab_index[note.key] = index
        note.Hide()
        wx.CallAfter(self._delete_tab, note)

    def _delete_tab(self, note):
        try:
            index = self.tabs.FindPage(note)
            if index != wx.NOT_FOUND:
                self.tabs.DeletePage(index)
            if self.tabs.GetPageCount() == 0:
                self._show_tabs(False)
        except RuntimeError:
            pass          # the main window was closed meanwhile

    def other_note(self, note, step):
        """Control+Tab: the next (step 1) or previous (step -1) open note."""
        count = self.tabs.GetPageCount()
        if count < 2:
            self.ctx.play("wrap")
            self.ctx.say(T("msg_only_open_note"))
            return
        index = self.tabs.FindPage(note) if note is not None else self.tabs.GetSelection()
        index = (max(0, index) + step) % count
        self.tabs.SetSelection(index)
        self.focus_note()

    def focus_note(self):
        """F6 from the tree: the keyboard goes into the open note."""
        page = self.current_note()
        if page is None:
            self.ctx.say(T("msg_no_open_note"))
            return False
        if page.loading:
            page.SetFocus()
        else:
            page.text.SetFocus()
        wx.CallAfter(self.ctx.say, page.title_text, False)
        return True

    def focus_tree(self):
        """F6 from a note: the keyboard goes to the list of notes."""
        self.tree.SetFocus()

    def on_tab_changed(self, event):
        event.Skip()
        if self._closing:
            return
        page = self.current_note()
        # going along the row of tabs with the arrow keys: the keyboard stays there
        if page is not None and wx.Window.FindFocus() is not self.tabs:
            wx.CallAfter(page.restore_focus)

    def on_key(self, event):
        """Keys of the main window outside the notes (a note handles its own keys first)."""
        key = event.GetKeyCode()
        ctrl = event.ControlDown() and not event.AltDown()
        if key == wx.WXK_F6 and not event.ControlDown() and not event.AltDown() \
                and self.current_note() is not None:
            if self._note_with_focus() is None:
                self.focus_note()
            else:
                self.focus_tree()
            return
        if ctrl and key == wx.WXK_TAB and self.current_note() is not None \
                and self._note_with_focus() is None and wx.Window.FindFocus() is not self.tabs:
            self.focus_note()
            return
        event.Skip()

    def on_editor_closed(self, info):
        """A note closed (`info` has key, result and goto): open the note it asked for
        (previous or next note, in the same place), or go to the next open note, or come
        back to the note in the tree."""
        if self._closing:
            return
        tab_index = self._tab_index.pop(tuple(info.key), None)
        self._remember_closed(tuple(info.key))
        if info.result == wx.ID_FORWARD and info.goto:
            self.open_note(*info.goto, tab_index=tab_index)
            return
        if not self.IsEnabled():           # a dialog is open somewhere: leave it alone
            return
        self.refresh_tree(("note",) + tuple(info.key))
        if tab_index is not None and self.current_note() is not None:
            # a tab closed and others are open: the keyboard goes to the note now shown
            self.focus_note()
            return
        if self.IsIconized():
            self.Iconize(False)
        self.Raise()
        self.tree.SetFocus()

    # ================= reopen a closed note =================
    def _remember_closed(self, key):
        closed = self.ctx.closed_notes
        if key in closed:
            closed.remove(key)
        closed.append(key)
        del closed[:-10]

    def on_reopen_closed(self, event=None):
        """Control+Shift+T: open again the note closed last (as in a web browser)."""
        closed = self.ctx.closed_notes
        while closed:
            nb, title = closed.pop()
            if self.ctx.open_editor(nb, title) is None and self.ctx.storage.note_exists(nb, title):
                self.refresh_tree(("note", nb, title))
                self.open_note(nb, title)
                return
        self.ctx.play("wrap")
        self.ctx.say(T("msg_nothing_to_reopen"))

    def on_open_selected(self, event=None):
        key = self._key()
        if not key:
            self.ctx.say(T("msg_nothing_selected"))
            return
        if key[0] == "nb":
            item = self.tree.GetSelection()
            if self.tree.IsExpanded(item):
                self.tree.Collapse(item)
            else:
                self.tree.Expand(item)
        else:
            self.open_note(key[1], key[2])

    # ================= right-click menu of the tree =================
    def on_item_menu(self, event):
        """A menu for the note or notebook under the cursor. A right click selects the item
        first, so the menu always belongs to what the screen reader just read."""
        item = event.GetItem()
        if item and item.IsOk() and item != self.tree.GetSelection():
            self.tree.SelectItem(item)
        key = self._key()
        self._popup_actions = {}
        menu = wx.Menu()

        def add(label_key, fn, shortcut=""):
            item_id = wx.NewIdRef()
            menu.Append(item_id, T(label_key) + ("\t" + shortcut if shortcut else ""))
            self._popup_actions[int(item_id)] = fn

        if not key:
            add("menu_new_notebook", self.on_new_notebook, "Ctrl+Shift+N")
        elif key[0] == "note":
            add("menu_open", self.on_open_selected, "Enter")
            add("cm_notepad", lambda: self._open_external("notepad"))
            if os.path.isfile(_wordpad_path()):
                add("cm_wordpad", lambda: self._open_external("wordpad"))
            add("cm_default", lambda: self._open_external("default"))
            add("cm_open_with", lambda: self._open_external("choose"))
            menu.AppendSeparator()
            add("cm_show_folder", self._show_in_folder)
            add("cm_copy_path", self._copy_path)
            menu.AppendSeparator()
            add("menu_rename", self.on_rename, "F2")
            add("menu_move", self.on_move, "Ctrl+M")
            add("menu_export_note", self.on_export_note)
            add("menu_delete", self.on_delete, "Delete")
        else:
            add("menu_new_note", self.on_new_note, "Ctrl+N")
            add("cm_open_nb_folder", self._show_in_folder)
            add("cm_copy_path", self._copy_path)
            menu.AppendSeparator()
            add("menu_rename", self.on_rename, "F2")
            add("menu_export_notebook", self.on_export_notebook)
            add("menu_delete", self.on_delete, "Delete")
        self.PopupMenu(menu)
        menu.Destroy()

    def _on_popup_pick(self, event):
        fn = self._popup_actions.get(event.GetId())
        if fn is None:
            event.Skip()                       # a menu-bar command
            return
        self._popup_actions = {}
        wx.CallAfter(fn)                       # after the menu has fully closed

    def _selected_path(self):
        """(key, path) of the selected note or notebook, or (None, None) after an error."""
        key = self._key()
        if not key:
            self.ctx.say(T("msg_nothing_selected"))
            return None, None
        try:
            if key[0] == "note":
                return key, self.ctx.storage.note_file(key[1], key[2])
            return key, self.ctx.storage.notebook_folder(key[1])
        except (StorageError, OSError) as exc:
            self.ctx.play("error")
            C.show_error(self, C.error_text(exc))
            self.refresh_tree()
            return None, None

    def _open_external(self, how):
        """Open the note's file in another program. The program keeps running on its own;
        when this window is used again, the details of the note are read afresh."""
        key, path = self._selected_path()
        if path is None or key[0] != "note":
            return
        try:
            if how == "notepad":
                subprocess.Popen(["notepad.exe", path])
                name = T("prog_notepad")
            elif how == "wordpad":
                subprocess.Popen([_wordpad_path(), path])
                name = T("prog_wordpad")
            elif how == "default":
                os.startfile(path)
                name = T("prog_default")
            else:
                subprocess.Popen(["rundll32.exe", "shell32.dll,OpenAs_RunDLL", path])
                self.ctx.say(T("msg_choose_program"))
                return
        except (OSError, AttributeError) as exc:
            self.ctx.play("error")
            C.show_error(self, T("err_io", str(exc)))
            return
        self.ctx.say(T("msg_opened_in", key[2], name))

    def _show_in_folder(self):
        key, path = self._selected_path()
        if path is None:
            return
        try:
            if key[0] == "note":
                subprocess.Popen('explorer.exe /select,"%s"' % path)
            else:
                os.startfile(path)
        except (OSError, AttributeError) as exc:
            C.show_error(self, T("err_io", str(exc)))

    def _copy_path(self):
        _key, path = self._selected_path()
        if path is not None and C.copy_to_clipboard(path):
            self.ctx.say(T("msg_path_copied", path))

    def on_activate(self, event):
        """Coming back from Notepad or Explorer: the selected note may have changed."""
        if event.GetActive() and not self._closing:
            if not self.IsEnabled():
                # A note or dialog is open over this window, but Windows (taskbar, another
                # program) activated this disabled window: nothing had the keyboard focus.
                wx.CallAfter(self._activate_open_dialog)
            elif self._modal_depth == 0:
                self._schedule_details()
        event.Skip()

    def _activate_open_dialog(self):
        """Give the activation and the keyboard focus to the dialog that is open on top."""
        if self._closing:
            return
        C.raise_open_dialog(self)

    def _is_open(self, key):
        """True (and the person is told) if the note, or a note of the notebook, is open in
        a note window. Renaming, moving or deleting it now would make that window save to a
        file that is gone."""
        if key[0] == "note":
            ed = self.ctx.open_editor(key[1], key[2])
            busy = ed is not None
        else:
            busy = self.ctx.notebook_has_open_notes(key[1])
        if busy:
            self.ctx.play("error")
            self.ctx.say(T("msg_close_note_first"))
        return busy

    def _note_shortcut(self, name):
        """A menu shortcut of this window that is also a note shortcut (F2, F5, Control+F,
        Control+I) goes to the note when the keyboard is in it."""
        note = self._note_with_focus()
        if note is None:
            return False
        note.run_shortcut(name)
        return True

    def on_rename(self, event=None):
        if self._note_shortcut("next_bookmark"):
            return
        key = self._key()
        if not key or self._is_open(key):
            return
        st = self.ctx.storage
        if key[0] == "nb":
            new = C.ask_text(self, T("rename"), T("ask_new_name"), key[1])
            if new is None or new.strip() == key[1]:
                self.tree.SetFocus()
                return
            ok, final = self._guard(st.rename_notebook, key[1], new)
            select = ("nb", final) if ok else None
        else:
            new = C.ask_text(self, T("rename"), T("ask_new_name"), key[2])
            if new is None or new.strip() == key[2]:
                self.tree.SetFocus()
                return
            ok, final = self._guard(st.rename_note, key[1], key[2], new)
            select = ("note", key[1], final) if ok else None
        if ok:
            self.ctx.say(T("msg_renamed", final))
            self.refresh_tree(select)
        self.tree.SetFocus()

    def on_delete(self, event=None):
        if self._note_with_focus() is not None:
            return        # Delete in a note deletes text (the text box gets it itself)
        key = self._key()
        if not key or self._is_open(key):
            return
        st = self.ctx.storage
        if key[0] == "nb":
            name = key[1]
            question = T("ask_delete_notebook", name)
            title = T("delete_notebook_title")
        else:
            name = key[2]
            question = T("ask_delete_note", name)
            title = T("delete_note_title")
        if self.ctx.settings["confirm_delete"] and not C.confirm(self, question, title):
            self.tree.SetFocus()
            return
        if key[0] == "nb":
            ok, _ = self._guard(st.delete_notebook, key[1])
            select = None
        else:
            ok, _ = self._guard(st.delete_note, key[1], key[2])
            select = ("nb", key[1])
        if ok:
            self.ctx.play("delete")
            self.ctx.say(T("msg_deleted", name))
            self.refresh_tree(select)
        self.tree.SetFocus()

    def on_move(self, event=None):
        key = self._key()
        if not key or key[0] != "note":
            self.ctx.say(T("msg_select_note"))
            return
        if self._is_open(key):
            return
        others = [nb for nb in self.ctx.storage.list_notebooks() if nb != key[1]]
        if not others:
            self.ctx.say(T("msg_no_other_notebook"))
            return
        index = C.ask_choice(self, T("menu_move_title"), T("ask_move_to", key[2]), others)
        if index is None:
            self.tree.SetFocus()
            return
        ok, final = self._guard(self.ctx.storage.move_note, key[1], key[2], others[index])
        if ok:
            self.ctx.say(T("msg_moved", final, others[index]))
            self.refresh_tree(("note", others[index], final))
        self.tree.SetFocus()

    def on_refresh(self, event=None):
        if self._note_shortcut("insert_datetime"):
            return
        self.refresh_tree()
        self.ctx.say(T("msg_refreshed"))
        self.tree.SetFocus()

    def on_trash(self, event=None):
        dlg = TrashDialog(self, self.ctx)
        self._modal(dlg)
        dlg.Destroy()
        self.refresh_tree()
        self.tree.SetFocus()

    # ================= daily notes =================
    def on_today(self, event=None):
        st = self.ctx.storage
        nb = self.ctx.settings["daily_notebook"]
        title = self.ctx.today_title()
        try:
            st.ensure_notebook(nb)
            created = False
            if not st.note_exists(nb, title):
                st.create_note(nb, title)
                created = True
        except (StorageError, OSError) as exc:
            C.show_error(self, C.error_text(exc))
            return
        if created:
            self.ctx.play("create")
        self.refresh_tree(("note", nb, title))
        self.open_note(nb, title)

    def on_quick_note(self, event=None):
        if self._modal_depth > 0 or not self.IsEnabled():
            self.ctx.say(T("msg_finish_first"))
            self._activate_open_dialog()
            return
        prompt = C.TextPrompt(self, T("quick_title"), T("ask_quick"))
        text = prompt.value() if self._modal(prompt) == wx.ID_OK else None
        prompt.Destroy()
        if text is None or not text.strip():
            self.tree.SetFocus()
            return
        st = self.ctx.storage
        nb = self.ctx.settings["daily_notebook"]
        title = self.ctx.today_title()
        line = text.strip()
        if self.ctx.settings["quick_timestamp"]:
            line = "[%s] %s" % (self.ctx.time_str(), line)
        open_ed = self.ctx.open_editor(nb, title)
        if open_ed is not None:
            # Today's note is open: the line goes into that window (and is saved there), so
            # the open window cannot later save over it.
            if not open_ed.append_line(line):
                self.ctx.play("error")
                self.ctx.say(T("msg_note_busy"))
                return
            self.ctx.say(T("msg_quick_added_open"))
            self.tree.SetFocus()
            return
        try:
            st.ensure_notebook(nb)
            st.append_to_note(nb, title, line)
        except (StorageError, OSError) as exc:
            C.show_error(self, C.error_text(exc))
            return
        self.ctx.play("save")
        self.ctx.say(T("msg_quick_added"))
        self.refresh_tree(("note", nb, title))
        self.tree.SetFocus()

    # ================= search =================
    def on_search(self, event=None):
        if self._note_shortcut("find"):
            return
        dlg = SearchDialog(self, self.ctx, self._current_notebook())
        result = self._modal(dlg)
        chosen, find = dlg.chosen, dlg.find_options()
        dlg.Destroy()
        if result == wx.ID_OK and chosen:
            self.refresh_tree(("note", chosen.notebook, chosen.title))
            self.open_note(chosen.notebook, chosen.title,
                           find=find if chosen.in_text else None)
        else:
            self.tree.SetFocus()

    # ================= import / export =================
    def _file_dialog(self, title, wildcard, style, default_file=""):
        return wx.FileDialog(self, title, defaultDir=os.path.dirname(self.ctx.settings["data_dir"]),
                             defaultFile=default_file, wildcard=wildcard, style=style)

    def on_export_all(self, event=None):
        self._export(None, "NotebookLibrary-backup-%s" % datetime.now().strftime("%Y-%m-%d"))

    def on_export_notebook(self, event=None):
        nb = self._current_notebook()
        if nb is None:
            self.ctx.say(T("msg_select_notebook"))
            return
        self._export([nb], nb)

    def _export(self, names, default_name):
        dlg = self._file_dialog(T("export_title"), T("backup_wildcard"),
                                wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT, default_name + ".nbl")
        path = dlg.GetPath() if self._modal(dlg) == wx.ID_OK else None
        dlg.Destroy()
        if not path:
            return
        ok, counts = self._guard(self.ctx.storage.export_archive, path, names)
        if ok:
            self.ctx.say(T("msg_exported", counts[0], counts[1]))
            C.show_message(self, T("msg_exported", counts[0], counts[1]), T("export_title"))
        self.tree.SetFocus()

    def on_export_note(self, event=None):
        key = self._key()
        if not key or key[0] != "note":
            self.ctx.say(T("msg_select_note"))
            return
        dlg = self._file_dialog(T("export_note_title"), T("text_wildcard"),
                                wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT, key[2] + ".txt")
        path = dlg.GetPath() if self._modal(dlg) == wx.ID_OK else None
        dlg.Destroy()
        if not path:
            return
        ok, _ = self._guard(self.ctx.storage.export_note_text, key[1], key[2], path)
        if ok:
            self.ctx.say(T("msg_note_exported"))
        self.tree.SetFocus()

    def on_import(self, event=None):
        if self._note_shortcut("speak_info"):
            return
        if self.ctx.editors:
            self.ctx.play("error")
            self.ctx.say(T("msg_close_notes_first"))
            return
        dlg = self._file_dialog(T("import_title"), T("backup_wildcard_open"),
                                wx.FD_OPEN | wx.FD_FILE_MUST_EXIST)
        path = dlg.GetPath() if self._modal(dlg) == wx.ID_OK else None
        dlg.Destroy()
        if not path:
            return
        modes = ["skip", "replace", "both"]
        index = C.ask_choice(self, T("import_title"), T("ask_import_conflict"),
                             [T("import_skip"), T("import_replace"), T("import_both")])
        if index is None:
            return
        ok, res = self._guard(self.ctx.storage.import_archive, path, modes[index])
        if ok:
            message = T("msg_imported", res["notebooks"], res["notes"], res["skipped"])
            self.ctx.play("create")
            self.ctx.say(message)
            C.show_message(self, message, T("import_title"))
            self.refresh_tree()
        self.tree.SetFocus()

    def on_open_rtf(self, event=None):
        """Copy an RTF file into a notebook as an RTF note and open it in the editor.
        The note goes into the selected notebook, or the daily notebook if none is selected."""
        from .rtf import RtfError
        from .storage import unique_name
        dlg = wx.FileDialog(self, T("open_rtf_title"), wildcard=T("rtf_wildcard"),
                            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST)
        path = dlg.GetPath() if self._modal(dlg) == wx.ID_OK else None
        dlg.Destroy()
        if not path:
            self.tree.SetFocus()
            return
        st = self.ctx.storage
        nb = self._current_notebook() or self.ctx.settings["daily_notebook"]
        ok, nb = self._guard(st.ensure_notebook, nb)
        if not ok:
            return
        base = os.path.splitext(os.path.basename(path))[0]
        try:
            base = clean_name(base)
        except StorageError:
            base = self.ctx.today_title()
        default = unique_name(base, lambda t: st.note_exists(nb, t))
        title = C.ask_text(self, T("new_note"), T("ask_note_title"), default)
        if title is None:
            self.tree.SetFocus()
            return
        try:
            with wx.BusyCursor():
                created = st.add_rtf_file(nb, title, path)
        except RtfError:
            self.ctx.play("error")
            C.show_error(self, T("err_not_rtf"))
            return
        except (StorageError, OSError) as exc:
            self.ctx.play("error")
            C.show_error(self, C.error_text(exc))
            return
        self.ctx.play("create")
        self.ctx.say(T("msg_rtf_opened", created, nb))
        self.refresh_tree(("note", nb, created))
        self.open_note(nb, created)

    def on_open_folder(self, event=None):
        try:
            os.startfile(self.ctx.settings["data_dir"])
        except (OSError, AttributeError) as exc:
            C.show_error(self, T("err_io", str(exc)))

    # ================= settings and help =================
    def on_settings(self, event=None):
        dlg = SettingsDialog(self, self.ctx)
        result = self._modal(dlg)
        dlg.Destroy()
        if result != wx.ID_OK:
            self.tree.SetFocus()
            return
        # The window is built again (new language, font size). Notes open as tabs are part
        # of it: they close first (asking about unsaved changes) and open again afterwards.
        reopen = [note.key for note in self.tab_notes()]
        if reopen and not self.close_notes():
            self.ctx.say(T("msg_settings_next_start"))
            return
        wx.CallAfter(wx.GetApp().rebuild_frame, self._key(), reopen)

    def on_help(self, event=None):
        dlg = C.TextViewer(self, T("help_title"), T("help_text"))
        self._modal(dlg)
        dlg.Destroy()
        self.tree.SetFocus()

    def on_shortcuts(self, event=None):
        dlg = C.TextViewer(self, T("shortcuts_title"), T("shortcuts_text"))
        self._modal(dlg)
        dlg.Destroy()
        self.tree.SetFocus()

    def on_about(self, event=None):
        C.show_message(self, T("about_text", APP_NAME, APP_VERSION), T("menu_about_title"))

    # ================= global shortcut =================
    def register_hotkey(self):
        self._hotkey_ok = False
        if self.ctx.settings["global_hotkey"]:
            try:
                self._hotkey_ok = bool(self.RegisterHotKey(HOTKEY_ID, wx.MOD_CONTROL | wx.MOD_ALT, ord("N")))
            except Exception:
                self._hotkey_ok = False
            if not self._hotkey_ok:
                wx.CallLater(1200, self.ctx.say, T("msg_hotkey_failed"), False)

    def unregister_hotkey(self):
        if self._hotkey_ok:
            try:
                self.UnregisterHotKey(HOTKEY_ID)
            except Exception:
                pass
            self._hotkey_ok = False

    def on_hotkey(self, event):
        if self._modal_depth > 0 or not self.IsEnabled():
            self.ctx.say(T("msg_finish_first"))
            self._activate_open_dialog()
            return
        if self.IsIconized():
            self.Iconize(False)
        self.Show()
        self.Raise()
        wx.CallAfter(self.on_quick_note)

    # ================= closing =================
    def shutdown(self):
        """Stop all events before the window is destroyed."""
        self._closing = True
        if self._details_timer is not None:
            self._details_timer.Stop()
        self.unregister_hotkey()
        try:
            self.tree.Unbind(wx.EVT_TREE_SEL_CHANGED)
        except Exception:
            pass

    def close_notes(self):
        """Close every open note window (each asks about unsaved changes).
        Returns False if the person chose Cancel in one of them."""
        for editor in list(self.ctx.editors.values()):
            try:
                if not editor.close_note():
                    editor.bring_to_front()
                    return False
            except RuntimeError:
                pass
        return True

    def on_close(self, event):
        if not self.close_notes():
            if event.CanVeto():
                event.Veto()
                return
        self.shutdown()
        self.Destroy()
