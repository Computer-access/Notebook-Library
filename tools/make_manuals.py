# -*- coding: utf-8 -*-
"""Write the manual as web pages, one per language, for the Start menu.

    python tools/make_manuals.py <folder>

The text is the program's own help (F1) and list of shortcuts (Shift+F1), so the
manual always matches the program. build.bat runs this after PyInstaller and puts the
pages in dist\\NotebookLibrary\\manuals; the installer copies them and adds a Start menu
entry for each language.
"""
import html
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)

from notebooklibrary import i18n  # noqa: E402
from notebooklibrary.config import APP_NAME, APP_VERSION  # noqa: E402

PUNCTUATION = ".।:?!)"


def _is_heading(line, has_more):
    """A heading is a short first line of a block, with more lines under it, that has no
    colon and does not end like a sentence: GETTING STARTED, MAIN WINDOW and so on."""
    line = line.strip()
    return (has_more and 0 < len(line) <= 60 and ":" not in line
            and line[-1] not in PUNCTUATION)


def _blocks_to_html(text):
    out = []
    for block in text.split("\n\n"):
        lines = [ln for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        if _is_heading(lines[0], len(lines) > 1):
            out.append("<h2>%s</h2>" % html.escape(lines[0].strip()))
            lines = lines[1:]
        # a list of shortcuts: every line is "key: what it does"
        if len(lines) >= 3 and all(": " in ln for ln in lines):
            out.append("<ul>")
            for ln in lines:
                key, _sep, rest = ln.partition(": ")
                out.append("<li><strong>%s</strong>: %s</li>" % (html.escape(key.strip()),
                                                                  html.escape(rest.strip())))
            out.append("</ul>")
        else:
            for ln in lines:
                out.append("<p>%s</p>" % html.escape(ln.strip()))
    return "\n".join(out)


def manual_html(code):
    i18n.set_language(code)
    T = i18n.T
    title = "%s %s: %s" % (T("app_name") if i18n.has("app_name") else APP_NAME, APP_VERSION,
                           T("help_title"))
    parts = [
        "<!DOCTYPE html>",
        '<html lang="%s">' % code,
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>%s</title>" % html.escape(title),
        "<style>body{font-family:'Nirmala UI',Segoe UI,sans-serif;font-size:1.1em;"
        "line-height:1.6;max-width:48em;margin:1em auto;padding:0 1em}</style>",
        "</head>",
        "<body>",
        "<h1>%s</h1>" % html.escape(title),
        _blocks_to_html(T("help_text")),
        "<h1>%s</h1>" % html.escape(T("shortcuts_title")),
        _blocks_to_html(T("shortcuts_text")),
        "</body>",
        "</html>",
        "",
    ]
    return "\n".join(parts)


def write_manuals(folder):
    os.makedirs(folder, exist_ok=True)
    written = []
    old = i18n.get_language()
    try:
        for code, _name in i18n.LANGS:
            path = os.path.join(folder, "manual-%s.html" % code)
            with open(path, "w", encoding="utf-8", newline="\r\n") as f:
                f.write(manual_html(code))
            written.append(path)
    finally:
        i18n.set_language(old)
    return written


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    for p in write_manuals(sys.argv[1]):
        print("Wrote", p)
