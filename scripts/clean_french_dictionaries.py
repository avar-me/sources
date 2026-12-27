#!/usr/bin/env python3
"""Prepare/apply the approved French migration, with reversible provenance.

No model calls. Default is dry-run; --apply writes data only after recording
the source map and field changes. Re-running an applied bundle checks hashes.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path

from audit_french_dictionaries import (
    ROOT, CYR, SOURCE_LABELS, av_match, signature, structural_errors,
)

APPROVED_INPUTS = {
    'fr-av': '8e9fd72d226b88f58c844502e6988793cd95489f4a99b0655991bc4391098370',
    'av-fr': '0c3760a6c43b336984191c60c5fbcd0126f27337835b0304962a10dc73ec94f4',
    'ru-av': '17d25b8dde127f701eae28ae12fcd590552c14f01c46eeb7e383e1a331d33d2e',
}


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def changes(before, after, path=()):
    """Field-level reversible delta, preserving list positions and absent keys."""
    if before == after:
        return []
    if isinstance(before, dict) and isinstance(after, dict):
        out = []
        for key in dict.fromkeys([*before, *after]):
            if key in before and key in after:
                out.extend(changes(before[key], after[key], (*path, key)))
            else:
                out.append({'path': list((*path, key)), 'before_present': key in before,
                            'after_present': key in after,
                            'before': before.get(key), 'after': after.get(key)})
        return out
    if isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        return [c for i, (a, b) in enumerate(zip(before, after)) for c in changes(a, b, (*path, i))]
    return [{'path': list(path), 'before_present': True, 'after_present': True,
             'before': before, 'after': after}]


def clean_fr(entry, translated_by_ru, labels):
    out = copy.deepcopy(entry)
    counts = Counter()
    for key in ('forms', 'stem', 'stress'):
        if key in out:
            del out[key]
            counts['removed_' + key] += 1
    if 'labels' in out:
        remaining = [v for v in out['labels'] if v not in SOURCE_LABELS]
        if remaining != out['labels']:
            counts['entries_with_removed_source_grammar'] += 1
            counts['removed_source_grammar_values'] += len(out['labels']) - len(remaining)
            if remaining:
                out['labels'] = remaining
            else:
                del out['labels']
    if out['word'] != out['word'].strip():
        out['word'] = out['word'].strip()
        counts['trimmed_headwords'] += 1
    for sense in out.get('senses', []):
        if sense.get('comment_lang') == 'ru':
            sense['comment_lang'] = 'fr'
            counts['retagged_sense_comments'] += 1
        for example in sense.get('examples', []):
            if 'labels' in example:
                old = example['labels']
                example['labels'] = [labels[v] if CYR.search(v) else v for v in old]
                counts['translated_example_label_values'] += sum(a != b for a, b in zip(old, example['labels']))
    for link in out.get('see_also', []):
        targets = translated_by_ru.get(link['target'], set())
        if len(targets) == 1:
            link['target'] = next(iter(targets)).strip()
            counts['rebound_references'] += 1
        else:
            counts['unresolved_references'] += 1
        if link.get('comment_lang') == 'ru' and CYR.search(link.get('comment', '')):
            # The reversible delta stores the Russian note as source material.
            del link['comment']
            del link['comment_lang']
            counts['archived_russian_reference_comments'] += 1
    return out, counts


def prepare(root, glossary):
    ru, av = read(root/'data/ru-av.jsonl'), read(root/'data/av-ru.jsonl')
    fr, af = read(root/'data/fr-av.jsonl'), read(root/'data/av-fr.jsonl')
    index = defaultdict(list)
    for line, entry in enumerate(ru, 1):
        index[signature(entry)].append((line, entry))
    origins = []
    translated = defaultdict(set)
    for entry in fr:
        hits = index[signature(entry)]
        if len(hits) != 1:
            raise ValueError(f"Ambiguous RU origin: {entry['word']}")
        origins.append(hits[0])
        translated[hits[0][1]['word']].add(entry['word'].strip())
    av_index = defaultdict(list)
    for line, entry in enumerate(av, 1):
        av_index[(entry['word'], entry.get('homonym'))].append((line, entry))
    matches = [av_match(e, av_index[(e['word'], e.get('homonym'))]) for e in af]
    reuse = Counter(h[0] for h in matches if h)
    records, outputs, totals = {}, {}, {}
    for direction, entries in [('fr-av', fr), ('av-fr', af)]:
        records[direction], outputs[direction] = [], []
        counts = Counter()
        for line, entry in enumerate(entries, 1):
            if direction == 'fr-av':
                source_line, source = origins[line-1]
                result, n = clean_fr(entry, translated, glossary['labels'])
                counts.update(n)
                source_name = 'ru-av'
            else:
                hit = matches[line-1]
                hit = hit if hit and reuse[hit[0]] == 1 else None
                source_line, source = hit if hit else (None, None)
                source_name = 'av-ru'
                result = copy.deepcopy(entry)
                if source is not None:
                    for key in ('forms', 'stem', 'stress', 'gender_forms', 'spelling_forms'):
                        if entry.get(key) != source.get(key):
                            if key in source:
                                result[key] = copy.deepcopy(source[key])
                            else:
                                result.pop(key, None)
                            counts['synced_' + key] += 1
            errors = structural_errors(result)
            if errors:
                raise ValueError((direction, line, errors))
            delta = changes(entry, result)
            if delta:
                counts['changed_entries'] += 1
            # IDs identify this frozen review snapshot; never identify by word.
            record = {'id': f'{direction}-{line:05d}-{digest(entry)[:16]}',
                      'line': line, 'word': result['word'],
                      'before_sha256': digest(entry), 'after_sha256': digest(result),
                      'source': {'file': f'data/{source_name}.jsonl', 'line': source_line,
                                 'word': source['word'] if source else None,
                                 'article_sha256': digest(source) if source else None},
                      'changes': delta}
            records[direction].append(record)
            outputs[direction].append(result)
        totals[direction] = dict(counts)
    return records, outputs, totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--glossary', type=Path, default=ROOT.parent/'multilang.avar.me/glossary/ruav/fr.json')
    parser.add_argument('--bundle', type=Path, default=ROOT/'changelog/2026-12-27-french-cleanup')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    manifest_path = args.bundle/'manifest.json'
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        if all(file_hash(ROOT/p) == h for p, h in manifest['outputs'].items()):
            print('Already applied; output fingerprints match. No files changed.')
            return
        reviewed = ROOT/'changelog/2026-12-27-french-review/manifest.json'
        if reviewed.exists():
            later = json.loads(reviewed.read_text())
            effective=dict(later['outputs'])
            following=ROOT/'changelog/2026-12-27-french-reference-targets/manifest.json'
            if following.exists():
                post=json.loads(following.read_text())
                assert all(effective[p]==h for p,h in post['inputs'].items())
                effective.update(post['outputs'])
            if later['inputs'] == manifest['outputs'] and all(file_hash(ROOT/p) == h for p,h in effective.items()):
                print('Cleanup followed by the verified 256-candidate review. No files changed.')
                return
        raise SystemExit('Existing bundle differs from current data; refusing to overwrite provenance.')
    glossary = json.loads(args.glossary.read_text())
    for name, expected in APPROVED_INPUTS.items():
        if file_hash(ROOT/f'data/{name}.jsonl') != expected:
            raise SystemExit(f'{name}: input differs from reviewed snapshot; audit first.')
    records, outputs, totals = prepare(ROOT, glossary)
    print(json.dumps(totals, ensure_ascii=False, indent=2))
    if not args.apply:
        print('Dry run: no files changed. Use --apply to record provenance and update data.')
        return
    args.bundle.mkdir(parents=True, exist_ok=True)
    # Freeze the exact small glossary used so the migration is reproducible.
    (args.bundle/'glossary.json').write_text(json.dumps(glossary, ensure_ascii=False, indent=2)+'\n')
    manifest = {'version': 1, 'inputs': {}, 'outputs': {}, 'counts': totals,
                'identity': 'IDs belong to the frozen review snapshot; line + article hash required when applying RFI.'}
    for name in ('ru-av', 'av-ru', 'fr-av', 'av-fr'):
        p = Path(f'data/{name}.jsonl')
        manifest['inputs'][str(p)] = file_hash(ROOT/p)
    rendered = {}
    for direction, entries in outputs.items():
        (args.bundle/f'{direction}-provenance.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in records[direction]))
        original = (ROOT/f'data/{direction}.jsonl').read_text().splitlines(True)
        rendered[direction] = ''.join(old if json.loads(old) == new else json.dumps(new, ensure_ascii=False)+'\n' for old, new in zip(original, entries))
        manifest['outputs'][f'data/{direction}.jsonl'] = hashlib.sha256(rendered[direction].encode()).hexdigest()
    # Persist provenance and fingerprints before touching published data.
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    for direction, text in rendered.items():
        (ROOT/f'data/{direction}.jsonl').write_text(text)


if __name__ == '__main__':
    main()
