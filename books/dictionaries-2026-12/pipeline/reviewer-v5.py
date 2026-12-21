#!/usr/bin/env python3
"""Autonomous post-OCR review loop for the five Avar books (runs on ora1).

Each cycle: wait for the OCR daemon to go idle -> assemble + parse every book
-> re-apply saved text patches -> run the local heuristics -> send pages with
OCR-attributable defects back to the OCR daemon (capped rounds per page) ->
for everything else ask flash-lite to review flagged entries and auto-apply
only the conservative typo fixes -> repeat until nothing changes. All state
lives in review/state.json so remote/pull.sh can show it.
"""
from __future__ import annotations

import hashlib
import importlib
import itertools
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OCR = Path("/home/ubuntu/av-books-ocr")
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCR))

import avar_heuristics as ah  # noqa: E402
from palochka import normalize_text  # noqa: E402
import daemon as d  # noqa: E402
import llm_entry_check as lc  # noqa: E402
from ru_heuristics import hunspell_unknown, score_entries  # noqa: E402
from run_ru_heuristics import RU_FIELDS  # noqa: E402

BOOKS = ["avar-fraz", "paremii", "magna", "gamzatov", "ru-av-fraz"]
PARSERS = {"avar-fraz": "parse_avar_fraz", "paremii": "parse_paremii", "magna": "parse_magna",
           "gamzatov": "parse_gamzatov", "ru-av-fraz": "parse_ru_av_fraz"}
BOUNDARY_REOCR = {"gamzatov", "ru-av-fraz"}
MAX_ROUNDS = 3
# Checked against the page scan by hand: the print itself has no translation
# here (a headword followed directly by a quoted poem), so an empty gloss is
# correct and re-OCRing it can never help.
VERIFIED_EMPTY_GLOSS = {("gamzatov", 350)}
STATE = ROOT / "state.json"
PATCHES = ROOT / "patches.json"
OVERRIDES = ROOT / "overrides.json"
FINAL = ROOT / "final"
BATCH = lc.BATCH


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"cycle": 0, "rounds": {}, "llm_seen": {}, "typo_applied": 0, "gave_up": [], "history": []}


def save_state(st: dict, phase: str, detail: str = "") -> None:
    st.update(phase=phase, detail=detail, updated_at=now())
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(STATE)
    print(f"[{now()}] {phase} {detail}", flush=True)


def jobs_path(book: str) -> Path:
    return OCR / "books" / book / "jobs.json"


def ocr_busy() -> bool:
    for b in BOOKS:
        for j in json.loads(jobs_path(b).read_text()):
            if j["status"] in ("pending", "running") or (j["status"] == "done" and j.get("qc_status") == "pending"):
                return True
    return False


def unstick(st: dict) -> None:
    """The daemon stops claiming a job after MAX_OCR_ATTEMPTS failures (the
    API returns 503 / RECITATION for hours at a time), but the job stays
    "pending" -- the daemon then exits as finished while this loop keeps
    waiting for it. Give such jobs a fresh set of attempts, at most 5 times
    each; after that they are reported as needing a human."""
    counts = st.setdefault("unstick", {})
    for b in BOOKS:
        path = jobs_path(b)
        jobs = json.loads(path.read_text())
        changed = False
        for j in jobs:
            if j["status"] == "pending" and j.get("attempts", 0) >= d.MAX_OCR_ATTEMPTS:
                k = f"{b}:{j['id']}"
                if counts.get(k, 0) < 5:
                    counts[k] = counts.get(k, 0) + 1
                    j["attempts"] = 0
                    changed = True
                elif k not in st["gave_up"]:
                    st["gave_up"].append(k)
        if changed:
            path.write_text(json.dumps(jobs, ensure_ascii=False, indent=1))


def daemon_active() -> bool:
    return subprocess.run(["systemctl", "is-active", "--quiet", "av-books-ocr"]).returncode == 0


def quota_left() -> int:
    keys = json.loads(d.KEYS_PATH.read_text())
    return sum(d.remaining(k, d.QC_MODEL) for k in keys)


# ---------------------------------------------------------------- rebuild
def read_jsonl(book: str) -> list[dict]:
    return [json.loads(l) for l in (ROOT / "jsonl" / f"{book}.jsonl").open(encoding="utf-8")]


def write_jsonl(book: str, rows: list[dict]) -> None:
    with (ROOT / "jsonl" / f"{book}.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def patch_entry(e: dict, wrong: str, fix: str) -> bool:
    hits: list[list] = []

    def walk(x, path):
        if isinstance(x, str):
            if wrong in x:
                hits.append(path)
        elif isinstance(x, dict):
            for k, v in x.items():
                walk(v, path + [k])
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + [i])

    walk(e, [])
    if len(hits) != 1:
        return False
    cur = e
    for p in hits[0][:-1]:
        cur = cur[p]
    val = cur[hits[0][-1]]
    if val.count(wrong) != 1:
        return False
    cur[hits[0][-1]] = val.replace(wrong, fix)
    return True


