# -*- coding: utf-8 -*-
"""Small helpers shared by all windows. Every button text is translated."""
import sys

import wx

from . import i18n
from .config import APP_NAME
from .i18n import T
from .storage import INVALID_CHARS, StorageError


IMF_AUTOFONT = 0x0002
_EM_SETLANGOPTIONS = 0x0400 + 120
_EM_GETLANGOPTIONS = 0x0400 + 121
_INDIC_FONT = None


def _indic_font_name():
    """Nirmala UI has Latin and every Indian script (Windows 8.1 and later)."""
    global _INDIC_FONT
    if _INDIC_FONT is None:
        try:
            _INDIC_FONT = "Nirmala UI" if wx.FontEnumerator.IsValidFacename("Nirmala UI") else ""
        except Exception:
            _INDIC_FONT = ""
    return _INDIC_FONT


def fast_rich_text(ctrl, point_size=None):
    """Make a Windows rich edit box quick with Kannada, Hindi and other Indian scripts.

    By default the box looks for a font for every run of Indian letters by itself
    ("auto font"). For a long Kannada note that took minutes (2.6 million characters:
    51 seconds to put in, and the window hung again on every redraw); with one font that
    has all the letters and auto font off it takes half a second. Call it before the text
    is put in."""
    font = ctrl.GetFont()
    if point_size:
        font.SetPointSize(point_size)
    name = _indic_font_name()
    if name:
        font.SetFaceName(name)
    ctrl.SetFont(font)
    if not name or sys.platform != "win32":
        return
    try:
        import ctypes
        send = ctypes.windll.user32.SendMessageW
        hwnd = ctrl.GetHandle()
        options = send(hwnd, _EM_GETLANGOPTIONS, 0, 0)
        send(hwnd, _EM_SETLANGOPTIONS, 0, options & ~IMF_AUTOFONT)
    except (AttributeError, OSError):
        pass


def error_text(exc):
    """Turn a StorageError or OSError into a short, friendly sentence."""
    if isinstance(exc, StorageError):
        key = "err_" + exc.code
        if i18n.has(key):
            return T(key, exc.name, " ".join(INVALID_CHARS))
        return T("err_generic", exc.code)
    return T("err_io", str(exc))


_waiting_messages = []


def _app_is_active():
    app = wx.GetApp()
    try:
        return app is None or bool(app.IsActive())
    except Exception:
        return True


def _show_waiting_messages(event=None):
    if event is not None:
        event.Skip()
        if not event.GetActive():
            return
    if _waiting_messages:
        wx.CallAfter(_flush_waiting_messages)


def _flush_waiting_messages():
    while _waiting_messages and _app_is_active():
        parent, text, title, icon = _waiting_messages.pop(0)
        try:
            if parent is not None and not parent:      # the window was closed meanwhile
                parent = None
        except RuntimeError:
            parent = None
        _show_now(parent, text, title, icon)


def _show_now(parent, text, title, icon):
    dlg = wx.MessageDialog(parent, text, title or APP_NAME, wx.OK | icon)
    dlg.SetOKLabel(T("ok"))
    dlg.ShowModal()
    dlg.Destroy()


def show_message(parent, text, title=None, icon=wx.ICON_INFORMATION):
    """Show a message. If another program is in front (an autosave or a search that
    finished in the background), Windows would leave the box hidden behind that program
    while it locks this window, so nothing here could be focused or closed. The message
    then waits and is shown as soon as the person comes back to this program; meanwhile
    the taskbar button flashes."""
    if _app_is_active():
        _show_now(parent, text, title, icon)
        return
    item = (parent, text, title, icon)
    if any(w[0] is parent and w[1] == text for w in _waiting_messages):
        return
    _waiting_messages.append(item)
    app = wx.GetApp()
    if app is not None and not getattr(app, "_waiting_bound", False):
        app.Bind(wx.EVT_ACTIVATE_APP, _show_waiting_messages)
        app._waiting_bound = True
    try:
        top = parent.GetTopLevelParent() if parent is not None else None
        if top:
            top.RequestUserAttention()
    except RuntimeError:
        pass


def raise_open_dialog(owner):
    """Give the activation and the keyboard focus to a dialog that is open over `owner`.
    Windows can activate the locked window itself (taskbar, Alt+Tab); then nothing has
    the keyboard focus and the dialog may stay behind another program."""
    for win in reversed(wx.GetTopLevelWindows()):
        if (win is not owner and isinstance(win, wx.Dialog) and win.IsShown()
                and win.IsEnabled()):
            win.Raise()
            restore = getattr(win, "restore_focus", None)
            if restore:
                restore()
            return True
    return False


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
        from . import ctxmenu
        ctxmenu.for_list(self.list, lambda chosen: [
            (T("cx_choose") + "\tEnter", lambda: self.EndModal(wx.ID_OK), chosen)])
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
        self.text = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        fast_rich_text(self.text)
        self.text.ChangeValue(text)
        from . import ctxmenu
        ctxmenu.for_text(self.text, lambda: [(T("close") + "\tEsc", lambda: self.EndModal(wx.ID_CANCEL))])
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
