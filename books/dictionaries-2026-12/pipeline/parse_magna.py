#!/usr/bin/env python3
"""HTML -> JSONL for magna (МагӀарул болмацӀалъул магӀнавияб словарь,
ГӀабасил МахӀамад): monolingual Avar explanatory dictionary. Much more
uniformly formatted than avar-fraz/gamzatov -- one <p> per logical piece:

    <p><b>АБА́ДИЯЛЪЕГО</b> гьоркьоб къотӀунгутӀи бихьизабулеб хӀал.</p>
    <p>Кидаголъе букӀин бицунеб рагӀи.</p>
    <p><i>Абадиялъего дун дур йигилан,</i></p>
    <p><i>Дуца абураб къо – къисматалъул гьа.</i></p>

Unlike avar-fraz/gamzatov, the example here is NOT a separate "(Author.
Title)" citation -- it's an *entirely italic* <p> (often several, one per
printed line of a poem), ended by a trailing parenthetical that is a
closed-vocabulary source LABEL, not a citation ("(кечӀ)" = song, "(кӀ.)" =
from speech, "(кици)" = proverb, "(х.к.)" = folk song), going to
`examples[].labels`, not `examples[].author/source`.

A plain (non-italic) <p> between the headword and the first italic <p> is a
continuation of the *definition* (a second sentence), not an example --
italic is what marks "this is illustrative quoted text" in this book.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from html_entries import (
    BOLD_START_RE,
    find_body_start,
    is_section_divider,
    iter_pages,
    looks_like_headword,
    split_lines,
    strip_tags,
)

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLED = ROOT / "assembled"
LABELS_DIR = ROOT / "labels"
OUT_DIR = ROOT / "jsonl"


def load_known_labels(slug: str) -> list[str]:
    """Longest-first, so a multi-part abbreviation like "гӀ.м." (itself
    containing a period) is recognized as the single token this book's own
    abbreviation glossary says it is, instead of a generic "letters+dot"
    regex splitting it at the first internal period it happens to contain."""
    path = LABELS_DIR / f"{slug}.json"
    if not path.exists():
        return []
    labels = json.loads(path.read_text(encoding="utf-8"))["labels"]
    return sorted(labels, key=len, reverse=True)


def load_label_map(slug: str) -> dict[str, str]:
    path = LABELS_DIR / f"{slug}.json"
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))["labels"]
    # Its own glossary page (p.10) sometimes prints an abbreviation with an
    # internal space ("х. к.") that the body never repeats ("х.к."), and a
    # multi-letter one ("ГӀ.М.") sometimes appears re-cased in running text
    # -- index by a space-stripped, casefolded key so every spelling of the
    # same abbreviation resolves to one expansion.
    return {re.sub(r"\s+", "", k).casefold(): v for k, v in raw.items()}


SOURCE_SUFFIX_RE = re.compile(r"-[нН]\.?$")


def expand_label(label: str, label_map: dict[str, str]) -> str:
    """Examples cite their source as a bare Avar word ("кici", "хабар" --
    already self-explanatory, left as printed), this book's own glossary
    abbreviation ("кӀ." -> "кӀалъаялдасан"), or that abbreviation with an
    Avar instrumental suffix tacked on, "from X" ("х.к-н" = from "х.к.").
    Expand only what the glossary actually defines."""
    key = re.sub(r"\s+", "", label).casefold()
    if key in label_map:
        return label_map[key]
    stripped = SOURCE_SUFFIX_RE.sub("", key)
    if stripped != key:
        if not stripped.endswith("."):
            stripped += "."
        if stripped in label_map:
            return label_map[stripped]
    return label

BOOK = "magna"
FRONT_MATTER_HEADINGS = {"ШАРТИИЯЛ КЪОКЪ", "АВАР АЛФАВИТ"}
# The book's own back-of-book index (letter -> starting page, "А.....12")
# must not be parsed as dictionary entries -- it's reached after the body,
# so rather than guess an end marker, entries stop once pages stop
# decreasing the "dots leader" ratio; simpler and robust: a TOC line is
# recognizable by a run of "." characters, which never appears in prose.
TOC_LINE_RE = re.compile(r"\.{5,}")
END_OF_BODY_RE = re.compile(r"^\s*ТӀЕХЬАЛДА\s+РУГО", re.I)

FULLY_ITALIC_RE = re.compile(r"^<i>(.+)</i>$", re.S)
TRAILING_PAREN_RE = re.compile(r"\(([^()]+)\)\s*\.?\s*$")


def is_toc_line(plain_text: str) -> bool:
    return bool(TOC_LINE_RE.search(plain_text))


def extract_gloss_paren(
    text: str, known_labels: list[str], label_map: dict[str, str]
) -> tuple[str, list[str], str | None]:
    """A headword's own definition sometimes ends with "(гӀ.м. вечность)" --
    a closed-vocab label (гӀ.м. = "русское слово"/Russian gloss marker, etc.)
    plus a free-text comment, as opposed to the plain "(кечӀ)"-style bare
    source label seen on examples. The label is matched against this book's
    own abbreviation glossary (longest-first) rather than a generic
    "letters+dot" regex, since several real labels ("гӀ.м.", "х.к.") contain
    an internal period a generic pattern would split at; the stored label is
    that glossary's own expansion, not the raw abbreviation."""
    m = re.search(r"\(([^()]+)\)\s*$", text)
    if not m:
        return text, [], None
    inner = m.group(1).strip()
    for label in known_labels:
        if inner == label or inner.startswith(label + " "):
            comment = inner[len(label):].strip()
            cleaned = text[: m.start()].strip()
            return cleaned, [expand_label(label, label_map)], comment or None
    return text, [], None


