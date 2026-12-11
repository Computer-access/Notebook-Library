# -*- coding: utf-8 -*-
"""Helpers for working with text positions.

Windows text boxes count characters in UTF-16 units, but Python counts
code points. They differ for emoji and other rare characters (above U+FFFF).
Almost all notes have none of those, so we check once and skip the conversion.
For big notes the conversion must be fast, so it uses C-speed string methods.
"""
import re
from bisect import bisect_left, bisect_right

_NEWLINE = re.compile("\n")
_ASTRAL = re.compile("[\U00010000-\U0010FFFF]")


def has_astral(text):
    return _ASTRAL.search(text) is not None


def to_u16(text, index, astral=None):
    if astral is None:
        astral = has_astral(text)
    if not astral:
        return index
    return len(text[:index].encode("utf-16-le", "surrogatepass")) // 2


def from_u16(text, pos, astral=None):
    if astral is None:
        astral = has_astral(text)
    if not astral:
        return min(pos, len(text))
    i = 0
    units = 0
    while i < len(text) and units < pos:
        units += 2 if ord(text[i]) > 0xFFFF else 1
        i += 1
    return i


def line_col(text, index):
    """Return (line, column, total_lines), all starting at 1."""
    line = text.count("\n", 0, index) + 1
    col = index - (text.rfind("\n", 0, index) + 1) + 1
    total = text.count("\n") + 1
    return line, col, total


def line_bounds(text, index):
    start = text.rfind("\n", 0, index) + 1
    end = text.find("\n", index)
    if end == -1:
        end = len(text)
    return start, end


def index_of_line(text, line):
    """Start index of a 1-based line number (clamped)."""
    total = text.count("\n") + 1
    line = max(1, min(line, total))
    pos = 0
    for _ in range(line - 1):
        pos = text.find("\n", pos) + 1
    return pos


def percent(index, length):
    if length <= 0:
        return 100
    return int(round(100.0 * index / length))


def split_chunks(text, size=200000):
    """Cut text into pieces of about `size` characters, always at the end of a line."""
    chunks = []
    pos = 0
    n = len(text)
    while pos < n:
        end = min(n, pos + size)
        if end < n:
            nl = text.find("\n", end)
            end = n if nl == -1 or nl - end > size else nl + 1
        chunks.append(text[pos:end])
        pos = end
    return chunks


class PosMap:
    """A note's text together with the conversion between Python indexes and the
    positions used by the text box.

    * The rich text box (small notes) counts a line break as 1 position.
    * The plain Windows edit box (large notes) counts a line break as 2 (\\r\\n).
    * Both count characters above U+FFFF as 2 (UTF-16).
    Newline offsets are listed once, so every conversion is a fast binary search,
    even in a note of many megabytes. It can be built in a background thread.
    """

    def __init__(self, text, plain=False):
        self.text = text
        self.plain = plain
        self.astral = has_astral(text)
        self._nl = None
        self._nl_after = None
        if plain and not self.astral:
            self._build()

    def _build(self):
        self._nl = [m.start() for m in _NEWLINE.finditer(self.text)]
        self._nl_after = [q + i + 2 for i, q in enumerate(self._nl)]

    def line_count(self):
        if self._nl is None:
            self._build()
        return len(self._nl) + 1

    def line_start(self, line):
        """Index where a 1-based line starts (clamped). A binary-search table, so going to
        line 400000 of a big note costs nothing."""
        if self._nl is None:
            self._build()
        line = max(1, min(int(line), len(self._nl) + 1))
        return 0 if line == 1 else self._nl[line - 2] + 1

    def line_of(self, index):
        """1-based line number of an index."""
        if self._nl is None:
            self._build()
        return bisect_left(self._nl, index) + 1

    def to_native(self, index):
        if not self.plain:
            return to_u16(self.text, index, self.astral)
        if self.astral:
            prefix = self.text[:index].replace("\n", "\r\n")
            return len(prefix.encode("utf-16-le", "surrogatepass")) // 2
        if self._nl is None:
            self._build()
        return index + bisect_left(self._nl, index)

    def from_native(self, pos):
        if not self.plain:
            return from_u16(self.text, pos, self.astral)
        if self.astral:                      # rare and slow: walk through the text
            units = 0
            i = 0
            t = self.text
            while i < len(t) and units < pos:
                c = t[i]
                units += (2 if ord(c) > 0xFFFF else 1) + (1 if c == "\n" else 0)
                i += 1
            return i
        if self._nl is None:
            self._build()
        k = bisect_right(self._nl_after, pos)
        return max(0, min(len(self.text), pos - k))
