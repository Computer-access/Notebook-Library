# -*- coding: utf-8 -*-
"""Small helpers shared by all windows. Every button text is translated."""
import wx

from . import i18n
from .config import APP_NAME
from .i18n import T
from .storage import INVALID_CHARS, StorageError


def error_text(exc):
    """Turn a StorageError or OSError into a short, friendly sentence."""
    if isinstance(exc, StorageError):
        key = "err_" + exc.code
        if i18n.has(key):
            return T(key, exc.name, " ".join(INVALID_CHARS))
        return T("err_generic", exc.code)
    return T("err_io", str(exc))


def show_message(parent, text, title=None, icon=wx.ICON_INFORMATION):
    dlg = wx.MessageDialog(parent, text, title or APP_NAME, wx.OK | icon)
    dlg.SetOKLabel(T("ok"))
    dlg.ShowModal()
    dlg.Destroy()


def show_error(parent, text):
    show_message(parent, text, T("error"), wx.ICON_ERROR)


def confirm(parent, text, title, default_no=True):
    style = wx.YES_NO | wx.ICON_QUESTION
    style |= wx.NO_DEFAULT if default_no else wx.YES_DEFAULT
    dlg = wx.MessageDialog(parent, text, title, style)
    dlg.SetYesNoLabels(T("yes"), T("no"))
    answer = dlg.ShowModal() == wx.ID_YES
    dlg.Destroy()
    return answer


def ask_save_changes(parent, text, title):
    """Returns 'save', 'discard' or 'cancel'."""
    dlg = wx.MessageDialog(parent, text, title,
                           wx.YES_NO | wx.CANCEL | wx.YES_DEFAULT | wx.ICON_QUESTION)
    dlg.SetYesNoCancelLabels(T("save"), T("dont_save"), T("cancel"))
    answer = dlg.ShowModal()
    dlg.Destroy()
    if answer == wx.ID_YES:
        return "save"
    if answer == wx.ID_NO:
        return "discard"
    return "cancel"


def button_row(*buttons):
    row = wx.BoxSizer(wx.HORIZONTAL)
    for button in buttons:
        row.Add(button, 0, wx.ALL, 5)
    return row


def finish(dlg, sizer):
    dlg.SetSizerAndFit(sizer)
    dlg.CentreOnParent()


class TextPrompt(wx.Dialog):
    """A small window with one line of text, OK and Cancel."""

    def __init__(self, parent, title, prompt, value=""):
        super().__init__(parent, title=title)
        label = wx.StaticText(self, label=prompt)
        self.text = wx.TextCtrl(self, value=value, size=(420, -1))
        ok = wx.Button(self, wx.ID_OK, T("ok"))
        cancel = wx.Button(self, wx.ID_CANCEL, T("cancel"))
        ok.SetDefault()
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.ALL, 10)
        sizer.Add(self.text, 0, wx.LEFT | wx.RIGHT | wx.EXPAND, 10)
        sizer.Add(button_row(ok, cancel), 0, wx.ALIGN_RIGHT | wx.ALL, 5)
        finish(self, sizer)
        self.text.SetFocus()
        self.text.SelectAll()

    def value(self):
        return self.text.GetValue()


def ask_text(parent, title, prompt, value=""):
    """Returns the text, or None if the person cancelled."""
    dlg = TextPrompt(parent, title, prompt, value)
    result = dlg.value() if dlg.ShowModal() == wx.ID_OK else None
    dlg.Destroy()
    return result


class ChoiceDialog(wx.Dialog):
    """Pick one item from a list."""

    def __init__(self, parent, title, prompt, choices):
        super().__init__(parent, title=title)
        label = wx.StaticText(self, label=prompt)
        self.list = wx.ListBox(self, choices=choices, size=(420, 200))
        if choices:
            self.list.SetSelection(0)
        ok = wx.Button(self, wx.ID_OK, T("ok"))
        cancel = wx.Button(self, wx.ID_CANCEL, T("cancel"))
        ok.SetDefault()
        self.list.Bind(wx.EVT_LISTBOX_DCLICK, lambda e: self.EndModal(wx.ID_OK))
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.ALL, 10)
        sizer.Add(self.list, 1, wx.LEFT | wx.RIGHT | wx.EXPAND, 10)
        sizer.Add(button_row(ok, cancel), 0, wx.ALIGN_RIGHT | wx.ALL, 5)
        finish(self, sizer)
        self.list.SetFocus()


def ask_choice(parent, title, prompt, choices):
    """Returns the index of the chosen item, or None if cancelled."""
    dlg = ChoiceDialog(parent, title, prompt, choices)
    index = None
    if dlg.ShowModal() == wx.ID_OK:
        selected = dlg.list.GetSelection()
        if selected != wx.NOT_FOUND:
            index = selected
    dlg.Destroy()
    return index


class TextViewer(wx.Dialog):
    """Read-only text that can be browsed with the arrow keys (help pages)."""

    def __init__(self, parent, title, text):
        super().__init__(parent, title=title, size=(680, 520),
                         style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER | wx.MAXIMIZE_BOX)
        label = wx.StaticText(self, label=title)
        self.text = wx.TextCtrl(self, value=text,
                                style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        close = wx.Button(self, wx.ID_CANCEL, T("close"))
        close.SetDefault()
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(label, 0, wx.ALL, 8)
        sizer.Add(self.text, 1, wx.LEFT | wx.RIGHT | wx.EXPAND, 8)
        sizer.Add(button_row(close), 0, wx.ALIGN_RIGHT | wx.ALL, 5)
        self.SetSizer(sizer)
        self.CentreOnParent()
        self.text.SetInsertionPoint(0)
        self.text.SetFocus()


def copy_to_clipboard(text):
    if wx.TheClipboard.Open():
        try:
            wx.TheClipboard.SetData(wx.TextDataObject(text))
            wx.TheClipboard.Flush()
        finally:
            wx.TheClipboard.Close()
        return True
    return False
