# -*- coding: utf-8 -*-
"""Read an RTF file as plain text. No GUI code and only the standard library.

Notes are plain text, so an RTF file is turned into text: paragraphs, line breaks and tabs
are kept, formatting, pictures and hidden parts (font table, styles, document info ...) are
dropped. Unicode letters (\\uN, used by Word and WordPad for Kannada and Hindi) and code-page
letters (\\'hh) are both understood.
"""
import codecs
import re

_TOKEN = re.compile(
    r"\\([a-zA-Z]{1,32})(-?\d{1,10})? ?"   # 1, 2: control word and number
    r"|\\'([0-9a-fA-F]{2})"                # 3: one byte in the current code page
    r"|\\(.)"                              # 4: control symbol
    r"|([{}])"                             # 5: group
    r"|[\r\n]+"                            # line ends in the file mean nothing
    r"|([^\\{}\r\n]+)",                    # 6: plain text
    re.S)

# A run of \\uN? letters (how WordPad, Word and this program write Kannada and Hindi).
# Read in one step instead of letter by letter: a big note opens many times faster.
# Letters as \\uN?, plain ASCII text, \\par, \\line and \\tab are read together as one
# run, in C-speed steps, instead of token by token: a big Kannada or Hindi note is mostly
# \\uN? letters. _RUN_END finds where such a run stops.
_RUN_END = re.compile(r"[{}\x00-\x09\x0b\x0c\x0e-\x1f\x7f-\xff]"
                      r"|\\(?!u-?\d{1,6} ?\?|(?:par|line|tab)(?![a-zA-Z0-9-]))")
_UWORD = re.compile(r"\\(par|line|tab) ?|[\r\n]+")
_USPLIT = re.compile(r"\\u(-?\d{1,6}) ?\?")
_RUN_WORDS = {"par": "\n", "line": "\n", "tab": "\t"}


def _run_text(run):
    """Turn one run (see _URUN) into text. Kept to C-speed steps: a note of many
    megabytes holds millions of \\uN? letters."""
    run = _UWORD.sub(lambda m: _RUN_WORDS.get(m.group(1), ""), run)
    parts = _USPLIT.split(run)
    numbers = parts[1::2]
    if numbers:
        letters = {}
        for num in set(numbers):
            v = int(num)
            letters[num] = chr(v + 65536 if v < 0 else v)
        parts[1::2] = map(letters.__getitem__, numbers)
    return "".join(parts)

# groups whose text is never shown
_SKIP = set("""
fonttbl colortbl stylesheet info pict object objdata header footer headerl headerr headerf
footerl footerr footerf footnote fldinst themedata colorschememapping latentstyles datastore
xmlnstbl xmlnsdecl listtable listoverridetable rsidtbl generator mmathPr pgdsctbl revtbl
filetbl author operator title subject keywords comment doccomm company category manager
bkmkstart bkmkend nonshppict shppict shpinst sp sn sv protusertbl wgrffmtfilter
""".split())

_CHARS = {
    "par": "\n", "line": "\n", "sect": "\n", "page": "\n", "row": "\n", "cell": "\t",
    "tab": "\t", "emdash": "\u2014", "endash": "\u2013", "bullet": "\u2022",
    "lquote": "\u2018", "rquote": "\u2019", "ldblquote": "\u201c", "rdblquote": "\u201d",
    "emspace": "\u2003", "enspace": "\u2002", "qmspace": "\u2005", "zwj": "\u200d",
    "zwnj": "\u200c", "ltrmark": "\u200e", "rtlmark": "\u200f",
}
_SYMBOLS = {"~": "\u00a0", "_": "\u2011", "-": "", "\\": "\\", "{": "{", "}": "}",
            "\n": "\n", "\r": "\n", "\t": "\t"}

# \fcharsetN -> code page
_CHARSETS = {0: "cp1252", 77: "mac_roman", 128: "cp932", 129: "cp949", 130: "cp1361",
             134: "cp936", 136: "cp950", 161: "cp1253", 162: "cp1254", 163: "cp1258",
             177: "cp1255", 178: "cp1256", 186: "cp1257", 204: "cp1251", 222: "cp874",
             238: "cp1250"}


class RtfError(Exception):
    pass


def _codec(name, fallback="cp1252"):
    try:
        codecs.lookup(name)
        return name
    except (LookupError, ValueError):     # Windows writes odd ones such as \cpg-8534
        return fallback


def looks_like_rtf(data):
    return data.lstrip()[:5] == b"{\\rtf"


