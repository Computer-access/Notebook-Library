# -*- coding: utf-8 -*-
"""Ready-made searches, so nobody needs to know regular expressions.

Each search is a pattern kept in a category. The person picks a category and then a search
("Email address", "Date, like 14/11/2026", "Repeated word" ...). The program keeps the
pattern to itself and only speaks the name.

CATEGORIES: list of (category_key, [(item_key, regex, force_case), ...])
TYPED:      searches that need a few words from the person (starts with ..., any of ...)
The visible names live in i18n.py as "pc_<category>", "pt_<item>" and, for typed searches,
"pi_<item>" (the question that is asked).
"""
import re

from .search_tools import WORD_CHARS

W = WORD_CHARS

CATEGORIES = [
    ("numbers", [
        ("number", r"\d+", False),
        ("decimal", r"\d+[.,]\d+", False),
        ("year", r"(?<!\d)(?:19|20)\d{2}(?!\d)", False),
        ("amount", r"(?:\u20b9|Rs\.?|INR)\s?\d[\d,]*(?:\.\d+)?", False),
        ("percent", r"\d+(?:[.,]\d+)?\s?%", False),
    ]),
    ("dates", [
        ("date_slash", r"(?<!\d)\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}(?!\d)", False),
        ("date_iso", r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)", False),
        ("time", r"(?<!\d)\d{1,2}:\d{2}(?::\d{2})?(?:\s?[AaPp][Mm])?", False),
        ("month", r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
                  r"|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b", False),
    ]),
    ("contacts", [
        ("email", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", False),
        ("web", r"(?:https?://|www\.)[^\s<>\"']+", False),
        ("phone", r"(?<!\d)\+?\d[\d\s-]{8,}\d(?!\d)", False),
    ]),
    ("lines", [
        ("blank_line", r"^[ \t]*\n", False),
        ("long_line", r"^.{200,}$", False),
        ("numbered_line", r"^[ \t]*\d+[.)][ \t]", False),
        ("extra_spaces", r" {2,}", False),
        ("trailing", r"[ \t]+$", False),
        ("tab", r"\t", False),
    ]),
    ("words", [
        ("kannada", r"[\u0c80-\u0cff\u200c\u200d]+", False),
        ("hindi", r"[\u0900-\u0963\u0966-\u097f\u200c\u200d]+", False),
        ("english", r"[A-Za-z]+(?:'[A-Za-z]+)?", False),
        ("caps", r"(?<![A-Za-z])[A-Z]{2,}(?![A-Za-z])", True),
        # a named group, so it still works when put inside a person's own expression
        ("repeated", r"(?<![%s])(?P<rpt>[%s]+)\s+(?P=rpt)(?![%s])" % (W, W, W), False),
    ]),
]

# Small building blocks for writing one's own expression (key, regex). "group" is special:
# the Find window puts brackets around the selected text.
BASICS = [
    ("any_char", "."),
    ("digit", r"\d"),
    ("word_letter", "[%s]" % W),        # a letter of a word in any script, vowel signs included
    ("space", r"\s"),
    ("one_or_more", "+"),
    ("zero_or_more", "*"),
    ("optional", "?"),
    ("any_text", ".*?"),
    ("line_start", "^"),
    ("line_end", "$"),
    ("or", "|"),
    ("group", "()"),
]

# searches that ask for text first: key -> function(text) -> regex
TYPED = {
    "lines_start": lambda t: r"^[ \t]*" + re.escape(t) + r".*$",
    "lines_end": lambda t: r"^.*" + re.escape(t) + r"[ \t]*$",
    "any_of": lambda t: "(?<![%s])(?:%s)(?![%s])" % (
        W, "|".join(re.escape(w.strip()) for w in re.split(r"[,\u0964;]", t) if w.strip()) or "(?!)", W),
    "words_start": lambda t: "(?<![%s])%s[%s]*" % (W, re.escape(t), W),
    "words_end": lambda t: "(?<![%s])[%s]*%s(?![%s])" % (W, W, re.escape(t), W),
}
TYPED_KEYS = list(TYPED)


def lookup(item_key):
    """(regex, force_case) of a ready-made search."""
    for _cat, items in CATEGORIES:
        for key, regex, force_case in items:
            if key == item_key:
                return regex, force_case
    raise KeyError(item_key)


def typed_regex(key, text):
    return TYPED[key](text.strip())
