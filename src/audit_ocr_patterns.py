#!/usr/bin/env python3
"""Read-only, deterministic OCR candidate audit. No LLM calls or data rewrites.

Run: python3 src/audit_ocr_patterns.py --output-prefix reports/YYYY-MM-DD-ocr-patterns
A finding is evidence for review, not authorization to replace text.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata as ud

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE = {'av-ru', 'av-ru.1936', 'av-ru.1936.latin'} | {
    f'{a}-{b}' for a, b in [('av', x) for x in ['en','de','fr','tr','uk','be']] +
    [(x, 'av') for x in ['en','de','fr','tr','uk','be']]}
MONOLINGUAL = {'magna', 'avar-fraz'}
TEXT_KEYS = {'word','phrase','text','title','av','ru','translation','literal',
             'comment','precomment','forms','spelling_forms','target','variants','stem','labels'}
LETTERS = 'А-Яа-яЁёӀӏ'
TOKEN = re.compile(rf'[{LETTERS}0-9]+(?:[\u0300-\u036f][{LETTERS}0-9]*)*')
CYR = re.compile(rf'[{LETTERS}]')
VOWELS = set('аеёиоуыэюяАЕЁИОУЫЭЮЯ')
PAL_BASES = set('тгкхцчТГКХЦЧлпЛП')  # Rare authorial лӏ/пӏ are not rejected.
DIGRAPH_BASES = {'ь': set('гкхГКХ'), 'ъ': set('гкхлГКХЛ'),
                 'ӏ': PAL_BASES, 'Ӏ': PAL_BASES}
ROMAN = re.compile(r'[ХXIVLCMDӀӏ1]+', re.I)
VERSION = 1


def leaves(obj, path=''):
    if isinstance(obj, dict):
        for k, value in obj.items():
            yield from leaves(value, f'{path}.{k}' if path else k)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            yield from leaves(value, f'{path}[{i}]')
    elif isinstance(obj, str):
        key = re.sub(r'\[\d+\]', '', path).rsplit('.', 1)[-1]
        if key in TEXT_KEYS:
            yield path, key, obj


def is_avar(source, path, key):
    if key in {'av','word','phrase','forms','spelling_forms','stem','variants','target'}:
        return not (source.startswith('ru-av') and key in {'word','stem','forms'}) and not (
            source == 'ru-av-fraz' and key == 'phrase')
    if source in MONOLINGUAL:
        return key in {'text','comment','precomment'}
    if source.startswith('ru-av'):
        return key == 'text'
    return False


def units(word):
    """Consume actual digraphs before testing repeated graphemes."""
    chars = [c for c in ud.normalize('NFC', word) if c not in '\u0300\u0301']
    out = []
    for c in chars:
        if c in DIGRAPH_BASES and out and out[-1][-1] in DIGRAPH_BASES[c]:
            out[-1] += c
        else:
            out.append(c)
    return out


def findings(text, path, source):
    key = re.sub(r'\[\d+\]', '', path).rsplit('.', 1)[-1]
    av = is_avar(source, path, key)

    def item(rule, a, b, suggestion=None):
        return {'rule': rule, 'start': a, 'end': b, 'fragment': text[a:b],
                'suggestion': suggestion, 'context': text[max(0,a-65):min(len(text),b+65)]}

    # Whitespace after a hyphen inside a word is a candidate. Ordinary lexical
    # hyphens, suffix headings (-изе) and punctuation dashes are not rewritten.
    for m in re.finditer(rf'([{LETTERS}]{{2,}})-([ \t\r\n]+)([{LETTERS}]{{2,}})', text):
        yield item('hyphen_with_space', m.start(), m.end(), m[1]+m[3])
    m = re.search(rf'[{LETTERS}][{LETTERS}\u0300-\u036f]*-\s*$', text)
    if m:
        yield item('trailing_hyphen', m.start(), m.end())

    if (re.fullmatch(r'senses\[\d+\]\.text', path) or
            re.search(r'(?:^|\.)examples\[\d+\]\.(av|ru)$', path)):
        if re.fullmatch(r'\s*[А-ЯЁӀӏ]{1,2}\s*', text):
            yield item('isolated_example_or_gloss_letters', 0, len(text))
    if key in {'text','labels'} and re.fullmatch(r'[\s,;:.()\[\]–—-]+', text):
        yield item('punctuation_only_field', 0, len(text))
    if re.fullmatch(r'senses\[\d+\]\.text', path) and re.match(
            r'^,\s*(лъ|лълъ|щив|щий|щиб|щал|сун|кибе|поэт)', text):
        yield item('valency_instead_of_definition', 0, len(text))

    for m in TOKEN.finditer(text):
        word = m[0]
        if len(word) < 3:
            continue
        roman = bool(ROMAN.fullmatch(word))
        # Two identical consonants/digraphs are common and legal. Three or more
        # are reported, but never reduced without a separate review.
        us = units(word)
        for i in range(len(us)-2):
            if us[i][0].isalpha() and us[i].lower() == us[i+1].lower() == us[i+2].lower() and us[i][0].lower() not in 'аеёиоуыэюя':
                if not roman and word.upper() not in {'СССР','РСФСР','КПСС'}:
                    yield item('triple_consonant_grapheme', m.start(), m.end())
                break
        if not roman and re.search(r'[ьъ]{2,}|[ьъ][Ӏӏ]|[Ӏӏ][ьъ]', word, re.I):
            yield item('consecutive_modifiers', m.start(), m.end())
        if av and not roman:
            for j,c in enumerate(word):
                if c in 'Ӏӏ' and j and word[j-1] not in PAL_BASES:
                    yield item('palochka_after_unexpected_base', m.start(), m.end())
                    break
        if re.search(r'[а-яё][А-ЯЁЪЬӀ]{1,}[а-яё]', word):
            yield item('internal_capital', m.start(), m.end())
        if key in {'word','phrase'} and re.search(r'[А-Яа-яЁё][0-9]+[А-Яа-яЁё]',word):
            yield item('digit_inside_headword', m.start(), m.end())
    if key in {'word','phrase'}:
        m = re.match(r'\d+(?=[А-Яа-яЁё]{3})', text)
        if m:
            yield item('digit_at_start_of_headword', m.start(), m.end())
        for m in re.finditer('\u0301', text):
            if m.start() and text[m.start()-1].isalpha() and text[m.start()-1] not in VOWELS:
                # Latin transcriptions are outside this audit; stress on a
                # Cyrillic consonant is suspicious, not auto-movable.
                if CYR.fullmatch(text[m.start()-1]):
                    yield item('stress_on_consonant', m.start()-1, m.end())


def structural_findings(entry):
    """Patterns requiring field moves, not mere character replacement."""
    senses = entry.get('senses', [])
    for i, sense in enumerate(senses):
        text = sense.get('text','')
        balance = text.count('(') - text.count(')')
        if balance > 0 and i+1 < len(senses):
            merged = text
            for following in senses[i+1:]:
                if not isinstance(following.get('text'),str):
                    break
                merged += '; ' + following['text']
                balance += following['text'].count('(')-following['text'].count(')')
                if balance <= 0:
                    yield {'rule':'parenthesis_split_across_senses','field':f'senses[{i}].text',
                           'fragment':text,'suggestion':merged,'context':merged,'start':0,'end':len(text)}
                    break
    for i, example in enumerate(entry.get('examples', [])):
        av = example.get('av','')
        if re.match(rf'^[А-ЯЁӀӏ][А-ЯЁӀӏ \u0300-\u036f–-]{{5,}}(?:\([^)]{{1,35}}\)\s*)?\s*(?:гл\.|сущ\.|прил\.|нар\.)', av):
            yield {'rule':'headword_inside_example','field':f'examples[{i}].av',
                   'fragment':av,'suggestion':None,'context':av,'start':0,'end':len(av)}


def source_paths(names):
    paths = sorted((ROOT/'data').glob('*.jsonl'))
    if names:
        missing = set(names)-{p.stem for p in paths}
        if missing:
            raise ValueError(f'Unknown sources: {sorted(missing)}')
    return [p for p in paths if (not names or p.stem in names) and p.stem not in EXCLUDE]


def run(paths):
    # Frequency is evidence only; it is never treated as linguistic correctness.
    freq = Counter()
    entries = []
    fingerprints = {}
    nrecords = 0
    for p in paths:
        raw = p.read_bytes()
        fingerprints[str(p.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest()
        for i, line in enumerate(raw.decode('utf-8').splitlines(), 1):
            if not line.strip():
                continue
            entry = json.loads(line)
            entries.append((p, i, entry))
            nrecords += 1
            for path,key,text in leaves(entry):
                if key != 'labels':
                    freq.update(m[0].casefold() for m in TOKEN.finditer(text))
    out = []
    for p, i, entry in entries:
        where = {'file':str(p.relative_to(ROOT)), 'line':i, 'source':p.stem,
                 'word':entry.get('word',entry.get('phrase',entry.get('title',''))),
                 'page':entry.get('page')}
        seen = set()
        for path,key,text in leaves(entry):
            for f in findings(text,path,p.stem):
                k=(path,f['rule'],f['start'],f['end'])
                if k in seen:
                    continue
                seen.add(k)
                f.update(where,field=path)
                if f['suggestion']:
                    f['suggestion_occurrences_in_scanned_sources']=freq[f['suggestion'].casefold()]
                out.append(f)
        for f in structural_findings(entry):
            f.update(where)
            out.append(f)
    for i, f in enumerate(out,1):
        f['id']=i
    return out, {'version':VERSION,'records':nrecords,'sources':fingerprints,
                 'findings':len(out),'rules':dict(Counter(f['rule'] for f in out)),
                 'note':'Candidates only. No data modified; derived/translations excluded. Historical Latin needs its own audit.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',action='append',default=[],help='Source id; repeat for multiple sources')
    parser.add_argument('--output-prefix',required=True)
    args=parser.parse_args()
    out, meta=run(source_paths(args.source))
    prefix=Path(args.output_prefix)
    # Refuse report paths inside data: this tool must never replace sources.
    data=(ROOT/'data').resolve()
    if prefix.resolve().is_relative_to(data):
        parser.error('Reports cannot be written inside data/')
    prefix.parent.mkdir(parents=True,exist_ok=True)
    prefix.with_suffix('.jsonl').write_text(''.join(json.dumps(f,ensure_ascii=False)+'\n' for f in out),encoding='utf-8')
    prefix.with_suffix('.summary.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in meta.items() if k!='sources'},ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
