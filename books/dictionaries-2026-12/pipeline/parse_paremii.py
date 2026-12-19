#!/usr/bin/env python3
"""HTML -> JSONL for paremii (БолмацӀалда надирал рагӀабазул паргьанг,
Билалов): a two-column headword/definition TABLE (re-OCR'd as one combined
crop per page specifically so the two columns stay correctly paired -- see
the single-crop fix applied before this book was re-run), e.g.:

    <tr><td>Бегавул – 2</td><td>1. Росдал хӀаким, (<i>некӀо</i>)
      2. Глава администрации</td></tr>

A definition cell holding more than one sense is numbered "1. ... 2. ...".
Each sense can end in a parenthetical closed-vocab label ("(зоол.)", "(бот.)",
"(межд.)") and/or hold an inline italic usage example. A row with an EMPTY
first cell is a continuation of the previous row's last sense, wrapped onto
a new table at a page boundary (the two OCR crops don't share state across
pages any more than they used to share it across columns).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from html_entries import cut_before, PAGE_MARKER_RE, strip_tags

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLED = ROOT / "assembled"
LABELS_DIR = ROOT / "labels"
OUT_DIR = ROOT / "jsonl"

BOOK = "paremii"
# Not "АВАР АЛИПБА" (the alphabet table page) -- the real dictionary body
# doesn't start until after "ЦЕБЕРАГӀИ" (the author's prose preface, several
# pages), signalled by the first running header that carries the book's
# title + a letter tab rather than being empty.
FRONT_MATTER_MARKER = "<header>БОЛМАЦӀАЛДА НАДИРАЛ РАГӀАБАЗУЛ ПАРГЬАНГ"

ROW_RE = re.compile(r"<tr><td>(?P<head>.*?)</td><td>(?P<def>.*?)</td></tr>", re.S)
SENSE_COUNT_SUFFIX_RE = re.compile(r"\s*[–\-]\s*\d+\s*$")
SENSE_SPLIT_RE = re.compile(r"(?:^|\s)(\d+)\.\s*")
TRAILING_PAREN_RE = re.compile(r"\(([^()]+)\)\s*\.?\s*$")
INLINE_ITALIC_RE = re.compile(r"<i>(.+?)</i>", re.S)
AV_RU_PAIR_RE = re.compile(r"([^,–—]+?)\s+[–—]\s+([^,–—]+?)(?:,\s*|$)")


def load_known_labels(slug: str) -> list[str]:
    path = LABELS_DIR / f"{slug}.json"
    if not path.exists():
        return []
    return sorted(json.loads(path.read_text(encoding="utf-8"))["labels"], key=len, reverse=True)


def split_senses(def_html: str) -> list[str]:
    parts = SENSE_SPLIT_RE.split(def_html)
    # re.split with a capturing group interleaves [pre, num1, body1, num2, body2, ...]
    if len(parts) == 1:
        return [def_html.strip()] if def_html.strip() else []
    pre = parts[0].strip()
    senses = [pre] if pre else []
    it = iter(parts[1:])
    for _num, body in zip(it, it):
        body = body.strip()
        if body:
            senses.append(body)
    return senses


SENTENCE_BOUNDARY_RE = re.compile(r"(?<=[.?!])\s+(?=[А-ЯЁ])")


def _split_dash_pairs(text: str) -> list[dict]:
    """"av1 – ru1. av2 – ru2": split at the dashes; a middle segment holds the
    end of one pair and the start of the next, cut at its last sentence
    boundary. Falls back to a single pair (first dash) -- never drops text."""
    segs = re.split(r"\s+[–—]\s+", text)
    if len(segs) > 2:
        out, cur_av = [], segs[0].strip()
        for mid in segs[1:-1]:
            cuts = list(SENTENCE_BOUNDARY_RE.finditer(mid))
            if not cuts:
                break
            c = cuts[-1]
            out.append({"av": cur_av, "ru": mid[:c.start()].strip()})
            cur_av = mid[c.end():].strip()
        else:
            out.append({"av": cur_av, "ru": segs[-1].strip()})
            return out
    first, rest = text.split(" – ", 1) if " – " in text else re.split(r"\s+[–—]\s+", text, maxsplit=1)
    return [{"av": first.strip(), "ru": rest.strip()}]


def extract_example_and_label(sense_html: str, known_labels: list[str]) -> dict:
    sense: dict = {}
    text = sense_html
    label_m = TRAILING_PAREN_RE.search(strip_tags(text))
    if label_m:
        inner = label_m.group(1).strip()
        matched_label = next((l for l in known_labels if inner == l or inner.startswith(l + " ")), None)
        if matched_label or len(inner) <= 12:
            # strip the trailing "(...)" from the HTML, not just the plain text
            text = re.sub(r"\([^()]*\)\s*\.?\s*$", "", text).strip()
            sense["labels"] = [matched_label or inner]
    examples = []
    for m in INLINE_ITALIC_RE.finditer(text):
        ex_text = strip_tags(m.group(1)).strip()
        if not ex_text:
            continue
        if " – " in ex_text or " — " in ex_text:
            # One <i> span can hold several "av – ru" pairs comma-joined
            # ("Салул авлахъ — песчаная равнина, тулил авлахъ — целина") --
            # extract every pair, not just the first.
            pairs = AV_RU_PAIR_RE.findall(ex_text)
            if pairs and AV_RU_PAIR_RE.sub("", ex_text).strip(" ,;."):
                # the pairs don't account for the whole text (a second dash,
                # or a trailing variant): keep everything, split at the first dash
                examples.extend(_split_dash_pairs(ex_text))
            elif pairs:
                for av, ru in pairs:
                    examples.append({"av": av.strip(), "ru": ru.strip()})
            else:
                examples.append({"av": ex_text})
        else:
            examples.append({"av": ex_text})
    text_wo_examples = INLINE_ITALIC_RE.sub("", text)
    sense["text"] = strip_tags(text_wo_examples).strip()
    if not sense["text"] and examples:
        _recover_text_from_italic_cell(sense, examples)
    if examples:
        sense["examples"] = examples
    return sense


AVAR_HINT_RE = re.compile(r"[Ӏӏ]|гъ|гь|хъ|хь|къ|кь|лъ", re.I)
FIRST_SENTENCE_RE = re.compile(r"^(?P<head>[^.!?]{2,60}[.!?])\s+(?P<rest>\S.*)$", re.S)


def _is_russian(text: str) -> bool:
    """Every word of `text` is a known Russian word (hunspell) -- plain
    Avar words without palochka/digraph can't be told apart by letters."""
    from ru_heuristics import extract_ru_words, hunspell_unknown
    words = extract_ru_words(text)
    return bool(words) and not hunspell_unknown(words)


