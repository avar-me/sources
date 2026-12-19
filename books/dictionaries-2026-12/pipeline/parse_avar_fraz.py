#!/usr/bin/env python3
"""HTML -> JSONL for avar-fraz (Авар фразеологияб словарь, МухӀамадханов):
monolingual Avar phraseology -- headword, a grammatical label (пос./valency),
an Avar gloss, an Avar example citation `(Author. Title)` or `(Author,
Title)`, and `Синоним:`/`Антоним:` cross-references, e.g.:

    <p><b>АБАДИЯБ РУКЪ</b> <i>сущ., щиб.</i> Хоб, лахӀту. Нахъияб къоялъ
    рогьалилъ хвана ГӀабидат... (<i>М. Абакар, Эбел</i>)
    <i>Синоним:</i> аллагьасул рукъ. <i>Антоним:</i> дунялалъул рукъ.</p>

Unlike gamzatov (Avar headword, *Russian* translation -- distinguishable by
the palochka, which Russian never has), here the gloss and the example are
BOTH Avar, so there is no script-based signal for where one ends and the
other begins. The one usable signal left is print convention: the gloss is
a short, period-terminated phrase; the example is everything after that
first sentence, up to the citation. This is a weaker heuristic than
gamzatov's and is expected to occasionally mis-split a multi-sentence
gloss -- left for the later LLM review pass, same as the "which word is the
example vs the gloss" ambiguity in gamzatov's least-structured entries.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from html_entries import cut_before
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

BOOK = "avar-fraz"
FRONT_MATTER_HEADINGS = {"КЪОКЪ ГІАРУРАЛ РАГІАБИ", "АВАР АЛФАВИТ"}

# "<i>сущ., диал.</i>" / "<i>гл., лъие.</i>" right after the headword.
LABEL_PREFIX_RE = re.compile(r"^<i>([^<>]+?)\.?</i>\s*")
# "(<i>М. Абакар, Эбел</i>)" or "(<i>ХІ. ГІарипов. Чияр яс</i>)" -- author and
# title are separated by either a period or a comma, inconsistently.
# The italics sometimes wrap only the inside ("(<i>М. Абакар, Эбел</i>)")
# and sometimes the parens themselves ("<i>(Р. ХӀамзатов. ТӀаса рищарал
# кучӀдул)</i>", actually the majority of citations in this book) -- same
# citation either way, just tagged differently. The body itself must
# exclude "<"/">" or a malformed/unpaired instance of one form can make a
# non-greedy ".+?" stretch across unrelated tags to the nearest matching
# close elsewhere in the text.
CITATION_RE = re.compile(
    r"\(<i>(?P<body1>[^<>]+?)\.?</i>\)\.?|<i>\((?P<body2>[^<>]+?)\)\.?</i>\.?"
)
SEE_ALSO_RE = re.compile(r"<i>(Синоним|Антоним)(?:ал)?:</i>\s*(.+?)(?=<i>(?:Синоним|Антоним)|$)", re.S)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


AUTHOR_RE = re.compile(
    r"^(?P<author>(?:[А-ЯӀӏ]{1,2}\.\s*-?\s*){1,3}[А-ЯӀ][\wӀӏ-]*|[А-ЯӀ][\wӀӏ-]*)[.,]\s*(?P<source>.+)$"
)
# initials + surname and nothing else: "(ЦӀ. ХӀамзат)"
AUTHOR_ONLY_RE = re.compile(r"^(?P<author>(?:[А-ЯӀӏ]{1,2}\.\s*-?\s*){1,3}[А-ЯӀ][\wӀӏ-]*)\.?$")
# an initials author followed by a title: "(ТӀ.-ХӀ. Шахтаманов. Мугӏалимги мутагӏилги)"
INITIALS_AUTHOR_RE = re.compile(
    r"^(?P<author>(?:[А-ЯӀӏ]{1,2}\.\s*-?\s*){1,3}[А-ЯӀ][\wӀӏ-]*)\.\s*(?P<source>.+)$"
)


def split_author_title(citation_body: str) -> dict:
    """"(М. Абакар, Эбел)" / "(ХІ. ГІарипов. Чияр яс)" / "(Адалло, ГодекӀан)"
    -- an author (one to three "X." initials plus a capitalized surname, or
    just a bare name) then a comma or period, then the work's title. A naive
    first-period-or-comma split instead cuts the initial off the surname
    ("М" / "Абакар, Эбел") -- the author pattern must be matched as a whole
    before deciding where the real separator is.

    A parenthesised italic that is neither an author/title nor short
    ("(Магӏарулаз кӏкӏуйдул тӏалаялда жаниб хӏучч хъвалаан, … иш лъугьани)") is
    an explanatory note on the expression, not a citation: -> {"note": text}."""
    text = strip_tags(citation_body).strip()
    only = AUTHOR_ONLY_RE.match(text)
    if only:
        return {"author": only.group("author").strip()}
    m = INITIALS_AUTHOR_RE.match(text) or AUTHOR_RE.match(text)
    if not m:
        if len(text) > 70 or len(text.split()) >= 9:
            return {"note": text}
        return {"source": text}
    if len(m.group("source")) > 120:
        return {"note": text}
    return {"author": m.group("author").strip(), "source": m.group("source").strip()}


def split_notes(cits: list[dict]) -> tuple[list[dict], list[str]]:
    return [c for c in cits if "note" not in c], [c["note"] for c in cits if "note" in c]


def extract_see_also(text_with_tags: str) -> tuple[list[dict], str]:
    see_also = []
    kind_map = {"Синоним": "synonym", "Антоним": "antonym"}
    for m in SEE_ALSO_RE.finditer(text_with_tags):
        kind = kind_map[m.group(1)]
        targets = strip_tags(m.group(2)).strip().rstrip(".")
        for target in re.split(r",\s*", targets):
            target = target.strip()
            if target:
                see_also.append({"target": target, "kind": kind})
    cleaned = SEE_ALSO_RE.sub("", text_with_tags)
    return see_also, cleaned


def load_label_map(slug: str) -> dict[str, str]:
    path = LABELS_DIR / f"{slug}.json"
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))["labels"]
    # The glossary page ("Сущ.— существительное") and the body ("сущ.,
    # щиб.") don't always agree on case -- index case-insensitively so
    # both resolve to the same expansion.
    return {k.casefold(): v for k, v in raw.items()}


def expand_label(label: str, label_map: dict[str, str]) -> str:
    """Only the FIRST of a pair ("сущ., щиб.") is this book's own POS
    abbreviation, defined on its glossary page and expandable. The second
    ("щиб.", "лъие.", "сундуе.") is an open-ended valency marker -- which
    interrogative pronoun the governed case answers -- not a closed-
    vocabulary label, so it's never in the glossary and is kept as
    printed."""
    return label_map.get(label.casefold(), label)


def extract_label_prefix(text_with_tags: str, label_map: dict[str, str]) -> tuple[list[str], str]:
    m = LABEL_PREFIX_RE.match(text_with_tags)
    if not m:
        return [], text_with_tags
    parts = [p.strip() for p in m.group(1).split(",") if p.strip()]
    # A real label list is a handful of short abbreviations ("гл.",
    # "сущ., щиб."). On at least one page the whole gloss got italicized
    # along with the label by mistake ("<i>гл. Лъида хадув вугониги
    # валагьизе, бер тӀаса босунгьутӀизе.</i>") -- a long comma-split
    # "part" there is actual content, not another label, so don't treat
    # any of it as a label and let the gloss/example split further down
    # recover the real text instead of silently losing it.
    if not parts or any(len(p) > 12 for p in parts):
        return [], text_with_tags
    labels = [expand_label(p.rstrip(".") + ".", label_map) for p in parts]
    return labels, text_with_tags[m.end():]


def split_gloss_and_example(text: str) -> tuple[str, str]:
    """No script-based signal here (both are Avar) -- fall back to "the
    gloss is the first sentence" and accept the occasional false split on a
    genuinely multi-sentence gloss."""
    sentences = SENTENCE_SPLIT_RE.split(text, maxsplit=1)
    if len(sentences) == 1:
        return sentences[0].strip(), ""
    return sentences[0].strip(), sentences[1].strip()


def build_entries(html: str) -> list[dict]:
    html = cut_before(html, r"<header>АВАР МАЦӀАЛЪУЛ ФРАЗЕОЛОГИЯ</header>")
    start = find_body_start(html, *FRONT_MATTER_HEADINGS)
    label_map = load_label_map(BOOK)
    entries: list[dict] = []

    for page, p_html in iter_pages(html[start:]):
        for i, line in enumerate(split_lines(p_html)):
            m = BOLD_START_RE.match(line) if i == 0 else None
            if m is None or is_section_divider(m.group(1), m.group(2)) or not looks_like_headword(m.group(1)):
                # a continuation line (citation/see-also) belonging to the
                # previous entry, split across a page or <p> boundary
                if entries and line.strip():
                    _merge_continuation(entries[-1], line, label_map)
                continue
            word = strip_tags(m.group(1))
            rest = m.group(2)
            see_also, rest = extract_see_also(rest)
            citations, notes = split_notes([split_author_title((cm.group("body1") or cm.group("body2"))) for cm in CITATION_RE.finditer(rest)])
            rest_no_citation = CITATION_RE.sub("", rest)
            labels, rest_no_citation = extract_label_prefix(rest_no_citation.strip(), label_map)
            gloss, example_text = split_gloss_and_example(strip_tags(rest_no_citation))
            sense: dict = {"text": gloss}
            if labels:
                sense["labels"] = labels
            if notes:
                sense["comment"] = " ".join(notes)
            entry: dict = {"book": BOOK, "page": page, "word": word, "senses": [sense]}
            if example_text or citations:
                example = {"av": example_text}
                if citations:
                    example.update(citations[0])
                entry["examples"] = [example]
            if see_also:
                entry["see_also"] = see_also
            entries.append(entry)

    return entries


LETTER_HEADING_RE = re.compile(r"^[А-ЯЁ][ЪЬӀ]?$")


PRINT_MARK_RE = re.compile(r"^\d+\s+Заказ\s+\d+$")


def _merge_continuation(entry: dict, line: str, label_map: dict[str, str]) -> None:
    plain = strip_tags(line).strip()
    if LETTER_HEADING_RE.match(plain):
        return  # a bare letter-section heading ("ХӀ"), not text of the entry above
    if PRINT_MARK_RE.match(plain):
        return  # the printer's order-number line at the foot of a page
    if not entry["senses"][0].get("text") and not entry.get("examples"):
        # the headword ended a page; its definition ("<i>сущ.</i> ...") opens
        # the next one -- that is the gloss, not an example
        sa, line_wo = extract_see_also(line)
        if sa:
            entry.setdefault("see_also", []).extend(sa)
        cits, notes = split_notes([split_author_title((cm.group("body1") or cm.group("body2"))) for cm in CITATION_RE.finditer(line_wo)])
        labels, body = extract_label_prefix(CITATION_RE.sub("", line_wo).strip(), label_map)
        gloss, example_text = split_gloss_and_example(strip_tags(body))
        if gloss:
            entry["senses"][0]["text"] = gloss
            if labels:
                entry["senses"][0]["labels"] = labels
            if notes:
                entry["senses"][0]["comment"] = " ".join(notes)
            if example_text or cits:
                ex = {"av": example_text}
                if cits:
                    ex.update(cits[0])
                entry["examples"] = [ex]
            return
    see_also, line = extract_see_also(line)
    if see_also:
        entry.setdefault("see_also", []).extend(see_also)
    citations, notes = split_notes([split_author_title((cm.group("body1") or cm.group("body2"))) for cm in CITATION_RE.finditer(line)])
    text = strip_tags(CITATION_RE.sub("", line)).strip()
    if notes:
        sense = entry["senses"][-1]
        sense["comment"] = (sense.get("comment", "") + " " + " ".join(notes)).strip()
    if not text and not citations:
        return
    examples = entry.setdefault("examples", [{"av": ""}])
    last = examples[-1]
    if text:
        last["av"] = (last.get("av", "") + "\n" + text).strip()
    if citations and "source" not in last and "author" not in last:
        last.update(citations[0])


def demote_citation_only_examples(entries) -> None:
    """Example with no Avar text, only a citation: keep the citation as a
    sense comment instead of an example with empty `av`."""
    for e in entries:
        keep = []
        for ex in e.get("examples", []):
            if ex.get("av"):
                keep.append(ex)
                continue
            cite = ", ".join(x for x in (ex.get("author"), ex.get("source")) if x)
            if cite and e.get("senses"):
                s0 = e["senses"][-1]
                s0["comment"] = (s0.get("comment", "") + " " if s0.get("comment") else "") + f"({cite})"
            elif cite:
                keep.append(ex)
        if keep:
            e["examples"] = keep
        else:
            e.pop("examples", None)


def main() -> None:
    html = (ASSEMBLED / f"{BOOK}.html").read_text(encoding="utf-8")
    entries = build_entries(html)
    demote_citation_only_examples(entries)
    OUT_DIR.mkdir(exist_ok=True)
    out_path = OUT_DIR / f"{BOOK}.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"wrote {len(entries)} entries -> {out_path}")


if __name__ == "__main__":
    main()