def close_trailing_label(text: str, label_map: dict[str, str]) -> tuple[str, list[str]]:
    """A bare "(кечӀ)" / "(кӀ.)" / "(кици)" / "(халкь. кечӀ)" at the very end
    of an example -- a closed-vocabulary source label, not a citation. Stored
    expanded via this book's own glossary page when it's one of its
    abbreviations; a full Avar word ("кici", "хабар") isn't in that glossary
    (it's not abbreviated) and is kept as printed."""
    m = TRAILING_PAREN_RE.search(text)
    if not m:
        return text, []
    label = strip_tags(m.group(1)).strip()
    cleaned = text[: m.start()].strip()
    return cleaned, [expand_label(label, label_map)] if label else []


def split_senses(text: str) -> list[str]:
    """A headword's definition is sometimes several distinct senses packed
    into one line, separated by ";" ("рагӀи; сверел; жо." = 3 senses) --
    unlike a comma, which this book uses within a single sense's own list of
    near-synonyms."""
    return [p.strip() for p in text.split(";") if p.strip()] or [text]


def build_entries(html: str) -> list[dict]:
    start = find_body_start(html, *FRONT_MATTER_HEADINGS)
    known_labels = load_known_labels(BOOK)
    label_map = load_label_map(BOOK)
    entries: list[dict] = []
    current: dict | None = None
    in_example_mode = False
    example_lines: list[str] = []

    def flush_example():
        nonlocal example_lines, in_example_mode
        if current is not None and example_lines:
            joined = "\n".join(example_lines)
            text, labels = close_trailing_label(joined, label_map)
            example: dict = {"av": text}
            if labels:
                example["labels"] = labels
            current.setdefault("examples", []).append(example)
        example_lines = []
        in_example_mode = False

    for page, p_html in iter_pages(html[start:]):
        if END_OF_BODY_RE.match(strip_tags(p_html)):
            break  # the book's own table of contents and imprint follow
        for i, line in enumerate(split_lines(p_html)):
            if is_toc_line(strip_tags(line)):
                continue
            m = BOLD_START_RE.match(line) if i == 0 else None
            if m is not None and not is_section_divider(m.group(1), m.group(2)) and looks_like_headword(m.group(1)):
                flush_example()
                word = strip_tags(m.group(1))
                def_text = strip_tags(m.group(2)).strip()
                def_text, labels, comment = extract_gloss_paren(def_text, known_labels, label_map)
                senses = [{"text": t} for t in split_senses(def_text)]
                # the trailing "(гӀ.м. ...)" gloss/comment sat at the very
                # end of the whole definition, so it belongs to the last of
                # the ";"-separated senses, not every one of them.
                if labels:
                    senses[-1]["labels"] = labels
                if comment:
                    senses[-1]["comment"] = comment
                current = {"book": BOOK, "page": page, "word": word, "senses": senses}
                entries.append(current)
                in_example_mode = False
                continue
            if current is None:
                continue
            im = FULLY_ITALIC_RE.match(line)
            if im is not None:
                in_example_mode = True
                line_text = strip_tags(im.group(1)).strip()
                example_lines.append(line_text)
                # Examples are not individually tagged -- several consecutive
                # <i> lines can be one multi-line poem citation with a
                # single label at the very end, or several independent
                # one-liners each with their own "(label)". The trailing
                # "(...)" on THIS line (not just the fully joined text) is
                # what actually closes an example here, so check per line.
                if TRAILING_PAREN_RE.search(line_text):
                    flush_example()
                continue
            text = strip_tags(line)
            if not text:
                continue
            if in_example_mode:
                # a non-italic line can't continue an in-progress italic
                # example in this book -- treat it as closing the example
                flush_example()
            # a plain continuation line before any example started: more definition
            if not current.get("examples"):
                current["senses"][-1]["text"] = (current["senses"][-1]["text"] + " " + text).strip()
            else:
                example_lines.append(text)

    flush_example()
    return entries


def main() -> None:
    html = (ASSEMBLED / f"{BOOK}.html").read_text(encoding="utf-8")
    entries = build_entries(html)
    OUT_DIR.mkdir(exist_ok=True)
    out_path = OUT_DIR / f"{BOOK}.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"wrote {len(entries)} entries -> {out_path}")


if __name__ == "__main__":
    main()
