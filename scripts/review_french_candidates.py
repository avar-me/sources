#!/usr/bin/env python3
"""Resolve the reviewed 256 French preflight candidates; dry-run by default.

Uses local canonical dictionaries and existing French translation memory only.
Remaining references to genuinely absent source articles are reported, never
invented. Run with --apply after inspecting the generated decision preview.
"""
import argparse
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path
import sys

from audit_french_dictionaries import ROOT, av_match, structural_errors, REF_FIELDS
from clean_french_dictionaries import changes, digest, file_hash, read

BUNDLE = ROOT/'changelog/2026-12-27-french-review'
QUEUE = ROOT/'reports/2026-12-27-french-needs-review.jsonl'
RENAMES = {2447: 'бокъине', 9651: 'къуцӏ-къуцӏ', 9674: 'кьабизаби',
           9886: 'кьинкӏизе', 20890: 'цӏинкрахине'}
FRENCH_HEADS = {
    19868: ("selon le verbe оползти", "s'affaisser; glisser"),
    19869: ("selon le verbe оползти", "contourner en rampant"),
    33720: ("통나무 (ou nabot / stupide)", "de farine torréfiée"),
    34864: ("dompter,馴r", "dompter"),
    37746: ("chیک", "chic"),
    38787: ("de юфть", "en cuir de Russie"),
}
# Resolution helpers preserve the source's printed target/variant. These are
# individually checked against both the canonical meaning and an existing row;
# edit distance alone is never sufficient (e.g. искоренить != искровенить).
AV_HELPERS = {
    'бурятиязул': 'бурятазул', 'чумуч': 'ччумучч',
    'руцӏцӏаралго': 'руцӏцӏалалго', 'кьенкьро': 'кьинкь',
    'килищгӏанасеб': 'килищгӏананасеб', 'хумелаг': 'хомелег',
    'ялгъан': 'ялгъав', 'мордовазул': 'мордовиязул',
    'словениязул': 'словеназул', 'социалистазулаб': 'социализмалъулаб',
    'тансу': 'тунсу', 'хъарбузалъул': 'хъарпузалъул',
    'цӏцӏура': 'цӏура', 'хъартай': 'хъарт',
}
MANUAL_TRANSLATIONS = {
    'избирать, избрать кого-либо, что-либо': "élire quelqu'un; choisir quelque chose",
    'собирать колосы': 'glaner des épis',
    'обматывать, обмотать; завёртывать, завернуть; закутывать, закутать':
        'envelopper; enrouler; emmitoufler',
    'закутывать, завёртывать, обряжать в саван': 'envelopper dans un linceul',
}


def norm(word):
    return word.casefold().replace('ё', 'е')


def valid_targets(entries):
    return {norm(w) for e in entries for k in ('word','forms','gender_forms','spelling_forms')
            for w in ([e[k]] if isinstance(e.get(k),str) else e.get(k,[]))}


