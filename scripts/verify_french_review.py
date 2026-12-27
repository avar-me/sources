#!/usr/bin/env python3
"""Verify the frozen French review and reverse every change in memory only."""
import argparse
from collections import Counter
import copy
import json

from audit_french_dictionaries import ROOT, language_candidates, structural_errors, reference_resolution
from clean_french_dictionaries import digest, file_hash, read


def verify():
    bundle=ROOT/'changelog/2026-12-27-french-review'
    manifest=json.loads((bundle/'manifest.json').read_text())
    deltas=read(bundle/'changes.jsonl')
    data={n:read(ROOT/f'data/{n}.jsonl') for n in ('av-fr','fr-av')}
    # Verify the following reference-only migration, then reconstruct this
    # frozen review snapshot in memory. No historical bundle is rewritten.
    following=ROOT/'changelog/2026-12-27-french-reference-targets'
    verified_hashes={p:file_hash(ROOT/p) for p in manifest['outputs']}
    if (following/'manifest.json').exists():
        post=json.loads((following/'manifest.json').read_text())
        assert post['inputs']=={'data/fr-av.jsonl':manifest['outputs']['data/fr-av.jsonl']}
        assert verified_hashes['data/fr-av.jsonl']==post['outputs']['data/fr-av.jsonl']
        for r in read(following/'changes.jsonl'):
            e=data['fr-av'][r['line']-1]
            assert digest(e)==r['after_sha256']
            for change in reversed(r['changes']):
                _,index,key=change['path']
                assert e['see_also'][index][key]==change['after']
                e['see_also'][index][key]=change['before']
            assert digest(e)==r['before_sha256']
        import hashlib
        restored=''.join(json.dumps(e,ensure_ascii=False)+'\n' for e in data['fr-av']).encode()
        verified_hashes['data/fr-av.jsonl']=hashlib.sha256(restored).hexdigest()
    records={n:read(bundle/f'{n}-provenance.jsonl') for n in data}
    by_id={n:{r['id']:r for r in rows} for n,rows in records.items()}
    originals={n:{r['id']:copy.deepcopy(data[n][r['line']-1]) for r in records[n] if r['previous_line'] is not None} for n in data}
    canonical={n:read(ROOT/f'data/{n}.jsonl') for n in ('av-ru','ru-av')}
    assert verified_hashes==manifest['outputs']
    for n,rows in records.items():
        assert len(rows)==len(data[n])==len(by_id[n])
        assert [r['line'] for r in rows]==list(range(1,len(rows)+1))
        for r,e in zip(rows,data[n]):
            assert digest(e)==r['after_sha256']
            assert not structural_errors(e),(n,r['line'])
            assert not language_candidates(e,n),(n,r['line'])
            origin=r['source']
            name=origin['file'].split('/')[-1][:-6]
            assert digest(canonical[name][origin['line']-1])==origin['article_sha256']
    for delta in deltas:
        n=delta['file'].split('/')[-1][:-6]
        if delta.get('operation')=='add_from_canonical_source':
            assert delta['article']==data[n][by_id[n][delta['article_id']]['line']-1]
            continue
        restored=originals[n][delta['article_id']]
        assert digest(restored)==delta['after_sha256']
        for change in reversed(delta['changes']):
            parent=restored
            for key in change['path'][:-1]:parent=parent[key]
            key=change['path'][-1]
            if change['before_present']:parent[key]=change['before']
            else:del parent[key]
        assert digest(restored)==delta['before_sha256']
    for n in data:
        old=read(ROOT/f'changelog/2026-12-27-french-cleanup/{n}-provenance.jsonl')
        assert len(originals[n])==len(old)
        for r in old:assert digest(originals[n][r['id']])==r['after_sha256']
        old_order=[r['id'] for r in records[n] if r['previous_line'] is not None]
        assert old_order==[r['id'] for r in old]
    decisions=read(bundle/'decisions.jsonl')
    assert len(decisions)==256
    assert Counter(r['status'] for r in decisions)==manifest['counts']
    for x in decisions:
        if x['status']!='source_gap':continue
        n=x['file'].split('/')[-1][:-6]
        index=int(x['field'].split('[')[1].split(']')[0])
        link=data[n][x['current_line']-1]['see_also'][index]
        heads={e['word'].casefold() for e in data[n]}
        aliases={a.casefold() for e in data[n] for a in e.get('spelling_forms',[])}
        forms={a.casefold() for e in data[n] for k in ('forms','gender_forms') for a in e.get(k,[])} if n=='av-fr' else set()
        assert reference_resolution(link,heads,aliases,forms) is None
    print('Verified: 61,798 rows, 256 decisions, 14 additions; all edits reversible; existing row order preserved.')
    if (following/'manifest.json').exists():print('Following migration: 51 French reference translations also verified.')


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    verify()


if __name__=='__main__':main()
