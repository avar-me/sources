#!/usr/bin/env python3
"""Read-only schema/origin audit for av-fr and fr-av; never calls a model.

python3 scripts/audit_french_dictionaries.py --output-prefix reports/YYYY-MM-DD-french-audit
The JSONL contains review candidates, not the tens of thousands of known
inherited metadata fields, whose counts are summarized separately.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import unicodedata as U

ROOT=Path(__file__).resolve().parents[1]
CYR=re.compile('[А-Яа-яЁёӀӏ]')
REF_FIELDS={'masdarfrom','masdarforceto','genitivefrom','pluralfor','participlefrom',
            'dativefrom','forceto','ergativefrom','deverbfrom','locativefrom','ablativefrom','pluralfrom'}
ARRAY_STR={'forms','spelling_forms','gender_forms','labels'}
ARRAY_OBJ={'senses','examples','see_also'}
STRING_FIELDS={'word','stem','text','comment','comment_lang','precomment','pos','form',
               'source','exclamation','target','kind','refwordnum','av','fr'}|REF_FIELDS
ENTRY_KEYS={'word','stem','stress','forms','spelling_forms','gender_forms','labels','pos','form',
            'senses','see_also','homonym','source','precomment','exclamation'}
SENSE_KEYS={'text','precomment','comment','comment_lang','forms','labels','examples','refwordnum','link_helper'}|REF_FIELDS
EXAMPLE_KEYS={'av','fr','labels','comment','comment_lang'}
LINK_KEYS={'target','kind','refwordnum','link_helper','comment','comment_lang'}
SOURCE_LABELS={'masculin','féminin','neutre','aspect perfectif','aspect imperfectif'}


def walk(o,path=''):
    if isinstance(o,dict):
        for k,v in o.items():
            p=path+'.'+k if path else k
            yield p,k,v
            yield from walk(v,p)
    elif isinstance(o,list):
        for i,v in enumerate(o):yield from walk(v,f'{path}[{i}]')


def structural_errors(entry):
    out=[]
    if not isinstance(entry,dict):return [('','entry_not_object')]
    if not isinstance(entry.get('word'),str) or not entry['word'].strip():out.append(('word','missing_word'))
    def visit(o,path,allowed):
        if not isinstance(o,dict):return
        for key,value in o.items():
            p=f'{path}.{key}' if path else key
            if key not in allowed:out.append((p,'unknown_field'))
            if key in STRING_FIELDS and not isinstance(value,str):out.append((p,'expected_string'))
            if key in {'stress','homonym'} and (type(value) is not int or value<1):out.append((p,'invalid_positive_integer'))
            if key in ARRAY_STR and (not isinstance(value,list) or not value or any(not isinstance(v,str) or not v.strip() for v in value)):out.append((p,'invalid_string_array'))
            if key in ARRAY_OBJ:
                if not isinstance(value,list) or not value or any(not isinstance(v,dict) for v in value):out.append((p,'invalid_object_array'));continue
                child={'senses':SENSE_KEYS,'examples':EXAMPLE_KEYS,'see_also':LINK_KEYS}[key]
                for i,v in enumerate(value):visit(v,f'{p}[{i}]',child)
            if isinstance(value,str) and not value.strip():out.append((p,'blank_string'))
        if re.search(r'examples\[\d+\]$',path):
            for k in ['av','fr']:
                if not isinstance(o.get(k),str) or not o[k].strip():out.append((path+'.'+k,'missing_example_side'))
        if 'comment_lang' in o and (o['comment_lang'] not in {'av','fr','ru'} or not o.get('comment')):out.append((path+'.comment_lang','invalid_comment_language'))
        if re.search(r'see_also\[\d+\]$',path):
            if not o.get('target'):out.append((path+'.target','missing_target'))
            if o.get('kind') not in {'see','from'}:out.append((path+'.kind','unexpected_link_kind'))
    visit(entry,'',ENTRY_KEYS)
    return out


def foreign_letters(text):
    return sorted({c for c in text if c.isalpha() and 'LATIN' not in U.name(c,'')})


def reference_resolution(link, headwords, aliases, forms):
    target=link['target'].casefold()
    if target in headwords:return 'headword'
    if target in aliases:return 'spelling_alias'
    if target in forms:return 'morphological_form'
    helper=link.get('link_helper')
    if isinstance(helper,str) and helper.casefold() in headwords|aliases|forms:
        return 'link_helper'
    return None


def language_candidates(entry,direction):
    """Cyrillic is valid in Avar fields and quoted comments: no blanket ban."""
    out=[]
    if direction=='fr-av' and foreign_letters(entry['word']):out.append(('word','non_latin_french_headword',entry['word']))
    for p,k,v in walk(entry):
        if not isinstance(v,str):continue
        if (k=='fr' or direction=='av-fr' and re.fullmatch(r'senses\[\d+\]\.text',p)) and foreign_letters(v):
            out.append((p,'non_latin_in_french_translation',v))
    return out


def signature(entry):
    return (tuple(entry.get('forms',[])),entry.get('stem'),entry.get('stress'),entry.get('homonym'))


def av_match(entry,candidates):
    if len(candidates)==1:return candidates[0]
    same=[c for c in candidates if c[1].get('forms')==entry.get('forms')]
    if len(same)==1:return same[0]
    candidates=same or candidates
    # Language-invariant anchors distinguish grammatical homographs even when
    # forms and the set of Avar examples are identical (or both empty).
    def grammar(d):
        return tuple(tuple((k,s[k]) for k in sorted(REF_FIELDS) if k in s)
                     for s in d.get('senses',[]))
    same=[c for c in candidates if grammar(c[1])==grammar(entry)]
    if len(same)==1:return same[0]
    candidates=same or candidates
    shape=lambda d:tuple(('text' in s,len(s.get('examples',[]))) for s in d.get('senses',[]))
    same=[c for c in candidates if shape(c[1])==shape(entry)]
    if len(same)==1:return same[0]
    candidates=same or candidates
    def av_examples(d):return tuple(e.get('av') for s in d.get('senses',[]) for e in s.get('examples',[]))
    same=[c for c in candidates if av_examples(c[1])==av_examples(entry)]
    if len(same)==1:return same[0]
    candidates=same or candidates
    same=[c for c in candidates if c[1].get('stress')==entry.get('stress')]
    return same[0] if len(same)==1 else None


def audit(root=ROOT):
    def read(name):return [json.loads(l) for l in (root/'data'/f'{name}.jsonl').read_text().splitlines()]
    ru=read('ru-av');av=read('av-ru');frav=read('fr-av');avfr=read('av-fr')
    ru_index=defaultdict(list)
    for line,e in enumerate(ru,1):ru_index[signature(e)].append((line,e))
    # Cleaned rows no longer carry Russian morphology. Use the frozen, hashed
    # provenance map; never infer origin from the French headword alone.
    provenance_path=root/'changelog/2026-12-27-french-review/fr-av-provenance.jsonl'
    if not provenance_path.exists():
        provenance_path=root/'changelog/2026-12-27-french-cleanup/fr-av-provenance.jsonl'
    provenance={}
    if provenance_path.exists():
        provenance={r['line']:r for r in map(json.loads,provenance_path.read_text().splitlines())}
    overlay=root/'changelog/2026-12-27-french-reference-targets/changes.jsonl'
    if overlay.exists():
        for r in map(json.loads,overlay.read_text().splitlines()):
            previous=provenance[r['line']]
            assert previous['id']==r['article_id'] and previous['after_sha256']==r['before_sha256']
            previous['after_sha256']=r['after_sha256']
    def article_hash(e):
        return hashlib.sha256(json.dumps(e,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    def ru_hits(line,e):
        r=provenance.get(line)
        if r and r['after_sha256']==article_hash(e):
            n=r['source']['line']
            if article_hash(ru[n-1])==r['source']['article_sha256']:return [(n,ru[n-1])]
        return ru_index[signature(e)]
    av_index=defaultdict(list)
    for line,e in enumerate(av,1):av_index[(e['word'],e.get('homonym'))].append((line,e))
    av_matches={line:av_match(e,av_index[(e['word'],e.get('homonym'))]) for line,e in enumerate(avfr,1)}
    reuse=Counter(h[0] for h in av_matches.values() if h)
    av_matches={line:(h if h and reuse[h[0]]==1 else None) for line,h in av_matches.items()}
    translated_by_ru=defaultdict(set)
    for line,e in enumerate(frav,1):
        hits=ru_hits(line,e)
        if len(hits)==1:translated_by_ru[hits[0][1]['word']].add(e['word'])
    summary={'inputs':{},'directions':{},'note':'Read-only. Cyrillic Avar fields/quotations are not Russian leaks. Structural checks use a legacy-compatible profile, not proof of correct translation.'};findings=[]
    for name in ['av-fr','fr-av','av-ru','ru-av']:
        p=root/'data'/f'{name}.jsonl';summary['inputs'][str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for direction,entries in [('av-fr',avfr),('fr-av',frav)]:
        counts=Counter();by_path=Counter();langs=Counter();word_counts=Counter(e['word'] for e in entries)
        targets={e['word'].casefold() for e in entries};aliases={w.casefold() for e in entries for w in e.get('spelling_forms',[])}
        forms={w.casefold() for e in entries for k in ('forms','gender_forms') for w in e.get(k,[])} if direction=='av-fr' else set()
        exacts=Counter();cleaned=Counter();matched_ru=set();matched_av=set();source_matches=Counter()
        def add(line,e,path,rule,value):findings.append({'file':f'data/{direction}.jsonl','line':line,'word':e['word'],'field':path,'rule':rule,'current':value})
        for line,e in enumerate(entries,1):
            exacts[json.dumps(e,ensure_ascii=False,sort_keys=True)]+=1
            cleaned[json.dumps({k:v for k,v in e.items() if k not in {'forms','stem','stress'}},ensure_ascii=False,sort_keys=True)]+=1
            for p,rule in structural_errors(e):counts['shape_errors']+=1;add(line,e,p,rule,None)
            for p,rule,value in language_candidates(e,direction):counts[rule]+=1;add(line,e,p,rule,value)
            for k in e:by_path[k]+=1
            if U.normalize('NFC',e['word'])!=e['word']:counts['headword_not_nfc']+=1;add(line,e,'word','headword_not_nfc',e['word'])
            if e['word']!=e['word'].strip():counts['headword_edge_whitespace']+=1;add(line,e,'word','headword_edge_whitespace',e['word'])
            if ';' in e['word']:counts['headword_semicolon']+=1
            if '(' in e['word'] or ')' in e['word']:counts['headword_parentheses']+=1
            if 'stress' in e:
                pos=e['stress']
                if not 1<=pos<=len(e['word']):counts['stress_out_of_range']+=1
                elif e['word'][pos-1].lower() not in 'аеёиоуыэюяaeiouyàâäéèêëîïôöùûüÿœæ':counts['stress_on_nonvowel']+=1
            for link in e.get('see_also',[]):
                counts['links']+=1
                resolution=reference_resolution(link,targets,aliases,forms)
                counts['reference_resolved_'+resolution if resolution else 'reference_unresolved']+=1
                if link['target'].casefold() not in targets:counts['link_target_not_exact_headword']+=1
                if link['target'].casefold() not in targets|aliases:counts['link_target_not_headword_or_spelling_alias']+=1
                if CYR.search(link['target']):counts['cyrillic_link_target']+=1
                if direction=='fr-av':
                    if link['target'].casefold() in targets:
                        counts['reference_already_french']+=1
                    else:
                        choices=translated_by_ru[link['target']]
                        counts['reference_rebind_unique' if len(choices)==1 else 'reference_rebind_missing' if not choices else 'reference_rebind_ambiguous']+=1
                if link.get('comment_lang')=='ru' and CYR.search(link.get('comment','')):counts['russian_tagged_reference_comment']+=1
            if direction=='fr-av':
                for key in ['forms','stem']:
                    value=e.get(key)
                    if value is not None and CYR.search(json.dumps(value,ensure_ascii=False)):counts['russian_'+key+'_entries']+=1
                for label in e.get('labels',[]):
                    if label in SOURCE_LABELS:counts['source_grammar_label_'+label]+=1
                if SOURCE_LABELS.intersection(e.get('labels',[])):counts['entries_with_source_gender_or_aspect']+=1
                hits=ru_hits(line,e);source_matches[len(hits)]+=1
                if len(hits)==1:matched_ru.add(hits[0][0])
                else:add(line,e,'','source_mapping_ambiguous',len(hits))
                for si,s in enumerate(e.get('senses',[])):
                    if s.get('comment_lang')=='ru':counts['translated_sense_comment_still_tagged_ru']+=1
                    for ei,x in enumerate(s.get('examples',[])):
                        labels=x.get('labels',[])
                        if any(CYR.search(v) for v in labels):counts['examples_with_russian_labels']+=1
                        counts['russian_example_label_values']+=sum(bool(CYR.search(v)) for v in labels)
            else:
                hit=av_matches[line];source_matches['matched' if hit else 'ambiguous_or_missing']+=1
                if hit:
                    matched_av.add(hit[0]);source=hit[1]
                    for key in ['stress','forms','stem','gender_forms','spelling_forms']:
                        if e.get(key)!=source.get(key):counts['source_av_field_drift_'+key]+=1;add(line,e,key,'avar_metadata_differs_from_current_source',{'current':e.get(key),'source':source.get(key),'source_line':hit[0]})
            for p,k,v in walk(e):
                if k=='comment_lang':langs[str(v)]+=1
        d={'entries':len(entries),'field_presence':dict(by_path),'counts':dict(counts),'comment_language_tags':dict(langs),
           'repeated_headword_extras':sum(n-1 for n in word_counts.values()),'exact_duplicate_extras':sum(n-1 for n in exacts.values()),
           'source_matches':dict(source_matches)}
        if direction=='fr-av':
            d['exact_duplicate_extras_after_removing_forms_stem_stress']=sum(n-1 for n in cleaned.values())
            d['unrepresented_ru_source_entries']=[{'line':i,'word':e['word']} for i,e in enumerate(ru,1) if i not in matched_ru]
        else:
            d['unrepresented_av_source_entries']=[{'line':i,'word':e['word']} for i,e in enumerate(av,1) if i not in matched_av]
            src=Counter((e['word'],e.get('homonym')) for e in av);published=Counter((e['word'],e.get('homonym')) for e in entries)
            d['source_headword_homonym_missing']=[{'word':w,'homonym':h,'count':n} for (w,h),n in (src-published).items()]
            d['published_headword_homonym_extra']=[{'word':w,'homonym':h,'count':n} for (w,h),n in (published-src).items()]
        summary['directions'][direction]=d
    for i,f in enumerate(findings,1):f['id']=f'FR-AUDIT-{i:05}'
    return summary,findings


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-prefix',required=True);args=p.parse_args();prefix=Path(args.output_prefix)
    if prefix.resolve().is_relative_to((ROOT/'data').resolve()):p.error('Report output cannot be inside data/')
    summary,findings=audit();prefix.parent.mkdir(parents=True,exist_ok=True)
    prefix.with_suffix('.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    prefix.with_suffix('.jsonl').write_text(''.join(json.dumps(f,ensure_ascii=False)+'\n' for f in findings))
    for name,d in summary['directions'].items():print(name,json.dumps({k:v for k,v in d.items() if k not in {'unrepresented_av_source_entries','field_presence'}},ensure_ascii=False))
    print('Review candidates:',len(findings))

if __name__=='__main__':main()