def rtf_to_text(data):
    """Plain text from RTF bytes (or str). Raises RtfError if it is not RTF."""
    if isinstance(data, bytes):
        if not looks_like_rtf(data):
            raise RtfError("not_rtf")
        data = data.decode("latin-1")
    elif not data.lstrip().startswith("{\\rtf"):
        raise RtfError("not_rtf")

    out = []                 # pieces of text; may hold lone surrogates from \u
    pending = bytearray()    # \'hh bytes waiting to be decoded together
    ansi = "cp1252"
    fonts = {}               # font number -> code page
    font_no = None           # font being described inside the font table
    # per group: [skip text?, uc count, code page, inside font table?]
    state = [False, 1, None, False]
    stack = []
    skip = 0                 # characters still to skip after a \u
    star = False             # a \* was just seen: the next destination is optional

    def flush():
        if pending:
            cp = state[2] or ansi
            out.append(bytes(pending).decode(cp, errors="replace"))
            pending.clear()

    pos = 0
    n = len(data)
    while pos < n:
        if (not skip and not star and state[1] == 1 and not state[0] and not state[3]
                and data[pos] != "{" and data[pos] != "}"):
            stop = _RUN_END.search(data, pos)
            end = stop.start() if stop is not None else n
            if end > pos:
                flush()
                out.append(_run_text(data[pos:end]))
                pos = end
                continue
        m = _TOKEN.match(data, pos)
        if m is None:            # a lone backslash at the very end
            break
        pos = m.end()
        word, num, hexbyte, sym, brace, text = m.groups()

        if brace:
            skip = 0
            if brace == "{":
                flush()
                stack.append(state)
                state = list(state)
            else:
                flush()
                if stack:
                    state = stack.pop()
                star = False
            continue

        if word is not None:
            if skip:
                skip -= 1
                continue
            if word == "bin":                    # raw binary data follows
                pos += max(0, int(num or 0))
                continue
            if star or word in _SKIP:
                star = False
                if word == "fonttbl":
                    state[3] = True
                else:
                    state[0] = True
                continue
            if state[3]:                         # describing fonts
                if word == "f" and num is not None:
                    font_no = int(num)
                elif word == "fcharset" and num is not None and font_no is not None:
                    cp = _CHARSETS.get(int(num))
                    if cp:
                        fonts[font_no] = _codec(cp)
                elif word == "cpg" and num is not None and font_no is not None:
                    fonts[font_no] = _codec("cp%d" % int(num), fonts.get(font_no, ansi))
                continue
            if word == "ansicpg" and num is not None:
                ansi = _codec("cp%d" % int(num))
                continue
            if word == "uc" and num is not None:
                state[1] = max(0, int(num))
                continue
            if word == "f" and num is not None:
                flush()
                state[2] = fonts.get(int(num))
                continue
            if state[0]:
                continue
            if word == "u" and num is not None:
                flush()
                value = int(num)
                if value < 0:
                    value += 65536
                out.append(chr(value))
                skip = state[1]
                continue
            ch = _CHARS.get(word)
            if ch is not None:
                flush()
                out.append(ch)
            continue

        if hexbyte is not None:
            if skip:
                skip -= 1
                continue
            if not state[0] and not state[3]:
                pending.append(int(hexbyte, 16))
            continue

        if sym is not None:
            if sym == "*":
                star = True
                continue
            if skip:
                skip -= 1
                continue
            if not state[0] and not state[3]:
                ch = _SYMBOLS.get(sym)
                if ch is not None:
                    flush()
                    out.append(ch)
            continue

        if text is not None:
            if skip:
                drop = min(skip, len(text))
                text = text[drop:]
                skip -= drop
            if text and not state[0] and not state[3]:
                if all(ord(c) < 128 for c in text):
                    flush()
                    out.append(text)
                else:                            # 8-bit letters written straight in
                    pending.extend(text.encode("latin-1"))
    flush()

    result = "".join(out)
    # join surrogate pairs that came as two \u words (letters outside the basic plane)
    result = result.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")
    # drop only the line break that ends the last paragraph (every \par adds one);
    # spaces and blank lines that the person typed are kept, so a save changes nothing
    if result.endswith("\n"):
        result = result[:-1]
    return result


def read_rtf_file(path):
    with open(path, "rb") as f:
        return rtf_to_text(f.read())


# Written into every RTF file this program saves. A file without it came from another
# program and may hold formatting that saving from here would drop.
RTF_GENERATOR = b"NotebookLibrary"


def text_to_rtf(text, font="Nirmala UI", size=12):
    """Plain text -> RTF bytes that WordPad and Word open. Every letter outside ASCII is
    written as \\uN (so Kannada and Hindi survive), line breaks become paragraphs.
    Nirmala UI is the Windows font that has both Kannada and Devanagari letters."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    head = ("{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fnil\\fcharset0 %s;}}\r\n" % font
            + "{\\*\\generator %s;}\\viewkind4\\uc1\\pard\\f0\\fs%d " % (RTF_GENERATOR.decode(), size * 2))
    # One table for every different letter in the note, then str.translate does the whole
    # text at C speed (a letter-by-letter loop took seconds for a big note).
    table = {}
    for ch in set(text):
        if ch == "\n":
            table[10] = "\\par\r\n"
        elif ch == "\t":
            table[9] = "\\tab "
        elif ch in "\\{}":
            table[ord(ch)] = "\\" + ch
        elif " " <= ch < "\x7f":
            continue
        else:
            table[ord(ch)] = "".join(
                "\\u%d?" % (unit - 65536 if unit > 32767 else unit)
                for unit in memoryview(ch.encode("utf-16-le", "surrogatepass")).cast("H"))
    body = text.translate(table)
    # the reader drops this last \par again: exact round trip
    return (head + body + "\\par\r\n}\r\n").encode("ascii")
