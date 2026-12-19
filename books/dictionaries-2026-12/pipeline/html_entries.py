#!/usr/bin/env python3
"""Shared low-level HTML-walking helpers for the per-book dictionary
parsers (parse_gamzatov.py, parse_avar_fraz.py, ...).

Lesson learned from gamzatov: this corpus's own OCR output is NOT
consistently formatted within a single book, let alone across books -- the
same logical "entry" can have its example/citation lines as separate <p>
tags, <br/>-joined within one <p>, joined by a literal newline character
within one <p>, or (worst case) run together as one unbroken string with no
separator at all between the translation and the first example. Every
parser needs the same line-splitting and page-tracking primitives; only the
per-field regexes (what a "citation" or "label" looks like) are book-specific.
"""
from __future__ import annotations

import re

PAGE_MARKER_RE = re.compile(
    r"<!--\s*(?P<ids>[\w,\-]+)\s*·\s*printed\s*p\.(?P<page>[\d?]+)[^>]*-->"
)
TAG_RE = re.compile(r"<[^>]+>")
BOLD_START_RE = re.compile(r"^<b>(.+?)</b>\s*(.*)$", re.S)
BR_RE = re.compile(r"<br\s*/?>|\n")


def strip_tags(s: str) -> str:
    return TAG_RE.sub("", s).strip()


def is_section_divider(bold_text: str, rest: str = "") -> bool:
    """A single-letter (or two-letter digraph) <p><b>А</b></p> page marking
    the start of that letter's section -- not a real headword. If text
    follows the bold letter on the same line it is a real one-letter entry
    ("<b>А</b> ин абураб глаголияб цӀаралъул амрияб форма", "<b>АБ</b> ..."),
    not a divider."""
    plain = strip_tags(bold_text)
    return len(plain) <= 2 and plain.isupper() and not strip_tags(rest).strip()


def looks_like_headword(bold_text: str) -> bool:
    """A real headword is printed fully UPPERCASE. Bold is also used inside
    citation text to re-emphasize the idiom being illustrated, but that's
    always Title-case/lowercase -- never fully capitalized -- which is what
    actually distinguishes the two, not "is this <p> bold-first" alone."""
    plain = strip_tags(bold_text)
    letters = [c for c in plain if c.isalpha()]
    return bool(letters) and all(c.isupper() for c in letters)


def iter_pages(html: str):
    """Yield (page_number|None, paragraph_html) for every top-level <p> (and
    <header>) in `html`, tracking the most recently seen page marker."""
    page = None
    for m in re.finditer(r"<!--.*?-->|<p>.*?</p>|<header>.*?</header>", html, re.S):
        chunk = m.group(0)
        pm = PAGE_MARKER_RE.match(chunk)
        if pm:
            raw = pm.group("page")
            page = int(raw) if raw.isdigit() else None
            continue
        if chunk.startswith("<p>"):
            yield page, chunk[3:-4].strip()


def find_body_start(html: str, *markers: str) -> int:
    """Index of the first page marker strictly after the last of `markers`
    (book front matter: title page, abbreviation key, alphabet table, ...).
    Falls back to 0 (whole document) if none of the markers are found."""
    idx = -1
    for marker in markers:
        found = html.find(marker)
        if found > idx:
            idx = found
    if idx == -1:
        return 0
    nxt = html.find("<!--", idx)
    return nxt if nxt != -1 else 0


def split_lines(p_html: str) -> list[str]:
    return [line.strip() for line in BR_RE.split(p_html) if line.strip()]


def cut_before(html: str, pattern: str, min_frac: float = 0.5) -> str:
    """Drop everything from the page that first contains `pattern` (searched
    only in the last part of the document) to the end -- the book's own
    afterword, imprint or publisher's address list, which otherwise gets
    glued onto the last real entry as extra examples/senses."""
    m = re.compile(pattern).search(html, int(len(html) * min_frac))
    if not m:
        return html
    cut = html.rfind("<!--", 0, m.start())
    return html[:cut] if cut != -1 else html[:m.start()]
