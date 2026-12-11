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


def _say(msg):
    sys.stderr.write("PROBE " + msg + "\n")
    sys.stderr.flush()


@unittest.skipIf(wx is None or sys.platform != "win32", "Windows only")
class Probe(unittest.TestCase):
    def test_probe(self):
        app = wx.App.Get() or wx.App(False)
        frame = wx.Frame(None)
        kn = "".join("ಕನ್ನಡ ಪಠ್ಯ ಮತ್ತು English words number {0}\n".format(i) for i in range(10000))
        en = "".join("plain ascii text and English words number {0}\n".format(i) for i in range(10000))
        _say(f"sizes kn={len(kn)} en={len(en)}")

        def box(style):
            t = wx.TextCtrl(frame, style=style)
            t.SetMaxLength(0)
            t.Hide()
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
        for label, text in (("kn", kn), ("en", en)):
            run(f"{label} rich2 ChangeValue", lambda: box(R).ChangeValue(text))
            run(f"{label} plain ChangeValue", lambda: box(P).ChangeValue(text))

            def appended(style, freeze, size=100000):
                t = box(style)
                if freeze:
                    t.Freeze()
                for i in range(0, len(text), size):
                    t.AppendText(text[i:i + size])
                if freeze:
                    t.Thaw()
            run(f"{label} rich2 AppendText 100k", lambda: appended(R, False))
            run(f"{label} rich2 AppendText 100k frozen", lambda: appended(R, True))

            def write_at_end(style):
                t = box(style)
                t.Freeze()
                for i in range(0, len(text), 100000):
                    t.SetInsertionPointEnd()
                    t.WriteText(text[i:i + 100000])
                t.Thaw()
            run(f"{label} rich2 WriteText 100k frozen", lambda: write_at_end(R))

            def settext(style):
                t = box(style)
                ctypes.windll.user32.SetWindowTextW(t.GetHandle(), text.replace("\n", "\r\n"))
            run(f"{label} rich2 SetWindowTextW", lambda: settext(R))
            run(f"{label} plain SetWindowTextW", lambda: settext(P))

            def shown(style):
                t = wx.TextCtrl(frame, style=style)
                t.SetMaxLength(0)
                t.ChangeValue(text)
                t.SetInsertionPoint(0)
                t.Show()
                frame.Layout()
                wx.Yield()
            run(f"{label} rich2 ChangeValue shown", lambda: shown(R))
        frame.Destroy()
