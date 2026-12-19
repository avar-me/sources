#!/usr/bin/env python3
"""HTML -> JSONL for gamzatov (Словарь устойчивых словосочетаний языка
Расула Гамзатова, Магомедханов): Avar idiom -> Russian translation, each
illustrated by one or more Avar citations from Gamzatov's Собрание
сочинений (volume + page), e.g.:

    <p><b>АХИР БАГЬА</b> окончательная цена (<i>при торговле</i>)
    Гьаниб дида рагӀараб
    КӀиго аслияб рагӀи</p>
    <p><i>Данде гьарурал асарал, т V, гь. 350.</i></p>

Entry boundary: a <p> that starts with <b>...</b> is a new entry, UNLESS
that bold span is a single letter (a section divider page, "<p><b>А</b></p>")
or one of the known front-matter headings.

Within an entry, lines accumulate as `examples[].av` (citation text) until a
line matching the "<i>Source, т. N, гь. M.</i>" citation-source pattern is
seen, which closes the current example. A header line is also folded in if
it duplicates the entry word (running-header artifact from the two-column
days; gamzatov is single-column so this is rare/absent, but cheap to guard).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLED = ROOT / "assembled"
LABELS_DIR = ROOT / "labels"
OUT_DIR = ROOT / "jsonl"

LABEL_PREFIX_RE = re.compile(r"^((?:[а-яёӏ]{2,10}\.\s*,?\s*)+)")

PAGE_MARKER_RE = re.compile(
    r"<!--\s*(?P<ids>[\w,\-]+)\s*·\s*printed\s*p\.(?P<page>[\d?]+)[^>]*-->"
)
SOURCE_RE = re.compile(
    r"<i>(?P<source>[^<>]+?),\s*(?:т\.?\s*(?P<volume>[IVXLCM]+)\s*,\s*)?гь\.?\s*(?P<page>\d+)\.?\s*</i>",
    re.I,
)
TAG_RE = re.compile(r"<[^>]+>")
BOLD_START_RE = re.compile(r"^<b>(.+?)</b>\s*(.*)$", re.S)
# A parenthetical note's italics sometimes wrap only the inside ("(<i>при
# торговле</i>)") and sometimes the parens themselves ("<i>(когда
# уходит)</i>") -- both are the same kind of note, just tagged differently.
# The note's own content must exclude "<"/">" -- otherwise, when one
# malformed note in the text has its closing tag/paren swapped or missing
# (e.g. "<i>(букв.</i> ..." with no matching ")" inside the tag), a bare
# ".+?" can "succeed" by stretching across unrelated tags to the nearest
# later ")</i>" or "(<i>" anywhere else in the string, swallowing
# everything in between into one bogus note.
PAREN_NOTE_RE = re.compile(r"\(<i>([^<>]+?)</i>\)|<i>\(([^<>]+?)\)</i>")
BR_RE = re.compile(r"<br\s*/?>|\n")

FRONT_MATTER_HEADINGS = {"ЛИТЕРАТУРА", "УСЛОВНЫЕ СОКРАЩЕНИЯ"}


def strip_tags(s: str) -> str:
    return TAG_RE.sub("", s).strip()


def is_section_divider(bold_text: str, rest: str = "") -> bool:
    plain = strip_tags(bold_text)
    return len(plain) <= 2 and plain.isupper() and not strip_tags(rest).strip()


def looks_like_headword(bold_text: str) -> bool:
    """A real headword is printed fully UPPERCASE. A citation verse can also
    start a <p> in <b> (re-emphasizing the idiom inside the quoted poem),
    but those are Title-case/lowercase, never fully capitalized -- this is
    what actually distinguishes the two, not "starts with <b>" alone."""
    plain = strip_tags(bold_text)
    letters = [c for c in plain if c.isalpha()]
    return bool(letters) and all(c.isupper() for c in letters)


def iter_pages(html: str):
    """Yield (page_number|None, paragraph_html) for every <p> in the body,
    tracking the most recent page marker."""
    page = None
    pos = 0
    for m in re.finditer(r"<!--.*?-->|<p>.*?</p>", html, re.S):
        chunk = m.group(0)
        pm = PAGE_MARKER_RE.match(chunk)
        if pm:
            raw = pm.group("page")
            page = int(raw) if raw.isdigit() else None
            continue
        if chunk.startswith("<p>"):
            yield page, chunk[3:-4].strip()


def find_body_start(html: str) -> int:
    idx = html.find("<p><b>УСЛОВНЫЕ СОКРАЩЕНИЯ</b></p>")
    if idx == -1:
        return 0
    # body starts at the next page marker after the abbreviations page
    nxt = html.find("<!--", idx)
    return nxt if nxt != -1 else 0


def parse_entry_head(p_html: str) -> tuple[str, str] | None:
    m = BOLD_START_RE.match(p_html)
    if not m:
        return None
    word = strip_tags(m.group(1))
    if is_section_divider(m.group(1), m.group(2)) or word in FRONT_MATTER_HEADINGS:
        return None
    if not looks_like_headword(m.group(1)):
        return None
    return word, m.group(2)


def split_sense_and_note(rest: str) -> tuple[str, str | None]:
    """rest = "окончательная цена (<i>при торговле</i>)" -- the tail of the
    headword's own physical line, already split out of any <br/>-separated
    lines that follow (those are handled line-by-line by the caller). A note
    can also come BEFORE the translation ("(<i>о матери</i>) родная..."), or
    there can be more than one -- collect every "(<i>...</i>)" note wherever
    it sits and remove just that span, instead of only checking the first
    match and truncating everything after it (which silently dropped the
    rest of the translation whenever a note wasn't the very last thing on
    the line)."""
    notes = [strip_tags(m.group(1) or m.group(2)).strip() for m in PAREN_NOTE_RE.finditer(rest)]
    cleaned = PAREN_NOTE_RE.sub("", rest)
    return strip_tags(cleaned).strip(), "; ".join(n for n in notes if n) or None


# A short, non-Avar "(<i>...</i>)" span right after the headword is a
# grammatical label ("погов.", "рел. =") or a gloss note ("букв."), not the
# Avar example boundary -- even though it's genuinely italic, same as the
# real Avar text. Avar almost always shows up with the palochka or one of
# its consonant+palochka digraphs; a span lacking both and short enough to
# be a one/two-word tag is treated as a label/note to skip over, not the
# boundary.
AVAR_HINT_RE = re.compile(r"[Ӏӏ]|гъ|гь|хъ|хь|хӀ|къ|кь|лъ", re.I)
AVAR_WORD_RE = re.compile(r"\S*(?:[Ӏӏ]|гъ|гь|хъ|хь|хӀ|къ|кь|лъ)\S*", re.I)
ITALIC_SPAN_RE = re.compile(r"<i>(.*?)</i>", re.S)


def looks_like_label_span(inner_html: str, known_labels: set[str]) -> bool:
    """A short abbreviation ("кӀ.", "гӏ.") can itself be built from Avar
    letters, so length/digraph checks alone can't rule it out as real Avar
    content -- check it against this book's own label glossary FIRST, not
    guessed. Anything else is a label/note (not the Avar boundary) only if
    it has no Avar marker at all: a Russian valency gloss ("отказать
    кому-л. в чём-л.") or parenthetical aside ("(когда уходит)") can run
    well past a couple of words, but unlike real Avar prose it essentially
    never contains the palochka or one of its other digraphs -- so absence
    of those, not length, is what actually distinguishes it from a short
    genuine Avar quote ("Огь, балагь!")."""
    plain = strip_tags(inner_html).strip().rstrip("=").strip()
    if not plain:
        return True
    if plain in known_labels or plain.rstrip(".") + "." in known_labels:
        return True
    return not AVAR_HINT_RE.search(plain)


def split_translation_from_example(text: str, known_labels: set[str]) -> tuple[str, str]:
    """"= лицом к лицу; с глазу на глаз Цо бихьинчиясда дандчӀвазе..." -- no
    separator at all between the Russian translation and the first
    example's Avar text, in this book's least-structured entries. Pages
    OCR'd after the LANGUAGE_BOUNDARY_RULE fix mark this boundary
    explicitly: the model wraps the first Avar example line in <i>...</i>
    even where the print itself doesn't italicize it, specifically so this
    split can be font-based instead of guessed.

    But <i> isn't exclusively used for that -- genuinely italic grammatical
    labels ("<i>погов.</i> девушка достаётся...") and gloss notes
    ("<i>букв.</i> ...", often inside a "(...)" that isn't itself fully
    italic) were always there too, printed in italics well before the
    boundary-marking fix existed. So rather than treat the first <i> tag as
    the boundary, scan every <i>...</i> span in order and skip past the
    ones that look like a label/note (see looks_like_label_span); the
    first one that doesn't is the real boundary. If none qualifies, fall
    back to the old heuristic, scanning only from AFTER the last skipped
    span (real Avar content between a skipped label and the next tag must
    not be pulled back into the translation just because the fallback
    search started from position 0): Russian essentially never contains
    the palochka or its other digraphs, so the first word that does is a
    cheap signal the Avar example has started."""
    last_end = 0
    for m in ITALIC_SPAN_RE.finditer(text):
        if looks_like_label_span(m.group(1), known_labels):
            last_end = m.end()
            continue
        split_at = m.start()
        sense_part = text[:split_at].rstrip().rstrip("«\"")
        return sense_part, text[split_at:]
    m = AVAR_WORD_RE.search(text[last_end:])
    if not m:
        return text, ""
    word_start = text.rfind(" ", 0, last_end + m.start()) + 1
    return text[:word_start], text[word_start:]


def load_labels(slug: str) -> set[str]:
    path = LABELS_DIR / f"{slug}.json"
    if not path.exists():
        return set()
    return set(json.loads(path.read_text(encoding="utf-8"))["labels"])


def extract_leading_labels(text: str, known_labels: set[str]) -> tuple[list[str], str]:
    """senses[].text often starts with one or more comma-separated closed-
    vocabulary labels ("погов. ...", "перен., ирон. ..."). Only strip a
    prefix token that is actually in this book's own label glossary --
    anything else (an ordinary word that happens to end in a period) is
    left as running text."""
    labels: list[str] = []
    rest = text
    while True:
        m = LABEL_PREFIX_RE.match(rest)
        if not m:
            break
        candidate = m.group(1).strip()
        parts = [p.strip() for p in candidate.rstrip(",").split(",") if p.strip()]
        if not parts or not all(p in known_labels for p in parts):
            break
        labels.extend(parts)
        rest = rest[m.end():].lstrip()
        break  # the regex already greedily consumes all comma-joined labels in one go
    return labels, rest


TOC_LINE_RE = re.compile(r"\.{5,}")


class _Src:
    """Stands in for a SOURCE_RE match once the cited text has been split off
    the front of its "source" group."""

    def __init__(self, source: str, volume, page):
        self._d = {"source": source, "volume": volume, "page": page}

    def group(self, key):
        return self._d[key]


def known_source_titles(html: str) -> list[str]:
    """Bibliographic titles that recur as the source of citations
    ("Данде гьарурал асарал", "Дир Дагъистан"). A citation line that starts
    on the previous page arrives as ONE italic run -- the continuing verse
    lines followed by the reference -- so its "source" group holds the verse
    too; the real title is the longest known title the group ends with."""
    from collections import Counter
    cnt = Counter(m.group("source").strip() for m in SOURCE_RE.finditer(html)
                  if len(m.group("source")) <= 60 and "\n" not in m.group("source"))
    return sorted((t for t, c in cnt.items() if c >= 2), key=len, reverse=True)


CANONICAL_SOURCES = ["Данде гьарурал асарал", "Дир Дагъистан"]
ROMAN = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V", "6": "VI", "7": "VII", "8": "VIII", "9": "IX"}


def _lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def split_source(source: str, titles: list[str]) -> tuple[str, str]:
    """-> (continued citation text, bibliographic title). The title is one of
    the two Gamzatov works this book cites. An exact (case-insensitive) match
    at the end of the group wins outright; only when OCR garbled the title
    ("Данде гьАРуРАл АсАРАл", "Данде гьар урал асарал") is the best fuzzy
    match used: the candidate start with the smallest edit distance, ties
    broken towards the canonical length -- never the first acceptable one,
    which ate the last characters of the cited text."""
    source = source.strip()
    low = source.casefold()
    for canon in CANONICAL_SOURCES:
        if low.endswith(canon.casefold()):
            return source[: len(source) - len(canon)].strip(), canon
    best = None  # (distance, |L - len(canon)|, L, canon)
    for canon in CANONICAL_SOURCES:
        for L in range(len(canon) + 3, len(canon) - 4, -1):
            if len(source) < L:
                continue
            d = _lev(source[-L:].casefold(), canon.casefold())
            if d <= 4:
                cand = (d, abs(L - len(canon)), L, canon)
                if best is None or cand[:2] < best[:2]:
                    best = cand
    if best is not None:
        _d, _off, L, canon = best
        return source[:-L].strip(), canon
    for t in titles:
        if source != t and source.endswith(t):
            return source[: -len(t)].strip(), t
    return "", source


def build_entries(html: str) -> list[dict]:
    start = find_body_start(html)
    titles = known_source_titles(html)
    known_labels = load_labels("gamzatov")
    entries: list[dict] = []
    current: dict | None = None
    pending_example_lines: list[str] = []

    def flush_example(source_m=None):
        nonlocal pending_example_lines
        if current is None:
            pending_example_lines = []
            return
        av_text = "\n".join(l for l in pending_example_lines if l).strip()
        pending_example_lines = []
        if source_m is not None:
            example = {"av": av_text, "source": source_m.group("source").strip()}
            volume = source_m.group("volume")
            vm = re.match(r"^(?P<t>.*?),\s*т\.?\s*(?P<v>[IVXLC\d ()]+?)\.?\s*$", example["source"])
            if vm and not volume:
                # volume garbled by OCR ("т. 1", "т V I", "т. IV("): keep the
                # title clean and the volume in its own field
                example["source"] = split_source(vm.group("t"), titles)[1]
                v = re.sub(r"[ ()]", "", vm.group("v")).upper()
                volume = ROMAN.get(v, v)
            if volume:
                example["volume"] = volume
            example["page"] = int(source_m.group("page"))
            current["examples"].append(example)
        elif av_text:
            current.setdefault("_pending_av", []).append(av_text)

    def process_chunk(raw_chunk: str, is_sense_line: bool = False) -> None:
        """A chunk of text that may contain 0+ inline "<i>Source, т X, гь Y.</i>"
        citations anywhere in it (not necessarily on their own line) -- each
        one closes the example accumulated so far. `is_sense_line` additionally
        splits the leading Russian translation off the front of the very
        first chunk of a new entry, which (in this book's least-structured
        formatting) can run directly into the first example's Avar text with
        no separator at all, e.g. "= лицом к лицу Цо бихьинчиясда...".
        """
        nonlocal pending_example_lines
        pos = 0
        first = True
        for m in SOURCE_RE.finditer(raw_chunk):
            segment = raw_chunk[pos:m.start()]
            if is_sense_line and first:
                sense_part, example_part = split_translation_from_example(segment, known_labels)
                _apply_sense(sense_part)
                segment = example_part
            text = strip_tags(segment)
            if text:
                pending_example_lines.append(text)
            cont, title = split_source(m.group("source"), titles)
            if cont:
                pending_example_lines.append(cont)
            flush_example(_Src(title, m.group("volume"), m.group("page")))
            pos = m.end()
            first = False
        segment = raw_chunk[pos:]
        if is_sense_line and first:
            sense_part, example_part = split_translation_from_example(segment, known_labels)
            _apply_sense(sense_part)
            segment = example_part
        text = strip_tags(segment)
        if text:
            pending_example_lines.append(text)

    def _apply_sense(sense_part: str) -> None:
        sense_text, note = split_sense_and_note(sense_part)
        labels, sense_text = extract_leading_labels(sense_text, known_labels)
        sense = current["senses"][0]
        sense["text"] = sense_text
        if labels:
            sense["labels"] = labels
        if note:
            sense["precomment"] = note

    for page, p_html in iter_pages(html[start:]):
        if TOC_LINE_RE.search(strip_tags(p_html)):
            # the back-of-book alphabetical index ("Э....442") -- past this
            # point there's only the colophon (publisher, print run, ISBN),
            # whose all-caps title line would otherwise be mistaken for one
            # more dictionary headword.
            break
        for i, line in enumerate(BR_RE.split(p_html)):
            line = line.strip()
            if not line:
                continue
            head = parse_entry_head(line) if i == 0 else None
            if head is not None:
                flush_example()
                word, rest = head
                current = {
                    "book": "gamzatov",
                    "page": page,
                    "word": word,
                    "senses": [{"text": ""}],
                    "examples": [],
                    "_pending_av": [],
                }
                entries.append(current)
                process_chunk(rest, is_sense_line=True)
                continue
            if current is None:
                continue
            process_chunk(line)

    flush_example()
    for e in entries:
        leftover = e.pop("_pending_av", [])
        if leftover:
            e.setdefault("examples", []).append({"av": "\n".join(leftover).strip()})
        if not e["examples"]:
            del e["examples"]
    # a bare letter-section heading ("ЧӀА") with no gloss and no example is
    # not a dictionary entry
    entries = [e for e in entries if e["senses"][0].get("text") or e.get("examples")]
    return entries


def main() -> None:
    html = (ASSEMBLED / "gamzatov.html").read_text(encoding="utf-8")
    entries = build_entries(html)
    OUT_DIR.mkdir(exist_ok=True)
    out_path = OUT_DIR / "gamzatov.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"wrote {len(entries)} entries -> {out_path}")


if __name__ == "__main__":
    main()