def process():
    old = {n: read(ROOT/f'data/{n}.jsonl') for n in ('av-fr','fr-av')}
    out = copy.deepcopy(old)
    av, ru = read(ROOT/'data/av-ru.jsonl'), read(ROOT/'data/ru-av.jsonl')
    provenance = {n: read(ROOT/f'changelog/2026-12-27-french-cleanup/{n}-provenance.jsonl') for n in old}
    source = {n: {r['line']: r['source'] for r in provenance[n]} for n in old}
    ids = {n: {r['line']: r['id'] for r in provenance[n]} for n in old}
    candidates = read(QUEUE)
    assert len(candidates) == 256
    evidence = []
    for line, (before, after) in FRENCH_HEADS.items():
        entry = out['fr-av'][line-1]
        assert entry['word'] == before
        entry['word'] = after
    entry = out['fr-av'][19866-1]
    assert entry['see_also'] == [{'target':'selon le verbe оползти','kind':'see','refwordnum':'1,2'}]
    entry['word'] = "s'affaisser; glisser; contourner en rampant"
    entry['see_also'] = [{'target': FRENCH_HEADS[n][1], 'kind':'see'} for n in (19868,19869)]
    for entry in out['fr-av']:
        for link in entry.get('see_also',[]):
            for before,after in FRENCH_HEADS.values():
                if before != 'selon le verbe оползти' and link['target'] == before:
                    link['target'] = after
    sense = out['av-fr'][2125-1]['senses'][0]
    assert sense['text'] == 'faire fondre; liquéfier; растапливать'
    sense['text'] = 'faire fondre; liquéfier'
    example = out['av-fr'][14312-1]['senses'][1]['examples'][184]
    assert example['fr'] == 'courageux, отважный, бесстрашный, мужественный, смелый; не из трусливого десятка'
    example['fr'] = "courageux; brave; intrépide; vaillant; hardi; qui n'est pas du genre peureux"
    for line, word in RENAMES.items():
        entry = out['av-fr'][line-1]
        hits = [(i,e) for i,e in enumerate(av,1) if e['word'] == word]
        assert len(hits) == 1
        source_line, canonical = hits[0]
        assert len(entry['senses']) == len(canonical['senses'])
        for key in ('word','forms','stem','stress','gender_forms','spelling_forms'):
            if key in canonical: entry[key] = copy.deepcopy(canonical[key])
            else: entry.pop(key,None)
        if line == 9651:
            entry['pos'],entry['form'] = 'nom','nominatif'
        for s,t in zip(entry['senses'],canonical['senses']):
            if 'forms' in t: s['forms'] = copy.deepcopy(t['forms'])
            assert len(s.get('examples',[])) == len(t.get('examples',[]))
            for x,y in zip(s.get('examples',[]),t.get('examples',[])):
                x['av'] = y['av']
        source['av-fr'][line] = {'file':'data/av-ru.jsonl','line':source_line,
                                 'word':word,'article_sha256':digest(canonical)}
    # The remaining 18 homographs are disambiguated by grammatical references,
    # sense/example structure and stress, without changing their translations.
    av_index = defaultdict(list)
    for i,e in enumerate(av,1): av_index[(e['word'],e.get('homonym'))].append((i,e))
    matches = []
    for line,e in enumerate(out['av-fr'],1):
        hit = av_match(e,av_index[(e['word'],e.get('homonym'))])
        assert hit is not None, (line,e['word'])
        matches.append(hit)
        source['av-fr'][line] = {'file':'data/av-ru.jsonl','line':hit[0],
                                 'word':hit[1]['word'],'article_sha256':digest(hit[1])}
    assert len({h[0] for h in matches}) == len(matches)
    # Resolve source variants only when the alias denotes the same Russian
    # lemma. Four reviewed cases: optional reflexive, forms, ё/е, future typo.
    ru_aliases = defaultdict(set)
    for line,e in enumerate(ru,1):
        for word in [e['word']]+e.get('forms',[]):
            ru_aliases[norm(word)].add(e['word'])
            if word.endswith('(ся)'):
                ru_aliases[norm(word[:-4])].add(e['word'])
                ru_aliases[norm(word[:-4]+'ся')].add(e['word'])
    ru_aliases['удасться'].add('удаться')
    translated = defaultdict(set)
    for line,e in enumerate(out['fr-av'],1):
        translated[ru[source['fr-av'][line]['line']-1]['word']].add(e['word'])
    for x in candidates:
        if x['file'] != 'data/fr-av.jsonl' or x['rule'] != 'unresolved_reference_not_proven_typo': continue
        choices = {word for lemma in ru_aliases[norm(x['current'])] for word in translated[lemma]}
        if len(choices) == 1:
            entry = out['fr-av'][x['line']-1]
            index = int(x['field'].split('[')[1].split(']')[0])
            entry['see_also'][index]['target'] = next(iter(choices))
    # Add only the canonical articles needed by these existing references.
    # Source headword renames above eliminate one apparent omission.
    targets = {x['current'] for x in candidates if x['file']=='data/av-fr.jsonl' and x['rule']=='unresolved_reference_not_proven_typo'}
    missing = targets - {e['word'] for e in out['av-fr']}
    sys.path.insert(0,str(ROOT.parent/'multilang.avar.me/tools'))
    import common, build
    memory = common.load_memory('fr')
    glossary = common.load_glossary('fr')
    for text,french in MANUAL_TRANSLATIONS.items():
        sid = common.segment_id(common.normalize_ru(text))
        assert build.lookup_memory(memory,text) is None, text
        memory[sid] = {'text':french,'status':'manual','ru':text}
    added = []
    keys = common.compute_article_keys(av)
    for i,(canonical,key) in enumerate(zip(av,keys),1):
        if canonical['word'] not in missing:continue
        gaps,labels = set(),set()
        built = build.build_article(canonical,'fr',memory,glossary,gaps,labels,False,key)
        assert not gaps and not labels, (canonical['word'],gaps,labels)
        assert not structural_errors(built),canonical['word']
        added.append((i,built))
    assert len(added)==14
    # Known compound links retain their printed target; restore canonical helper.
    for line,e in enumerate(out['av-fr'],1):
        canonical = av[source['av-fr'][line]['line']-1]
        for link in e.get('see_also',[]):
            if link['target'] in AV_HELPERS:
                link['link_helper'] = AV_HELPERS[link['target']]
            elif not link.get('link_helper'):
                exact = [r for r in canonical.get('see_also',[]) if r['target']==link['target'] and r.get('link_helper')]
                if len(exact)==1:link['link_helper']=exact[0]['link_helper']
    # Snapshot each original article before adding rows, then insert in canonical
    # source order. Existing rows retain their relative order and review IDs.
    deltas = []
    for direction,entries in out.items():
        for line,(before,after) in enumerate(zip(old[direction],entries),1):
            delta=changes(before,after)
            if delta:deltas.append({'file':f'data/{direction}.jsonl','old_line':line,
                                    'article_id':ids[direction][line],
                                    'before_sha256':digest(before),'after_sha256':digest(after),
                                    'changes':delta})
    combined = [(source['av-fr'][line]['line'],e,ids['av-fr'][line],source['av-fr'][line],line)
                for line,e in enumerate(out['av-fr'],1)]
    for i,e in added:
        identity=f'av-fr-added-{digest(av[i-1])[:24]}'
        position=next((j for j,row in enumerate(combined) if row[0]>i),len(combined))
        combined.insert(position,(i,e,identity,
                         {'file':'data/av-ru.jsonl','line':i,'word':e['word'],'article_sha256':digest(av[i-1])},None))
        deltas.append({'file':'data/av-fr.jsonl','article_id':identity,
                       'operation':'add_from_canonical_source','source_line':i,'article':e})
    assert [r[4] for r in combined if r[4] is not None] == list(range(1,len(old['av-fr'])+1))
    out['av-fr']=[r[1] for r in combined]
    maps={'av-fr':[],'fr-av':[]}
    for line,(_,e,identity,origin,old_line) in enumerate(combined,1):
        maps['av-fr'].append({'id':identity,'line':line,'previous_line':old_line,'after_sha256':digest(e),'source':origin})
    for line,e in enumerate(out['fr-av'],1):
        maps['fr-av'].append({'id':ids['fr-av'][line],'line':line,'previous_line':line,
                              'after_sha256':digest(e),'source':source['fr-av'][line]})
    by_id={n:{r['id']:r for r in records} for n,records in maps.items()}
    restored_words={e['word'] for _,e in added}|set(RENAMES.values())
    valid={n:valid_targets(entries) for n,entries in out.items()}
    source_heads={'av-fr':{e['word'] for e in av},'fr-av':{e['word'] for e in ru}}
    for x in candidates:
        n=Path(x['file']).stem
        r=by_id[n][x['article_id']]
        entry=out[n][r['line']-1]
        rule=x['rule']
        decision={**x,'current_line':r['line'],'current_article_sha256':r['after_sha256']}
        if rule=='ambiguous_or_missing_canonical_source_match':
            decision.update(status='fixed' if x['line'] in RENAMES else 'confirmed',
                            resolution='canonical_headword_corrected' if x['line'] in RENAMES else 'homograph_source_identified',source=r['source'])
        elif rule=='unresolved_reference_not_proven_typo':
            index=int(x['field'].split('[')[1].split(']')[0]);link=entry['see_also'][index]
            if norm(link['target']) in valid[n]:
                decision.update(status='fixed' if link['target']!=x['current'] or n=='av-fr' and x['current'] in restored_words else 'confirmed',
                                resolution='existing_headword_or_inflected_form',after=link)
            elif isinstance(link.get('link_helper'),str) and norm(link['link_helper']) in valid[n]:
                before=old[n][x['line']-1]['see_also'][index]
                decision.update(status='fixed' if before!=link else 'confirmed',resolution='resolved_via_link_helper',after=link)
            else:
                decision.update(status='source_gap',resolution='target_absent_from_canonical_source',
                                source=r['source'],after=link,
                                question='Указать исходную статью/значение для цели ссылки; не подбирать перевод только по сходству написания.')
                assert x['current'] not in source_heads[n],x
        else:
            decision.update(status='fixed',resolution='french_text_corrected_against_source')
        evidence.append(decision)
    for n,entries in out.items():
        for line,e in enumerate(entries,1):assert not structural_errors(e),(n,line)
    return old,out,maps,deltas,evidence


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    manifest_path=BUNDLE/'manifest.json'
    if manifest_path.exists():
        m=json.loads(manifest_path.read_text())
        effective=dict(m['outputs'])
        following=ROOT/'changelog/2026-12-27-french-reference-targets/manifest.json'
        if following.exists():
            post=json.loads(following.read_text())
            assert all(effective[path]==h for path,h in post['inputs'].items())
            effective.update(post['outputs'])
        assert all(file_hash(ROOT/path)==h for path,h in effective.items())
        print('Already applied; hashes match. No changes.')
        return
    previous=json.loads((ROOT/'changelog/2026-12-27-french-cleanup/manifest.json').read_text())
    assert all(file_hash(ROOT/path)==h for path,h in previous['outputs'].items())
    old,out,maps,deltas,decisions=process()
    print('Decisions:',dict(Counter(d['status'] for d in decisions)))
    print('Changed/added articles:',len(deltas))
    preview=ROOT/'reports/2026-12-27-french-review-preview.jsonl'
    preview.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in deltas))
    if not args.apply:
        print('Dry run; field changes written to',preview.relative_to(ROOT))
        return
    BUNDLE.mkdir(parents=True,exist_ok=True)
    rendered={n:''.join(json.dumps(e,ensure_ascii=False)+'\n' for e in entries) for n,entries in out.items()}
    manifest={'version':1,'inputs':{f'data/{n}.jsonl':file_hash(ROOT/f'data/{n}.jsonl') for n in old},
              'outputs':{f'data/{n}.jsonl':hashlib.sha256(text.encode()).hexdigest() for n,text in rendered.items()},
              'counts':dict(Counter(d['status'] for d in decisions)),
              'added_av_fr_articles':14,'manual_translations':MANUAL_TRANSLATIONS,
              'memory_sha256':file_hash(ROOT.parent/'multilang.avar.me/memory/fr.jsonl')}
    for n,records in maps.items():
        (BUNDLE/f'{n}-provenance.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
    (BUNDLE/'changes.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in deltas))
    (BUNDLE/'decisions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in decisions))
    (BUNDLE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    for n,text in rendered.items():(ROOT/f'data/{n}.jsonl').write_text(text)
    QUEUE.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in decisions))


if __name__=='__main__':main()