HYPHEN_RE = re.compile(r"([а-яё]{2,})-\n([а-яё]{2,})")


def dehyphenate(rows: list[dict]) -> int:
    """ru-av-fraz prints Russian examples with line-break hyphens kept as '-\\n'."""
    cands = []
    for e in rows:
        for ex in e.get("examples", []):
            cands += [m.group(1) + m.group(2) for m in HYPHEN_RE.finditer(ex.get("ru", ""))]
    unknown = hunspell_unknown(sorted(set(cands)))
    n = 0
    for e in rows:
        for ex in e.get("examples", []):
            def fix(m):
                nonlocal n
                joined = m.group(1) + m.group(2)
                if joined in unknown:
                    return m.group(0)
                n += 1
                return joined
            if "ru" in ex:
                ex["ru"] = HYPHEN_RE.sub(fix, ex["ru"])
    return n


def apply_overrides(book: str, rows: list[dict]) -> int:
    """Hand-verified structural fixes (checked against the page scan) that a
    plain text patch can't express, e.g. setting a missing translation or
    replacing a whole senses list. Entry matched by page + headword; paths
    are dotted ("senses.0.text")."""
    if not OVERRIDES.exists():
        return 0
    n = 0
    for o in json.loads(OVERRIDES.read_text(encoding="utf-8")):
        if o["book"] != book:
            continue
        key = normalize_text(o["key"])
        for index, e in enumerate(rows):
            if e.get("page") == o["page"] and (e.get("word") or e.get("phrase")) == key:
                if "replace_with" in o:
                    rows[index:index + 1] = json.loads(
                        normalize_text(json.dumps(o["replace_with"], ensure_ascii=False))
                    )
                    n += 1
                    break
                for path, value in o["set"].items():
                    cur = e
                    parts = path.split(".")
                    for part in parts[:-1]:
                        cur = cur[int(part)] if isinstance(cur, list) else cur[part]
                    last = parts[-1]
                    value = json.loads(normalize_text(json.dumps(value, ensure_ascii=False)))
                    if isinstance(cur, list):
                        cur[int(last)] = value
                    elif value is None:
                        cur.pop(last, None)
                    else:
                        cur[last] = value
                n += 1
                break
    return n


FOREIGN_MAP = str.maketrans({"ў": "у", "Ү": "У", "ү": "у"})
STRESSED_U_RE = re.compile("Ў\u0301?")
LJ_RE = re.compile(r"([лЛ])[љњЉЊ]")


def _fix_foreign(text: str) -> str:
    """OCR confusions checked against the scans: Ў is stressed У (У + U+0301),
    Ү is У (an existing U+0301 stays); "лъ" is misread as љ/њ (sometimes with the л kept)."""
    # magna prints stressed У; OCR wrote it as Ў (breve) -> У + U+0301
    text = STRESSED_U_RE.sub("У\u0301", text)
    text = text.translate(FOREIGN_MAP)
    text = LJ_RE.sub(lambda m: m.group(1) + ("Ъ" if m.group(1) == "Л" else "ъ"), text)
    return text.replace("љ", "лъ").replace("њ", "лъ").replace("Љ", "ЛЪ").replace("Њ", "ЛЪ")


def fix_foreign_letters(rows: list) -> int:
    n = 0

    def walk(x):
        nonlocal n
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str):
                    nv = _fix_foreign(v)
                    if nv != v:
                        x[k] = nv
                        n += 1
                else:
                    walk(v)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                if isinstance(v, str):
                    nv = _fix_foreign(v)
                    if nv != v:
                        x[i] = nv
                        n += 1
                else:
                    walk(v)

    walk(rows)
    return n


def rebuild() -> dict:
    sys.argv = ["assemble"]
    importlib.import_module("assemble").main()
    for b in BOOKS:
        importlib.import_module(PARSERS[b]).main()
    patches = json.loads(PATCHES.read_text(encoding="utf-8")) if PATCHES.exists() else []
    # entries are palochka-normalized at assembly; patch keys written against
    # raw OCR text must be brought to the same form to keep matching
    patches = [{**p, "word": normalize_text(p["word"]), "was": normalize_text(p["was"]),
                "now": normalize_text(p["now"])} for p in patches]
    applied = 0
    for b in BOOKS:
        rows = read_jsonl(b)
        applied += fix_foreign_letters(rows)
        for p in (p for p in patches if p["book"] == b):
            for e in rows:
                if e.get("page") == p["page"] and (e.get("word") or e.get("phrase")) == p["word"]:
                    if patch_entry(e, p["was"], p["now"]):
                        applied += 1
                    break
        if b == "ru-av-fraz":
            applied += dehyphenate(rows)
        applied += apply_overrides(b, rows)
        write_jsonl(b, rows)
    return {"patches_applied": applied}


