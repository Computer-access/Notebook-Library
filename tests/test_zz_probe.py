# -*- coding: utf-8 -*-
"""TEMPORARY timing probe for the Windows build (removed again before merging)."""
import ctypes
import sys
import time
import unittest

try:
    import wx
except ImportError:
    wx = None

EM_SETLANGOPTIONS = 0x0400 + 120
EM_GETLANGOPTIONS = 0x0400 + 121
EM_SETTYPOGRAPHYOPTIONS = 0x0400 + 202


def _say(msg):
    sys.stderr.write("PROBE " + msg + "\n")
    sys.stderr.flush()


@unittest.skipIf(wx is None or sys.platform != "win32", "Windows only")
class Probe(unittest.TestCase):
    def test_probe(self):
        if not wx.App.Get():
            self.app = wx.App(False)
        frame = wx.Frame(None)
        line = "ಕನ್ನಡ ಪಠ್ಯ ಮತ್ತು English words number {0}\n"
        small = "".join(line.format(i) for i in range(10000))
        big = "".join(line.format(i) for i in range(60000))
        send = ctypes.windll.user32.SendMessageW

        def box(style, nirmala=False, lang=None):
            t = wx.TextCtrl(frame, style=style)
            t.SetMaxLength(0)
            t.Hide()
            if nirmala:
                f = t.GetFont()
                f.SetFaceName("Nirmala UI")
                f.SetPointSize(12)
                t.SetFont(f)
            if lang is not None:
                _say(f"  lang options were {send(t.GetHandle(), EM_GETLANGOPTIONS, 0, 0):#x}")
                send(t.GetHandle(), EM_SETLANGOPTIONS, 0, lang)
            return t

        def run(name, fn):
            t0 = time.time()
            try:
                fn()
                _say(f"{name}: {time.time() - t0:.2f} s")
            except Exception as exc:  # noqa: BLE001
                _say(f"{name}: error {exc!r}")

        R = wx.TE_MULTILINE | wx.TE_RICH2
        P = wx.TE_MULTILINE
        run("small rich2", lambda: box(R).ChangeValue(small))
        run("small rich2 nirmala", lambda: box(R, True).ChangeValue(small))
        run("small rich2 lang 0", lambda: box(R, False, 0).ChangeValue(small))
        run("small rich2 nirmala lang 0", lambda: box(R, True, 0).ChangeValue(small))
        run("small rich2 nirmala lang 0 append 100k",
            lambda: [b.AppendText(small[i:i + 100000]) for b in [box(R, True, 0)]
                     for i in range(0, len(small), 100000)])
        run("small plain", lambda: box(P).ChangeValue(small))
        run("small plain nirmala", lambda: box(P, True).ChangeValue(small))
        run("BIG plain", lambda: box(P).ChangeValue(big))
        run("BIG rich2 nirmala lang 0", lambda: box(R, True, 0).ChangeValue(big))
        run("BIG rich2", lambda: box(R).ChangeValue(big))
        frame.Destroy()
