#!/usr/bin/env python3
"""HTML -> JSONL for ru-av-fraz (Русско-аварский фразеологический словарь,
Махач Магомедханов): the reverse direction from the other 4 books -- a
Russian headword phrase translated into Avar, e.g.:

    <p><b>1. Ад кромешный.</b> <i>ЖужахӀалъул тӀиналде ккараб хӀал;
      къиямасеб къо чӀараб хӀал.</i></p>
    <p>Бывают в «тёмном царстве» и такие случаи... <i>Гьеб «бецӀаб
      ханлъиялда»...</i></p>
    <p><i>Н. Добролюбов. Тёмное царство.</i></p>

Headword boundary here is NOT "fully uppercase bold" (gamzatov/avar-fraz/
magna's signal) -- Russian headwords are ordinary sentence case. It is
instead "bold text starting with a sense number": "<b>N. ...</b>".

The Avar translation right after the Russian headword is sometimes italic,
sometimes bold (when a valency label -- "<i>кого, чья.</i>" -- comes between
them); either way it is the first run of fully-Avar (palochka-bearing or
just non-Russian) text on that line, so detected by content, not by tag.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from html_entries import cut_before, find_body_start, is_section_divider, iter_pages, split_lines, strip_tags
from parse_avar_fraz import AUTHOR_RE

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLED = ROOT / "assembled"
OUT_DIR = ROOT / "jsonl"

BOOK = "ru-av-fraz"
FRONT_MATTER_HEADINGS = {"УСЛОВНЫЕ СОКРАЩЕНИЯ"}

HEAD_RE = re.compile(r"^<b>(?P<n>\d+)\.\s*(?P<phrase>.+?)\.?</b>\s*(?P<rest>.*)$", re.S)
TAGGED_SPAN_RE = re.compile(r"<(i|b)>(.+?)</\1>", re.S)
VALENCY_LABEL_RE = re.compile(r"^<i>([^<>]{1,30}?)\.</i>\s*")

# A whole separate entry type interleaved with the numbered ones: a bare
# cross-reference pointing a non-canonical phrasing (a different aspect,
# "взять за горло", at its own alphabetical position) to the entry that
# actually defines it ("брать за горло"). Always one single-line <p>, e.g.
# "<p><b>взять за горло</b> <i>см.</i> <b>брать за горло</b></p>" -- unlike
# the numbered entries it carries no translation/example of its own, so it
# must be recognized as its own entry (not folded into whatever numbered
# entry happened to precede it, which silently merged dozens of unrelated
# entries together before this was added). The <b> around either side is
# sometimes missing (an OCR inconsistency, not a different pattern).
SEE_ALSO_LINE_RE = re.compile(
    r"^(?:<b>)?(?P<phrase>[^<]+?)(?:</b>)?\s*<i>см\.</i>\s*(?:<b>)?(?P<target>[^<]+?)(?:</b>)?\.?(?P<tail>(?:\s*<.*)?)\s*$", re.S
)


AVAR_MARKER_RE = re.compile(r"[Ӏӏ]|г[ъь]|х[ъь]|к[ъь]|лъ", re.I)


def split_phrase_and_bundled_translation(phrase_raw: str) -> tuple[str, str]:
    """Usually the Avar translation is a separately-tagged span the caller
    extracts via first_tagged_span(). But sometimes it's bundled into the
    SAME <b>...</b> as the Russian phrase, with no visible tag boundary at
    all in the print ("<b>109. В подмётки не годится. КъунцӀун гӀодобе...
    </b>"). `phrase_raw` is still the raw (tagged) HTML here -- pages OCR'd
    after the LANGUAGE_BOUNDARY_RULE fix mark this boundary explicitly by
    nesting <i>...</i> for the Avar side inside the <b>, even for plain-
    looking Avar words with no palochka/digraph ("<b>76. ... <i>Вай, ...
    анщинаб заман!</i></b>") -- prefer that tag over guessing. Only fall
    back to the marker heuristic (Russian never contains the palochka or an
    Avar consonant+palochka digraph, so the last sentence-ending period
    before the first such marker is the real boundary) for older pages with
    no <i> at all."""
    tag_m = re.search(r"<i>", phrase_raw)
    if tag_m:
        return strip_tags(phrase_raw[:tag_m.start()]).strip(), strip_tags(phrase_raw[tag_m.start():]).strip()
    m = AVAR_MARKER_RE.search(phrase_raw)
    if not m:
        return strip_tags(phrase_raw).strip(), ""
    period = phrase_raw.rfind(".", 0, m.start())
    if period == -1:
        return strip_tags(phrase_raw).strip(), ""
    return strip_tags(phrase_raw[:period + 1]).strip(), strip_tags(phrase_raw[period + 1:]).strip()


AVAR_WORD_RE = re.compile(r"\S*(?:[Ӏӏ]|гъ|гь|хъ|хь|хӀ|къ|кь|лъ)\S*", re.I)
INLINE_CITATION_RE = re.compile(
    r"(?<=[.!?…»])\s+(?P<author>(?:[А-ЯЁ]\.\s*){1,2}[А-ЯЁ][а-яёӀӏ]+(?:-[А-ЯЁ][а-яёӀӏ]+)?)\.\s+(?P<source>[А-ЯЁ«\"][^.]{2,60}?)\.?\s*$"
)
PLAIN_HEAD_RE = re.compile(r"^(?P<n>\d+)\.\s*<b>(?P<phrase>[^<]+?)\.?</b>\s*(?P<rest>.*)$", re.S)
PLAIN_SUB_RE = re.compile(r"^(?P<n>\d+)\.\s*(?P<rest>[^<]{0,45}(?:<i>|<b>).*)$", re.S)
SUBNUM_RE = re.compile(r"^<b>(?P<n>\d+)\.\s*</b>\s*(?P<rest>.*)$", re.S)
SYN_RE = re.compile(r"^(?P<kind>Син|Ант)\.\s*(?P<body>.+)$", re.S)
HEAD_ONLY_RE = re.compile(r"^(?:<b>(?P<n>\d+)\.\s*(?P<phrase>[^<]*)</b>|(?P<n2>\d+)\.\s*<b>(?P<phrase2>[^<]*)</b>)$")
FRAG_RE = re.compile(r"^(?:<b>)?(?P<frag>[^<()]{0,70}?\))\s*(?P<rest>.*)$", re.S)
BOLD_CONT_RE = re.compile(r"^<b>(?P<frag>[а-яёА-Яа-яӀӏ(][^<]*)</b>\s*(?P<rest>.*)$", re.S)
# the continuation of a headword cut by a column/page break, printed as plain
# (non-bold) words right before the italic valency/translation: "из строя <i>кого-что. ...</i>"
PLAIN_CONT_RE = re.compile(r"^(?P<plain>[а-яё(][^<]{0,60}?)\s*(?P<rest><i>.*)$", re.S)
# an article number printed without its period: "<b>143 Ни в какие ворота не лезет."
# a plain parenthetical inside a bold headword: "<b>162. Стоять (топтаться) на</b> (одному) <b>месте. ..."
# an italic-only paragraph that stops mid-sentence (cut by the column/page
# break) and the italic paragraph continuing it in lower case
ITALIC_OPEN_RE = re.compile(r"^<i>[^<>]*[^<>.!?»…:;]</i>$")
ITALIC_CONT_RE = re.compile(r"^<i>[а-яёӀӏ][^<>]*</i>$")
# an italic citation ("В. Каверин. Два капитана.") that opens a paragraph and is
# followed, in the same paragraph, by the next example
LEAD_CITE_RE = re.compile(r"^<i>(?P<cite>[^<>]{5,160}?)</i>\s+(?P<rest>\S.*)$", re.S)
INITIALS_CITE_RE = re.compile(r"^(?:[А-ЯЁ]\.\s*){1,3}[А-ЯЁ][А-Яа-яёЁ\-]+\.\s+\S")
# a citation made of initials + surname only ("А. Чехов."), or with a title ("Вс. Иванов. Голубые пески.")
AUTHOR_ONLY_RE = re.compile(r"^(?P<author>(?:[А-ЯЁ][а-яё]?\.\s*){1,3}[А-ЯЁ][А-Яа-яёЁ\-]+)\.?$")
INITIALS_AUTHOR_RE = re.compile(r"^(?P<author>(?:[А-ЯЁ][а-яё]?\.\s*){1,3}[А-ЯЁ][А-Яа-яёЁ\-]+)\.\s*(?P<source>.+)$")
PLAIN_SYN_RE = re.compile(r"^(?P<kind>Син|Сын|Ант)\.\s*(?P<body>.+)$", re.S)
LETTER_ONLY_RE = re.compile(r"^[А-ЯЁ]$")
SPLIT_BOLD_PAREN_RE = re.compile(r"^(<b>\d{1,4}\.[^<]*?)</b>\s*(\([^<>()]{1,25}\))\s*<b>")
NUM_NO_DOT_RE = re.compile(r"^<b>(\d{1,4}) (?=[А-ЯЁ][а-яё])(?!Заказ)")
# a numbered sense introduced by a bold valency label: "<b>1. кого.</b> <i>перевод</i>"
SUBNUM_LABEL_RE = re.compile(r"^<b>(?P<n>\d+)\.\s*(?P<label>[^<>]{1,25}?)</b>\s*(?P<rest>.*)$", re.S)
PLAIN_LEAD_RE = re.compile(r"^(?P<plain>[^<]+)(?P<rest>.*)$", re.S)
# a span made only of government words ("кому-чему.", "перед кем-чем, высок.")
_VAL = r"(?:кого|чего|кому|чему|кем|чем|чём|ком|чья|чьё|чей|чьи|что|как|у|от|с|со|на|за|о|об|в|к|перед|над|из|по|без|высок|прост|разг|книжн|устар|уст)"
REGISTER_LABELS = {"прост.", "разг.", "книжн.", "уст.", "устар.", "высок.", "ирон.", "шутл.", "неодобр.", "груб.",
                   "пренебр.", "поэт.", "диал.", "обл.", "фольк.", "жарг.", "спец.", "офиц.", "презр."}
VALENCY_ONLY_RE = re.compile(rf"{_VAL}(?:-{_VAL})?(?:[\s,.]+{_VAL}(?:-{_VAL})?)*[\s,.]*")
RU_VALENCY_RE = re.compile(r"\b(кого|чего|кому|чему|кем|чем|чём|ком|чья|чьё|чей|чьи|что|как|доп\.|без)\b", re.I)
LEAD_NUM_RE = re.compile(r"^(\d+)\.\s*")
TRAIL_NUM_RE = re.compile(r"[.\s]+(\d+)$")


def has_avar(text: str) -> bool:
    return bool(AVAR_WORD_RE.search(text))


def parse_sense_rest(rest: str) -> dict:
    """Everything after a headword (or after a bare "2." sense number): zero
    or more short Russian label spans ("прост.", "у кого, чья.", "от
    кого-чего") followed by the Avar translation -- itself a tagged span
    (italic or bold) or plain text. A label span is one with no Avar marker;
    the translation is the first span that has one (or, failing that, the
    last span). Returns labels / translation / inline sense number."""
    spans = [(m.group(1), strip_tags(m.group(2)).strip(), m.start(), m.end()) for m in TAGGED_SPAN_RE.finditer(rest)]
    outside = rest
    for _t, _x, st, en in reversed(spans):
        outside = outside[:st] + " " + outside[en:]
    outside = strip_tags(outside).strip(" .\t\n")
    labels: list[str] = []
    lead_plain = strip_tags(rest[:spans[0][2]]).strip(" .") if spans else ""
    if lead_plain and not has_avar(lead_plain):
        labels.append(lead_plain)
    translation = ""
    span_num = None
    idx_tr = next((k for k, sp in enumerate(spans) if has_avar(sp[1])), None)
    if idx_tr is None and spans and not has_avar(outside):
        last = spans[-1][1]
        if (not re.fullmatch(r"[а-яё]{2,10}\.", last)  # a bare register label ("прост.") is not a translation
                and not VALENCY_ONLY_RE.fullmatch(last.lower().strip())):  # nor is a valency label ("кому-чему.")
            idx_tr = len(spans) - 1 if len(spans) == 1 or not outside else None
    for k, (tag, text, _st, _en) in enumerate(spans):
        if idx_tr is not None and k == idx_tr:
            nm = LEAD_NUM_RE.match(text)
            numprefix = nm.group(0) if nm else ""
            body = text[len(numprefix):]
            reg = re.match(r"^((?:[а-яё]{2,10}\.\s+)+)(?=\S)", body)
            if reg and has_avar(body[reg.end():]):
                labels.extend(x for x in reg.group(1).split())
                body = body[reg.end():]
            words = body.split()
            lead = next((j for j, w in enumerate(words) if has_avar(w)), 0)
            if lead > 0 and RU_VALENCY_RE.search(" ".join(words[:lead])):
                labels.append(" ".join(words[:lead]))
                body = " ".join(words[lead:])
            translation = numprefix + body
        elif idx_tr is None or k < idx_tr:
            mnum = re.fullmatch(r"(\d+)\.?", text.strip())
            if mnum:
                span_num = int(mnum.group(1))  # "<b>1.</b>" between the label and the gloss
                continue
            labels.append(text.strip())
    if not translation and outside and has_avar(outside):
        translation = outside
    translation = translation.strip()
    inline = span_num
    m = LEAD_NUM_RE.match(translation)
    if m:
        inline = int(m.group(1))
        translation = translation[m.end():]
    labels = [x if re.fullmatch(r"[а-яё]{1,8}\.", x) else x.rstrip(".") for x in (l.strip() for l in labels) if x]
    return {"labels": labels, "translation": translation, "inline": inline}


def split_citation_line(line: str) -> tuple[str, str]:
    """"Russian prose... <i>Avar translation...</i>" -- the Avar side is
    whatever's wrapped in <i>, the Russian side is everything else on the
    line (there is no ambiguous unmarked-boundary case here, unlike
    gamzatov/avar-fraz, because this book always marks the Avar half in
    italic on citation lines)."""
    av_parts = [strip_tags(m.group(1)) for m in re.finditer(r"<i>(.+?)</i>", line, re.S)]
    ru_text = strip_tags(re.sub(r"<i>.+?</i>", "", line, flags=re.S))
    return ru_text.strip(), " ".join(p.strip() for p in av_parts if p.strip())


def paragraphs(html: str) -> list[tuple[int | None, str]]:
    """iter_pages, with a headword paragraph that was cut mid-phrase by a
    column/page break joined back to its continuation: an unclosed
    parenthesis ("<b>35. Болеть душой (серд-</b>" + "цем) <i>...</i>") or a
    word hyphenated at the break ("<b>104. Души не чаять. Ила-</b>" +
    "калда хиралъизе.")."""
    items = list(iter_pages(html))
    out: list[tuple[int | None, str]] = []
    i = 0
    while i < len(items):
        page, p = items[i]
        p = NUM_NO_DOT_RE.sub(lambda mm: f"<b>{mm.group(1)}. ", p)
        p = SPLIT_BOLD_PAREN_RE.sub(lambda mm: f"{mm.group(1)} {mm.group(2)} ", p)
        m = HEAD_ONLY_RE.match(p)
        if m:
            hn = m.group("n") or m.group("n2")
            phrase = (m.group("phrase") if m.group("n") else m.group("phrase2")).rstrip()
            nxt = items[i + 1][1] if i + 1 < len(items) else ""
            if phrase.count("(") > phrase.count(")"):
                f = FRAG_RE.match(nxt)
                if f:
                    joiner = "" if phrase.endswith("-") else " "
                    phrase = phrase.rstrip("-") + joiner + f.group("frag").strip()
                    p = f"<b>{hn}. {phrase}</b> {f.group('rest')}"
                    i += 1
                else:
                    cut = phrase[:phrase.rindex("(")].rstrip()
                    p = f"<b>{hn}. {cut}</b>"
            elif phrase.endswith("-") and nxt and not nxt.startswith("<"):
                lead = PLAIN_LEAD_RE.match(nxt)
                phrase = phrase[:-1] + lead.group("plain").strip()
                rest = lead.group("rest")
                p = f"<b>{hn}. {phrase}</b>" + (" " + rest if rest else "")
                i += 1
            elif (not phrase.endswith((".", "!", "?")) and (pc := PLAIN_CONT_RE.match(nxt))
                  and not has_avar(pc.group("plain"))):
                phrase = phrase.rstrip("-") + " " + pc.group("plain").strip()
                p = f"<b>{hn}. {phrase}</b> {pc.group('rest')}".rstrip()
                i += 1
            elif not phrase.endswith((".", "!", "?")) and (b := BOLD_CONT_RE.match(nxt)) and "<i>см.</i>" not in nxt:
                # "<b>134. Приходить/прийти в</b>" / "<b>голову</b> <i>перевод</i>":
                # the headword's own words continue in the next bold run.
                joiner = "" if phrase.endswith("-") else " "
                phrase = phrase.rstrip("-") + joiner + b.group("frag").strip()
                p = f"<b>{hn}. {phrase}</b> {b.group('rest')}".rstrip()
                i += 1
        out.append((page, p))
        i += 1
    deduped: list[tuple[int | None, str]] = []
    for page, p in out:
        # the column crops overlap: the top of a column may repeat the last words of the
        # previous one, citation included -- an exact repeat of the text just seen is dropped
        cand = re.sub(r"\s+", " ", strip_tags(p)).strip()
        recent = re.sub(r"\s+", " ", " ".join(strip_tags(x[1]) for x in deduped[-3:]))
        if len(cand) >= 30 and recent.endswith(cand):
            continue
        deduped.append((page, p))
    out = deduped
    wrapped: list[tuple[int | None, str]] = []
    for page, p in out:
        if wrapped:
            prev_page, prev = wrapped[-1]
            tail = re.search(r"<b>([^<]*)</b>$", prev)
            nxt_b = re.match(r"^<b>(?P<t>[^<]+)</b>(?P<rest>.*)$", p, re.S)
            plain_tail = re.match(r"^(?P<t>[а-яё]{1,12})\s+(?P<rest><i>см\.</i>.*)$", p, re.S)
            if nxt_b is None and tail and plain_tail:
                # the plain tail of a wrapped pointer headword: "…на (одном) мес-" / "те <i>см.</i> <b>…</b>"
                frag = tail.group(1).rstrip()
                frag = frag[:-1] if frag.endswith("-") else frag + " "
                wrapped[-1] = (prev_page, prev[:tail.start()] + f"<b>{frag}{plain_tail.group('t')}</b> " + plain_tail.group("rest"))
                continue
            elif (nxt_b is not None and tail and re.fullmatch(r"<b>[^<]+</b>", prev)
                    and nxt_b.group("t").startswith("(") and "<i>см.</i>" in p
                    and "<i>см.</i>" not in prev and not re.match(r"^<b>\d+\.", prev)):
                frag = tail.group(1).rstrip()
                wrapped[-1] = (prev_page, f"<b>{frag} {nxt_b.group('t').strip()}</b>" + nxt_b.group("rest"))
                continue
            if (tail and nxt_b and not re.match(r"^(?:<b>\d+\.|\d+\.\s*<b>)", prev)
                    and (tail.group(1).rstrip().endswith("-") or tail.group(1).count("(") > tail.group(1).count(")"))):
                frag = tail.group(1).rstrip()
                joiner = "" if frag.endswith("-") else " "
                frag = frag[:-1] if frag.endswith("-") else frag
                wrapped[-1] = (prev_page, prev[:tail.start()] + f"<b>{frag}{joiner}{nxt_b.group('t').strip()}</b>" + nxt_b.group("rest"))
                continue
        wrapped.append((page, p))
    out = wrapped
    merged: list[tuple[int | None, str]] = []
    for page, p in out:
        if (merged and ITALIC_OPEN_RE.match(merged[-1][1]) and ITALIC_CONT_RE.match(p)):
            prev_page, prev = merged[-1]
            merged[-1] = (prev_page, prev[:-4] + " " + p[3:])
            continue
        merged.append((page, p))
    return merged


def build_entries(html: str) -> list[dict]:
    html = cut_before(html, r"Региональные и зарубежные представительства")
    start = find_body_start(html, *FRONT_MATTER_HEADINGS)
    entries: list[dict] = []
    current: dict | None = None
    last_full: dict | None = None
    pending_ru: list[str] = []
    pending_av: list[str] = []

    def flush_example(source_author=None, source_title=None):
        nonlocal pending_ru, pending_av
        if not source_author and pending_av:
            tm = INLINE_CITATION_RE.search(pending_av[-1])
            if tm:
                source_author = tm.group("author").strip()
                source_title = tm.group("source").strip()
                pending_av[-1] = pending_av[-1][: tm.start()].rstrip()
        if current is not None and (pending_ru or pending_av or source_author or source_title):
            example = {}
            if pending_ru:
                example["ru"] = "\n".join(pending_ru).strip()
            if pending_av:
                example["av"] = "\n".join(pending_av).strip()
            if source_author:
                example["author"] = source_author
            if source_title:
                example["source"] = source_title
            if example:
                current.setdefault("examples", []).append(example)
        pending_ru, pending_av = [], []

    def add_sub(n: int, phrase: str, rest: str, bundled: str = "") -> None:
        """A numbered sense of the current entry (printed on its own line,
        or in the other column, as a "<b>2.</b>" / "<b>2. перевод.</b>")."""
        nonlocal pending_ru, pending_av
        lead_plain = strip_tags(re.split(r"<", rest, maxsplit=1)[0]).strip()
        if phrase and has_avar(phrase) and len(re.findall(r"[А-Яа-яЁё]{3,}", lead_plain)) >= 3 and not has_avar(lead_plain):
            # "<b>1. Avar gloss.</b> Russian example. <i>Avar example</i>": the gloss is the
            # bold part; what follows is the first example of this sense, not its translation
            sub0: dict = {"n": n, "text": phrase}
            hl0 = current.pop("_head_labels", None)
            if hl0:
                sub0["labels"] = hl0
            if current.get("_sub_n") is None and current["senses"] and current["senses"][0].get("text"):
                current["senses"][0]["n"] = 1
            elif current.get("_sub_n") is None:
                current["senses"] = []
            current["senses"].append(sub0)
            current["_sub_n"] = n
            ru0, av0 = split_citation_line(rest)
            if ru0:
                pending_ru.append(ru0)
            if av0:
                pending_av.append(av0)
            return
        info = parse_sense_rest(rest)
        text = info["translation"] or bundled
        if text and phrase and re.fullmatch(r"\([^()]*\)\.?", text.strip()):
            # "<b>1. Кутакалда</b> (квешго) <b>семизе</b> (вагьизе)": the
            # whole line is one Avar gloss, interrupted by parentheticals
            text, phrase = f"{phrase} {text.strip()}", ""
        sub: dict = {"n": n}
        if text:
            sub["text"] = text
            if phrase:
                sub["comment"] = phrase
        else:
            sub["text"] = phrase
        if info["labels"]:
            sub["labels"] = info["labels"]
        hl = current.pop("_head_labels", None)
        if hl:
            sub["labels"] = hl + sub.get("labels", [])
        if current.get("_sub_n") is None:
            if current["senses"] and current["senses"][0].get("text"):
                current["senses"][0]["n"] = 1
            elif current["senses"]:
                current["senses"] = []
        current["senses"].append(sub)
        current["_sub_n"] = n

    def split_head_tail(ln: str) -> list[str]:
        """"<b>N. фраза</b> <i>перевод</i> Русский пример... <i>аварский</i>" on
        one line (no newlines in the OCR): cut where the plain Russian prose
        of the first example begins, so it is an example line of its own."""
        if not re.match(r"^(?:<b>\d+\.|\d+\.\s*<b>)", ln):
            return [ln]
        depth_b = depth_i = 0
        seen_head_close = False
        for m in re.finditer(r"<(/?)([bi])>|[^<]+", ln):
            if m.group(2):
                delta = -1 if m.group(1) else 1
                if m.group(2) == "b":
                    depth_b += delta
                    if delta < 0 and depth_b == 0:
                        seen_head_close = True
                else:
                    depth_i += delta
                continue
            if seen_head_close and depth_b == 0 and depth_i == 0:
                seg = m.group(0)
                strong_avar = bool(re.search("[Ӏӏ]", seg)) or len(AVAR_WORD_RE.findall(seg)) >= 2  # one "кь" can be a Russian name (Лукьяныч)
                if len(re.findall(r"[А-Яа-яЁё]{3,}", seg)) >= 5 and not strong_avar:
                    return [ln[:m.start()].rstrip(), ln[m.start():].lstrip()]
        return [ln]

    def expand_lead_cite(lines: list[str]) -> list[str]:
        """Cut a line around every italic citation ("<i>В. Каверин. Два
        капитана.</i>") so the citation is a line of its own: it may open a
        paragraph or sit between two examples printed on one line."""
        out: list[str] = []
        pre: list[str] = []
        carried: list[str] = []
        open_i = False
        for ln_ in lines:
            # italics broken by a line break: close at the end of one line, reopen on the next
            if open_i:
                ln_ = "<i>" + ln_
            n_open, n_close = ln_.count("<i>"), ln_.count("</i>")
            open_i = n_open > n_close
            if open_i:
                ln_ = ln_ + "</i>"
            carried.append(ln_)
        for ln_ in carried:
            # a numbered sense ("<b>2.</b> <i>перевод</i> …") that follows the previous
            # example on the same line starts a line of its own
            pre += re.split(r"(?<=\S)\s+(?=<b>\d+\.</b>)", ln_)
        for ln0 in pre:
            for ln in [t for h in [ln0] for t in split_head_tail(h)]:
                pos = 0
                for m in re.finditer(r"<i>([^<>]{5,160}?)</i>", ln):
                    if INITIALS_CITE_RE.match(strip_tags(m.group(1)).strip()) and not has_avar(m.group(1)):
                        before = ln[pos:m.start()].strip()
                        if before:
                            out.append(before)
                        out.append(f"<i>{m.group(1)}</i>")
                        pos = m.end()
                rest = ln[pos:].strip()
                if rest and re.search(r"\w", strip_tags(rest)):
                    out.append(rest)
        return out

    for page, p_html in paragraphs(html[start:]):
        for i, line in enumerate(expand_lead_cite(split_lines(p_html))):
            plain_line = strip_tags(line)
            syn = SYN_RE.match(plain_line) if line.startswith("<b>Син") or line.startswith("<b>Ант") else None
            if syn is None and current is not None and "senses" in current:
                psyn = PLAIN_SYN_RE.match(plain_line)
                if psyn is not None and not has_avar(psyn.group("body")):
                    syn = psyn if psyn.group("kind") != "Сын" else re.match(r"^(?P<kind>Син)\.\s*(?P<body>.+)$", "Син. " + psyn.group("body"), re.S)
            if syn is not None and current is not None:
                kind = "synonym" if syn.group("kind") == "Син" else "antonym"
                for target in re.split(r"[;,]\s*", syn.group("body").strip().rstrip(".")):
                    if target.strip():
                        current.setdefault("see_also", []).append({"target": target.strip(), "kind": kind})
                continue
            sub_m = SUBNUM_RE.match(line)
            if sub_m is not None and current is not None and current.get("senses") is not None:
                flush_example()
                add_sub(int(sub_m.group("n")), "", sub_m.group("rest"))
                continue
            lab_m = SUBNUM_LABEL_RE.match(line) if i > 0 or True else None
            if (lab_m is not None and current is not None and current.get("senses") is not None
                    and int(lab_m.group("n")) == (current.get("_sub_n") or 0) + 1
                    and RU_VALENCY_RE.search(lab_m.group("label")) and not has_avar(lab_m.group("label"))
                    and "<i>" in lab_m.group("rest")):
                flush_example()
                add_sub(int(lab_m.group("n")), "", f"<i>{lab_m.group('label').strip()}</i> {lab_m.group('rest')}")
                continue
            bold_sub = re.match(r"^<b>(?P<n>\d+)\.\s*(?P<g>[^<>]+?)</b>$", line)
            if (bold_sub is not None and current is not None and current.get("senses") is not None
                    and current.get("_sub_n") is not None and int(bold_sub.group("n")) == current["_sub_n"] + 1
                    and has_avar(bold_sub.group("g"))):
                flush_example()
                add_sub(int(bold_sub.group("n")), "", f"<i>{bold_sub.group('g').strip()}</i>")
                continue
            plain_head = PLAIN_HEAD_RE.match(line)
            if plain_head is not None and has_avar(plain_head.group("phrase")):
                plain_head = None
            plain_sub = PLAIN_SUB_RE.match(line) if plain_head is None else None
            if (plain_sub is not None and current is not None and current.get("senses") is not None
                    and int(plain_sub.group("n")) == (current.get("_sub_n") or 0) + 1):
                flush_example()
                add_sub(int(plain_sub.group("n")), "", plain_sub.group("rest"))
                continue
            head_m = (HEAD_RE.match(line) if plain_head is None else plain_head)
            if head_m is not None and i > 0:
                # an article that starts on a later line of a paragraph is
                # accepted only as the very next number in sequence
                nn = int(head_m.group("n"))
                last = current.get("n") if current is not None else None
                if last is None or nn != last + 1:
                    head_m = None
            if head_m is not None:
                flush_example()
                n = int(head_m.group("n"))
                phrase, bundled_translation = split_phrase_and_bundled_translation(head_m.group("phrase"))
                head_label = ""
                bt = bundled_translation.strip().lower()
                if bt and (bt in REGISTER_LABELS or VALENCY_ONLY_RE.fullmatch(bt)):
                    # "<b>14. И дело с концом <i>прост.</i></b>": a label inside the
                    # headword's bold run, not a translation
                    head_label, bundled_translation = bundled_translation.strip(), ""
                inline_n = None
                mt = TRAIL_NUM_RE.search(phrase)
                if mt and phrase[:mt.start()].strip():
                    inline_n = int(mt.group(1))
                    phrase = phrase[:mt.start()].rstrip()
                last_n = current.get("n") if current is not None else None
                has_parent = current is not None and current.get("senses") is not None
                # A Russian headword phrase ("Лебединая песня") is a new
                # article. A sense line instead carries an Avar phrase, a
                # parenthetical note ("(стоять, подниматься...)") or nothing
                # at all. Entry numbers also run strictly +1 within a letter
                # section, so the next article is always last_n + 1: that
                # number is never a sense number of the article above.
                russian_phrase = bool(phrase) and not has_avar(phrase) and not re.fullmatch(r"\([^()]*\)\.?", phrase.strip())
                if not has_parent or (last_n is not None and n == last_n + 1 and russian_phrase):
                    is_sub = False
                elif russian_phrase:
                    is_sub = (current.get("_sub_n") is not None and n == current["_sub_n"] + 1
                              and last_n is not None and n <= last_n)
                else:
                    is_sub = True
                if is_sub:
                    add_sub(n, phrase, head_m.group("rest"), bundled_translation)
                    continue
                rest_html = head_m.group("rest")
                rest_lead = strip_tags(re.split(r"<", rest_html, maxsplit=1)[0]).strip()
                example_rest = ""
                if (bundled_translation and has_avar(bundled_translation)
                        and len(re.findall(r"[А-Яа-яЁё]{3,}", rest_lead)) >= 3 and not has_avar(rest_lead)):
                    # "<b>93. Phrase <i>прост.</i> Avar gloss.</b> Russian example. <i>Avar example</i>":
                    # the gloss is already inside the bold run; the rest is the first example
                    info = parse_sense_rest(f"<i>{bundled_translation}</i>")
                    example_rest, bundled_translation = rest_html, ""
                else:
                    info = parse_sense_rest(rest_html)
                translation = info["translation"] or bundled_translation
                if info["inline"] and inline_n is None:
                    inline_n = info["inline"]
                current = {"book": BOOK, "page": page, "phrase": phrase, "n": n, "senses": []}
                if head_label:
                    current["_head_labels"] = [head_label.rstrip(" ,")]
                last_full = current
                if translation or inline_n:
                    sense: dict = {"text": translation}
                    if inline_n:
                        sense["n"] = inline_n
                        current["_sub_n"] = inline_n
                    if info["labels"]:
                        sense["labels"] = info["labels"]
                    if head_label:
                        sense["labels"] = [head_label] + sense.get("labels", [])
                        current.pop("_head_labels", None)
                    current["senses"].append(sense)
                else:
                    current["_sub_n"] = 0
                    if info["labels"]:  # "<b>46. Знать цену</b> <i>кому-чему.</i>": government label of the numbered senses below
                        current["_head_labels"] = current.get("_head_labels", []) + [x.rstrip(" ,") for x in info["labels"]]
                entries.append(current)
                if example_rest:
                    ru0, av0 = split_citation_line(example_rest)
                    if ru0:
                        pending_ru.append(ru0)
                    if av0:
                        pending_av.append(av0)
                continue
            see_m = SEE_ALSO_LINE_RE.match(line) if i == 0 else None
            if see_m is not None:
                flush_example()
                phrase = strip_tags(see_m.group("phrase")).strip()
                target = strip_tags(see_m.group("target")).strip().rstrip(".")
                tail = strip_tags(see_m.group("tail")).strip()
                if tail and last_full is not None:
                    # text after the cross-reference is the run-on of an
                    # example from the other column, not part of the target
                    exs = last_full.setdefault("examples", [{}])
                    exs[-1]["av"] = (exs[-1].get("av", "") + " " + tail).strip()
                current = {"book": BOOK, "page": page, "phrase": phrase, "see_also": [{"target": target}]}
                entries.append(current)
                continue
            bold_m = re.match(r"^<b>(.+?)</b>$", line)
            if bold_m is not None and is_section_divider(bold_m.group(1)):
                if current is not None:
                    current.pop("_sub_n", None)
                    current = None
                continue  # letter-section divider page, e.g. <p><b>Б</b></p>
            if current is None:
                continue
            if (bold_m is not None and "senses" in current and not current.get("examples")
                    and not pending_ru and not pending_av
                    and not any(sn.get("text") for sn in current["senses"])):
                # an unnumbered bold line right under a headword that has no
                # translation yet: the translation itself, printed in bold
                text = strip_tags(bold_m.group(1)).strip()
                num = LEAD_NUM_RE.match(text)
                if num:  # "<b>1. <i>перевод</i></b>": sense number, then the translation
                    text = text[num.end():]
                if current["senses"]:
                    current["senses"][-1]["text"] = text
                else:
                    current["senses"].append({"text": text})
                if num:
                    current["senses"][-1]["n"] = int(num.group(1))
                    current["_sub_n"] = int(num.group(1))
                hl = current.pop("_head_labels", None)
                if hl:
                    current["senses"][-1]["labels"] = hl + current["senses"][-1].get("labels", [])
                continue
            open_entry = ("senses" in current and not current.get("examples")
                          and not pending_ru and not pending_av
                          and not any(sn.get("text") for sn in current["senses"]))
            only_italics = re.fullmatch(r"(?:<i>[^<>]*</i>\s*)+", line) is not None
            plain_avar = (not re.search(r"<", line)) and has_avar(line) and not re.search(r"[а-яё]{3,}\s[а-яё]{3,}\s[а-яё]{3,}", "")
            lead_it = re.match(r"^<i>(?P<t>[^<>]+)</i>(?P<tail>\s+[^<].*)$", line, re.S) if open_entry else None
            if lead_it is not None and has_avar(lead_it.group("t")) and not AUTHOR_RE.match(strip_tags(lead_it.group("t")).strip() + "."):
                # "<i>перевод.</i> Русский пример... <i>аварский</i>": a
                # translation that opens the continuation line after a page
                # break, with the first example running on after it
                target = current["senses"][-1] if current["senses"] else None
                if target is None:
                    target = {}
                    current["senses"].append(target)
                target["text"] = strip_tags(lead_it.group("t")).strip()
                line = lead_it.group("tail").strip()
                plain_line = strip_tags(line)
                open_entry = False
                only_italics = False
                plain_avar = False
            if open_entry and (only_italics and has_avar(plain_line) or plain_avar):
                # the translation, printed as its own line under a headword
                # that has none yet (italic, or plain after a page break)
                info = parse_sense_rest(line) if only_italics else {"translation": plain_line.strip(), "labels": []}
                text = info["translation"]
                if text:
                    target = current["senses"][-1] if current["senses"] else None
                    if target is None:
                        target = {}
                        current["senses"].append(target)
                    target["text"] = text
                    if info["labels"]:
                        target["labels"] = info["labels"]
                    continue
            author_m = re.match(r"^<i>(.+?)\.?</i>$", line)
            if author_m is not None:
                plain = strip_tags(author_m.group(1)).strip()
                only = AUTHOR_ONLY_RE.match(plain)
                am = INITIALS_AUTHOR_RE.match(plain + ".") if not only else None
                if am is None and only is None:
                    am = AUTHOR_RE.match(plain + ".")
                    if am and (has_avar(am.group("author")) or (
                            "." not in am.group("author") and plain[len(am.group("author")):len(am.group("author")) + 1] == ",")):
                        am = None  # Avar text or "Фамилия, продолжение" is an example line, not a citation
                if only is not None:
                    if not pending_ru and not pending_av and current.get("examples") and \
                            current["examples"][-1].get("author") == only.group("author").strip():
                        continue
                    flush_example(only.group("author").strip(), None)
                    continue
                if am:
                    if (not pending_ru and not pending_av and current.get("examples")
                            and current["examples"][-1].get("author") == am.group("author").strip()
                            and current["examples"][-1].get("source") == am.group("source").strip().rstrip(".")):
                        continue  # the column crop repeats the previous citation line
                    inner = AUTHOR_RE.match(am.group("source").strip())
                    if (inner is not None and "." not in am.group("author")
                            and re.match(r"^[А-ЯЁ]\.", am.group("source").strip())):
                        # "Марья. Л. Толстой. Война и мир." -- the first word
                        # finishes the example cut off by the page/column
                        # break; the real citation follows it
                        if pending_av:
                            pending_av[-1] = (pending_av[-1] + " " + am.group("author").strip()).strip()
                        else:
                            pending_av.append(am.group("author").strip())
                        am = inner
                    flush_example(am.group("author").strip(), am.group("source").strip().rstrip("."))
                    continue
            ru_text, av_text = split_citation_line(line)
            if LETTER_ONLY_RE.match(ru_text) and not av_text:
                continue
            if ru_text:
                pending_ru.append(ru_text)
            if av_text:
                pending_av.append(av_text)

    flush_example()
    for e in entries:
        e.pop("_sub_n", None)
        hl = e.pop("_head_labels", None)
        if "senses" in e and not e["senses"]:
            e["senses"] = [{"text": ""}]
        if hl and e.get("senses"):
            e["senses"][0]["labels"] = hl + e["senses"][0].get("labels", [])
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