# ---------------------------------------------------------------- detect
def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def detect() -> tuple[dict, dict]:
    """-> ({book: {page: reason}}, {book: [(idx, entry, report)] for LLM})"""
    reocr: dict[str, dict[int, str]] = {b: {} for b in BOOKS}
    flagged: dict[str, list] = {}
    for b in BOOKS:
        rows = read_jsonl(b)
        for e in rows:
            if e.get("page") and any(i.kind == "script_mix" for i in ah.check_text(" ".join(strings(e))).issues):
                reocr[b][e["page"]] = "script_mix"
        if b in RU_FIELDS:
            reps = score_entries(rows, RU_FIELDS[b])
            flagged[b] = [(i, e, r) for i, (e, r) in enumerate(zip(rows, reps)) if not r.is_clean]
            if b in BOUNDARY_REOCR:
                for _, e, r in flagged[b]:
                    if r.suspect_fields and e.get("page"):
                        for pg in (e["page"], e["page"] + 1):
                            reocr[b].setdefault(pg, "boundary")
        if b == "gamzatov":
            # A gloss this thin/structured never happens by design in this
            # book -- every headword gets at least a short Russian
            # translation. An entry with none, but with an example already
            # extracted, is a dropped OCR line far more often than it's the
            # rare genuine "see the next printing of this same headword"
            # convention, so send it back for another pass rather than
            # silently accepting a hole in the data.
            for e in rows:
                if (e.get("page") and e["senses"][0].get("text") == "" and e.get("examples")
                        and (b, e["page"]) not in VERIFIED_EMPTY_GLOSS):
                    reocr[b].setdefault(e["page"], "empty_gloss")
        if b == "ru-av-fraz":
            # entries are numbered 1..N within each letter section; a missing
            # number means an entry the OCR dropped (or a column cut it) --
            # re-read the pages on both sides of the gap
            runs, cur, prev = [], [], 0
            for e in rows:
                if "n" not in e:
                    continue
                if e["n"] == 1 and prev > 3:
                    runs.append(cur)
                    cur = []
                cur.append(e)
                prev = e["n"]
            runs.append(cur)
            for run in runs:
                byn = {}
                for e in run:
                    byn.setdefault(e["n"], e)
                for k in range(2, max(byn, default=1) + 1):
                    if k not in byn:
                        for nb in (max((n for n in byn if n < k), default=None),
                                   min((n for n in byn if n > k), default=None)):
                            if nb is not None and byn[nb].get("page"):
                                reocr[b].setdefault(byn[nb]["page"], "numbering_gap")
        if b == "paremii":
            # A table row with a headword but a completely blank definition
            # cell (no text, no examples at all) is essentially always a
            # dropped cell at a page/column break, not a genuine blank
            # entry -- the print dictionary doesn't define a headword with
            # nothing.
            for e in rows:
                if e.get("page") and not e["senses"][0].get("text") and not e["senses"][0].get("examples"):
                    reocr[b].setdefault(e["page"], "empty_def")
    return reocr, flagged


def requeue(book: str, pages: set[int]) -> int:
    path = jobs_path(book)
    jobs = json.loads(path.read_text())
    n = 0
    for j in jobs:
        if j.get("book_page") in pages and j["status"] == "done":
            j.update(status="pending", attempts=0, qc_status="pending", qc_attempts=0, qc_note="")
            n += 1
    path.write_text(json.dumps(jobs, ensure_ascii=False, indent=1))
    return n


# ---------------------------------------------------------------- LLM
def core(w: str) -> str:
    return re.sub(r"[^\wЁё]", "", w).lower()


