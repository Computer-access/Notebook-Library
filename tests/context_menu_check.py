# -*- coding: utf-8 -*-
"""The menus of the Applications key, Shift+F10 and the right click, run by
test_gui.NoteWindowTests in its own process: opens each one with real key presses and clicks,
reads its lines and its place, and chooses some. Prints "ALL OK" at the end when all is well."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import menuprobe  # noqa: E402

menuprobe.orLeaveOut()

import wx  # noqa: E402

TMP = tempfile.mkdtemp(prefix="nbl-menu-")
os.environ["APPDATA"] = os.path.join(TMP, "appdata")
os.makedirs(os.path.join(TMP, "appdata", "NotebookLibrary"))
with open(os.path.join(TMP, "appdata", "NotebookLibrary", "settings.json"), "w", encoding="utf-8") as f:
    json.dump({"language": "en", "data_dir": os.path.join(TMP, "notes"), "speak": False,
               "sounds": False, "global_hotkey": False, "open_today_on_start": False}, f)
app = wx.App(False)
from notebooklibrary import i18n, ui_common, ui_dialogs  # noqa: E402
from notebooklibrary.context import AppContext  # noqa: E402
from notebooklibrary.ui_main import MainFrame  # noqa: E402

i18n.set_language("en")
wrong, copied = [], []
ui_common.copy_to_clipboard = copied.append
ctx = AppContext()
st = ctx.storage
st.create_notebook("Work")
st.create_note("Work", "Plan", "first line\nsecond line\n")
frame = MainFrame(ctx)
app.frame = frame
app.SetTopWindow(frame)
frame.Show()


def check(condition, name):
    print(("ok   " if condition else "FAIL ") + name, flush=True)
    if not condition:
        wrong.append(name)


def steps():
    yield 1.0
    frame.Raise()
    three = menuprobe.threeWays
    frame.refresh_tree(("note", "Work", "Plan"))
    yield 0.2
    rect = frame.tree.GetBoundingRect(frame.tree.GetSelection(), True)
    at = wx.Point(rect.x + 10, rect.y + rect.height // 2)
    yield from three(check, "note in the tree", frame.tree,
                     ["Open", "Rename", "Move to Another Notebook", "Delete"], line=at)
    yield from three(check, "details", frame.info, ["Copy All the Text", "Select all", "Note"])
    frame.refresh_tree(("nb", "Work"))
    yield 0.2
    rect = frame.tree.GetBoundingRect(frame.tree.GetSelection(), True)
    yield from three(check, "notebook in the tree", frame.tree, ["New Note", "Rename", "Delete"],
                     line=wx.Point(rect.x + 10, rect.y + rect.height // 2))
    note = frame.open_note("Work", "Plan")
    yield 1.0
    yield from three(check, "a note", note.text, ["Save", "Close", "Edit", "Search", "Bookmarks"], own=False)
    note.close_note()
    yield 0.3

    st.create_note("Work", "Old", "gone")
    st.delete_note("Work", "Old")
    trash = ui_dialogs.TrashDialog(frame, ctx)
    trash.Show()
    yield 0.4
    yield from three(check, "trash", trash.list, ["Restore", "Delete Forever", "Empty Trash", "Copy This Line"])
    yield from menuprobe.openMenu("apps", choose="Restore")
    yield 0.2
    check(not trash.items and st.note_exists("Work", "Old"), "Restore in the menu")
    trash.Destroy()

    search = ui_dialogs.SearchDialog(frame, ctx, "Work")
    search.Show()
    search.q.SetValue("line")
    search.do_search()
    yield 1.5
    yield from three(check, "search results", search.list, ["Open", "Copy This Line", "Copy All the Lines"])
    yield from menuprobe.openMenu("shift+f10", choose="Copy This Line")
    check(copied and "Plan" in copied[-1], f"Copy This Line: {copied[-1:]}")
    search.Destroy()

    settings = ui_dialogs.SettingsDialog(frame, ctx)
    settings.Show()
    settings.book.SetSelection(settings.book.GetPageCount() - 1)
    settings.sound_list.Check(0, True)
    yield 0.4
    yield from three(check, "sounds", settings.sound_list, ["Untick", "Test"])
    yield from menuprobe.openMenu("apps", choose="Untick")
    check(not settings.sound_list.IsChecked(0), "Untick in the menu")
    settings.Destroy()

    choice = ui_common.ChoiceDialog(frame, "Move", "Where to?", ["one", "two"])
    choice.Show()
    yield 0.4
    yield from three(check, "a list to choose from", choice.list, ["Choose This One", "Copy This Line"])
    choice.Destroy()

    page = ui_common.TextViewer(frame, "Help", "one\ntwo\nthree")
    page.Show()
    yield 0.4
    yield from three(check, "help page", page.text, ["Copy All the Text", "Select all", "Close"])
    page.Destroy()


def done(error):
    if error:
        print(error, flush=True)
        wrong.append("stopped with an error")
    print("ALL OK" if not wrong else f"{len(wrong)} PROBLEM(S)", flush=True)
    os._exit(1 if wrong else 0)


wx.CallLater(300, lambda: menuprobe.run(steps(), done))
wx.CallLater(200000, lambda: done("the time ran out"))
app.MainLoop()