def _recover_text_from_italic_cell(sense: dict, examples: list[dict]) -> None:
    """The OCR sometimes italicizes a whole definition cell although only the
    illustrative Avar part is italic in print: "<i>На привязи. Досул квер
    кучалзуниб бан буго</i>" is a plain Russian gloss ("На привязи.")
    followed by an italic Avar example. Peel a leading Russian sentence off
    as the gloss; if the cell is a lone Avar phrase with nothing else, it is
    the (Avar) gloss itself -- the book mixes both languages."""
    first = examples[0]
    av = first["av"]
    m = FIRST_SENTENCE_RE.match(av)
    if m and not AVAR_HINT_RE.search(m.group("head")) and _is_russian(m.group("head")):
        sense["text"] = m.group("head").strip()
        first["av"] = m.group("rest").strip()
        return
    if len(examples) == 1 and "ru" not in first:
        sense["text"] = av
        examples.clear()
    elif len(examples) == 1 and not AVAR_HINT_RE.search(first.get("ru", "x" + "Ӏ")):
        sense["text"] = first["ru"]
        del first["ru"]


def build_entries(html: str) -> list[dict]:
    html = cut_before(html, r"ХӀАЖИ БИЛАЛОВ \(РАДЖ\)")
    start = html.find(FRONT_MATTER_MARKER)
    start = html.find("<!--", start) if start != -1 else 0
    body = html[start:] if start != -1 else html
    known_labels = load_known_labels(BOOK)

    entries: list[dict] = []
    page = None
    last_entry: dict | None = None

    for m in re.finditer(r"<!--.*?-->|<tr>.*?</tr>", body, re.S):
        chunk = m.group(0)
        pm = PAGE_MARKER_RE.match(chunk)
        if pm:
            raw = pm.group("page")
            page = int(raw) if raw.isdigit() else None
            continue
        row = ROW_RE.match(chunk)
        if not row:
            continue
        head_html = row.group("head").strip()
        def_html = row.group("def").strip()
        head_plain = strip_tags(head_html)

        if re.fullmatch(r"[«»\"]\s*[А-ЯЁӀ]{1,2}\s*[«»\"]", head_plain):
            # a letter-section divider row printed INSIDE the table itself
            # ("«ГӀ»" with an empty definition cell), not a real headword.
            continue

        if not head_plain:
            if last_entry is not None:
                for sense_html in split_senses(def_html):
                    last_entry["senses"].append(extract_example_and_label(sense_html, known_labels))
            continue

        head_plain = SENSE_COUNT_SUFFIX_RE.sub("", head_plain).strip()
        forms = [f.strip() for f in head_plain.split(",") if f.strip()]
        word = forms[0] if forms else head_plain
        senses = [extract_example_and_label(s, known_labels) for s in split_senses(def_html)]
        if not senses:
            senses = [{"text": ""}]
        entry = {"book": BOOK, "page": page, "word": word, "senses": senses}
        if len(forms) > 1:
            entry["forms"] = forms
        entries.append(entry)
        last_entry = entry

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