def lev(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def accept_typo(wrong: str, fix: str) -> bool:
    cw, cf = core(wrong), core(fix)
    if len(cw) < 5 or not cf or cw == cf or cw[0] != cf[0] or "ӏ" in cw or "Ӏ" in wrong:
        return False
    if lev(cw, cf) > 2:
        return False
    unknown = hunspell_unknown([cw, cf])
    return cw in unknown and cf not in unknown


def llm_review(st: dict, flagged: dict) -> tuple[int, int]:
    keys = [(n, v.strip()) for n, v in json.loads(d.KEYS_PATH.read_text()).items() if v.strip()]
    cycle = itertools.cycle(keys)
    todo = []
    for b, items in flagged.items():
        for i, e, r in items:
            h = hashlib.sha1(json.dumps(e, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
            if f"{b}:{h}" not in st["llm_seen"]:
                todo.append({"id": f"{b}:{i}", "hash": f"{b}:{h}", "entry": e,
                             "suspect_words": sorted(set(r.misspellings + [w for f in r.suspect_fields for w in f.unknown]))[:12]})
    patches = json.loads(PATCHES.read_text(encoding="utf-8")) if PATCHES.exists() else []
    known = {(p["book"], p["page"], p["word"], p["was"]) for p in patches}
    new_patches = 0
    for k in range(0, len(todo), BATCH):
        if quota_left() < 20:
            break
        batch = todo[k:k + BATCH]
        prompt = lc.PROMPT + "\n".join(json.dumps({x: r[x] for x in ("id", "entry", "suspect_words")}, ensure_ascii=False) for r in batch)
        text = None
        for _ in range(6):
            name, key = next(cycle)
            if not d.reserve(name, d.QC_MODEL):
                continue
            try:
                text = d.call_model(d.QC_MODEL, key, [], prompt)
                break
            except Exception as ex:  # noqa: BLE001
                d.refund(name, d.QC_MODEL)
                if "per day" in str(ex):
                    d.mark_exhausted(name, d.QC_MODEL)
                time.sleep(5)
        if text is None:
            continue
        m = re.search(r"\[.*\]", text, re.S)
        try:
            verdicts = json.loads(m.group(0)) if m else []
        except json.JSONDecodeError:
            verdicts = []
        by_id = {r["id"]: r for r in batch}
        for v in verdicts:
            if not isinstance(v, dict) or v.get("verdict") != "typo" or v.get("id") not in by_id:
                continue
            r = by_id[v["id"]]
            e = r["entry"]
            wrong, fix = v.get("wrong") or "", v.get("fix") or ""
            if accept_typo(wrong, fix):
                key_ = (e.get("book"), e.get("page"), e.get("word") or e.get("phrase"), wrong)
                if key_ not in known:
                    patches.append({"book": key_[0], "page": key_[1], "word": key_[2], "was": wrong, "now": fix, "by": "flash-lite"})
                    known.add(key_)
                    new_patches += 1
        for r in batch:
            st["llm_seen"][r["hash"]] = 1
        PATCHES.write_text(json.dumps(patches, ensure_ascii=False, indent=1), encoding="utf-8")
        save_state(st, "llm_review", f"{min(k + BATCH, len(todo))}/{len(todo)} entries, +{new_patches} typo patches")
    return len(todo), new_patches


# ---------------------------------------------------------------- main
def main() -> None:
    st = load_state()
    while True:
        if ocr_busy():
            if not daemon_active():
                unstick(st)
                subprocess.run(["sudo", "systemctl", "start", "av-books-ocr"])
            save_state(st, "waiting_for_ocr", "OCR daemon has pending jobs")
            time.sleep(300)
            continue
        st["cycle"] += 1
        save_state(st, "rebuilding", f"cycle {st['cycle']}")
        info = rebuild()
        save_state(st, "checking", f"patches applied {info['patches_applied']}")
        reocr, flagged = detect()
        queued = {}
        for b, pages in reocr.items():
            fresh = set()
            for pg, why in pages.items():
                k = f"{b}:{pg}"
                if st["rounds"].get(k, 0) >= MAX_ROUNDS:
                    if k not in st["gave_up"]:
                        st["gave_up"].append(k)
                    continue
                st["rounds"][k] = st["rounds"].get(k, 0) + 1
                fresh.add(pg)
            if fresh:
                queued[b] = requeue(b, fresh)
        if any(queued.values()):
            st["history"].append({"cycle": st["cycle"], "at": now(), "requeued_jobs": queued})
            save_state(st, "reocr_requeued", json.dumps(queued))
            subprocess.run(["sudo", "systemctl", "start", "av-books-ocr"])
            time.sleep(60)
            continue
        if quota_left() < 20:
            wait = d.seconds_until_reset() + 60
            save_state(st, "waiting_quota", f"flash-lite quota low, sleeping {wait / 3600:.1f}h")
            time.sleep(wait)
            continue
        n_llm, n_new = llm_review(st, flagged)
        st["typo_applied"] = len(json.loads(PATCHES.read_text(encoding="utf-8"))) if PATCHES.exists() else 0
        if n_new:
            continue  # re-parse with the new patches, then re-check
        if n_llm and quota_left() < 20:
            continue
        FINAL.mkdir(exist_ok=True)
        for b in BOOKS:
            (FINAL / f"{b}.jsonl").write_bytes((ROOT / "jsonl" / f"{b}.jsonl").read_bytes())
        st["history"].append({"cycle": st["cycle"], "at": now(), "converged": True})
        save_state(st, "converged", f"{len(st['gave_up'])} pages need a human look")
        time.sleep(3600 * 6)


if __name__ == "__main__":
    main()
