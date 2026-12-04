# -*- coding: utf-8 -*-
"""Searching inside one note. No GUI code, so it can be tested on its own.

Whole-word search needs care for Kannada and Hindi: the vowel signs and the virama
are not "letters" for Python's \\b, so \\b would cut a word in the middle. We build
our own word boundaries that treat the whole Kannada and Devanagari blocks (except
the Devanagari danda) and the joiners as part of a word.
"""
import re
from collections import namedtuple

# characters that can be part of a word
WORD_CHARS = r"\w\u200c\u200d\u0300-\u036f\u0900-\u0963\u0966-\u097f\u0c80-\u0cff"
_BEFORE = "(?<![%s])" % WORD_CHARS
_AFTER = "(?![%s])" % WORD_CHARS

Hit = namedtuple("Hit", "start end line snippet")


class PatternError(Exception):
    pass


_SPECIAL = re.compile(r"([.^$*+?{}\[\]\\|()])")


def escape_plain(text):
    """Make typed text safe inside a regular expression. Unlike re.escape, spaces, letters
    and other harmless characters are left alone, so the expression stays easy to read
    (a screen reader does not say "backslash space")."""
    return _SPECIAL.sub(r"\\\1", text)


def build_pattern(query, match_case=False, whole_word=False, regex=False):
    """Compile the search. Raises PatternError for an empty or invalid pattern."""
    if not query:
        raise PatternError("empty")
    body = query if regex else re.escape(query)
    if whole_word:
        body = _BEFORE + "(?:" + body + ")" + _AFTER
    flags = 0 if match_case else re.IGNORECASE
    if regex:
        flags |= re.MULTILINE
    try:
        pattern = re.compile(body, flags)
    except re.error as exc:
        raise PatternError(str(exc))
    return pattern


def find_next(text, pattern, start):
    """First match at or after `start`. Returns (match, wrapped) or (None, False).

    A match of zero length (possible with a regular expression) is skipped.
    """
    pos = start
    while True:
        m = pattern.search(text, pos)
        if m is None:
            break
        if m.end() > m.start():
            return m, False
        pos = m.end() + 1
        if pos > len(text):
            break
    if start > 0:
        m, _ = find_next(text, pattern, 0)
        if m is not None:
            return m, True
    return None, False


def find_prev(text, pattern, before):
    """Last match that ends at or before `before`. Returns (match, wrapped) or (None, False)."""
    # Search the whole text and keep matches that end before `before`. Cutting the text at
    # `before` (finditer's endpos) would make look-aheads such as the whole-word check see a
    # false end of text, so half a word could match.
    last = None
    for m in pattern.finditer(text):
        if m.start() >= before:
            break
        if before >= m.end() > m.start():
            last = m
    if last is not None:
        return last, False
    wrapped = None
    for m in pattern.finditer(text, before):
        if m.end() > m.start():
            wrapped = m
    if wrapped is not None:
        return wrapped, True
    return None, False


def count_matches(text, pattern, limit=None):
    n = 0
    for m in pattern.finditer(text):
        if m.end() > m.start():
            n += 1
            if limit and n >= limit:
                break
    return n


def match_number(text, pattern, match):
    """(number, total) of a match: 'match 3 of 17'."""
    number = total = 0
    for m in pattern.finditer(text):
        if m.end() == m.start():
            continue
        total += 1
        if m.start() == match.start() and m.end() == match.end():
            number = total
    return number, total


def snippet_at(text, start, end=None, width=90):
    """The text of the line holding `start`, shortened."""
    ls = text.rfind("\n", 0, start) + 1
    le = text.find("\n", start)
    if le == -1:
        le = len(text)
    line = text[ls:le].strip()
    if len(line) > width:
        line = line[:width].rstrip() + "..."
    return line


def find_all(text, pattern, limit=5000):
    """Every match as a list of Hit(start, end, line, snippet). Line numbers start at 1."""
    hits = []
    line = 1
    last_pos = 0
    for m in pattern.finditer(text):
        if m.end() == m.start():
            continue
        line += text.count("\n", last_pos, m.start())
        last_pos = m.start()
        hits.append(Hit(m.start(), m.end(), line, snippet_at(text, m.start())))
        if len(hits) >= limit:
            break
    return hits


def replace_all(text, pattern, replacement, regex=False):
    """Returns (new_text, count). Without `regex` the replacement is used exactly as typed."""
    if regex:
        try:
            return pattern.subn(replacement, text)
        except (re.error, IndexError) as exc:
            raise PatternError(str(exc))
    return pattern.subn(lambda m: replacement, text)
