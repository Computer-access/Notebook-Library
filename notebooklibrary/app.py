# -*- coding: utf-8 -*-
"""Program start-up."""
import logging
import os
import sys
import time

import wx

from . import i18n
from .config import APP_NAME, settings_dir
from .context import AppContext
from .i18n import T
from .ui_main import MainFrame


def _setup_logging():
    try:
        os.makedirs(settings_dir(), exist_ok=True)
        logging.basicConfig(filename=os.path.join(settings_dir(), "error.log"),
                            level=logging.ERROR,
                            format="%(asctime)s %(message)s")
    except OSError:
        pass


def _focus_existing_window():
    try:
        import ctypes
        user32 = ctypes.windll.user32
        hwnd = user32.FindWindowW(None, APP_NAME)
        if hwnd:
            user32.ShowWindow(hwnd, 9)   # SW_RESTORE
            user32.SetForegroundWindow(hwnd)
    except Exception:
        pass


HANG_SECONDS = 15


def start_hang_watch(app, log_path):
    """When the window stops answering for HANG_SECONDS, write to the log where every part
    of the program was at that moment, so the cause of a hang can be found and fixed."""
    import faulthandler
    import threading
    state = {"beat": time.monotonic(), "written": False}
    timer = wx.Timer(app)
    app.Bind(wx.EVT_TIMER, lambda e: state.update(beat=time.monotonic()), timer)
    timer.Start(1000)
    app.hang_timer = timer

    def watch():
        while True:
            time.sleep(3)
            stalled = time.monotonic() - state["beat"]
            if stalled < 5:
                state["written"] = False
            elif stalled > HANG_SECONDS and not state["written"]:
                state["written"] = True
                try:
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write("\n%s The window did not answer for %d seconds. Where each part "
                                "of the program was:\n" % (time.strftime("%Y-%m-%d %H:%M:%S"),
                                                             stalled))
                        f.flush()
                        faulthandler.dump_traceback(f, all_threads=True)
                except (OSError, ValueError):
                    pass

    threading.Thread(target=watch, name="hang-watch", daemon=True).start()


class NotebookLibraryApp(wx.App):
    start_minimized = False

    def OnInit(self):
        self.SetAppName(APP_NAME)
        self.ctx = AppContext()
        self.checker = wx.SingleInstanceChecker("NotebookLibrary-" + wx.GetUserId())
        if self.checker.IsAnotherRunning():
            self.ctx.speaker.speak(T("msg_already_running"))
            _focus_existing_window()
            time.sleep(1.5)
            return False

        self.frame = MainFrame(self.ctx)
        self.SetTopWindow(self.frame)
        self.frame.Show()
        start_hang_watch(self, os.path.join(settings_dir(), "error.log"))
        if self.start_minimized:
            self.frame.Iconize(True)
        elif self.ctx.settings["open_today_on_start"]:
            wx.CallAfter(self.frame.on_today)
        elif not self.ctx.storage.list_notebooks():
            wx.CallLater(900, self.ctx.say, T("msg_welcome"), False)
        return True

    def rebuild_frame(self, select=None, reopen=()):
        """Build the window again, for example after the language changed, and open again
        the notes that were open as tabs (`reopen`, (notebook, title) pairs)."""
        old = self.frame
        old.shutdown()
        i18n.set_language(self.ctx.settings["language"])
        self.frame = MainFrame(self.ctx, select)
        self.SetTopWindow(self.frame)
        self.frame.Show()
        old.Destroy()
        self.frame.tree.SetFocus()
        for nb, title in reopen:
            if self.ctx.storage.note_exists(nb, title):
                self.frame.open_note(nb, title)


def run(argv):
    _setup_logging()

    def hook(exc_type, exc, tb):
        logging.error("Unhandled error", exc_info=(exc_type, exc, tb))
        try:
            wx.GetApp().ctx.say(T("msg_unexpected_error"))
        except Exception:
            pass

    sys.excepthook = hook
    NotebookLibraryApp.start_minimized = "--minimized" in argv
    app = NotebookLibraryApp(False)
    app.MainLoop()
    return 0
