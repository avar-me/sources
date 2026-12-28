#!/usr/bin/env python3
"""Read-only audit of adjacent repeated words / 2–6-token phrases in av-ru.

Numbers, reduplication, compound words and puns require contextual review.
No corrections are applied automatically.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
WORD_REPEAT=re.compile(r'(?<!\w)(?P<word>\w+)(?:\s+(?P=word))+(?!\w)',re.I)
TOKEN=r"\w+(?:[-']\w+)*"
PHRASES=[re.compile(r'(?<!\w)(?P<phrase>'+TOKEN+r'(?:\s+'+TOKEN+r'){'+str(n-1)+r'})\s+(?P=phrase)(?!\w)',re.I) for n in range(6,1,-1)]


def strings(value,path=''):
    if isinstance(value,dict):
        for key,child in value.items():yield from strings(child,f'{path}.{key}' if path else key)
    elif isinstance(value,list):
        for i,child in enumerate(value):yield from strings(child,f'{path}[{i}]')
    elif isinstance(value,str):yield path,value


def scan(entries):
    findings=[]
    for line,entry in enumerate(entries,1):
        for path,text in strings(entry):
            spans=[]
            for expression,kind in [(WORD_REPEAT,'word')]+[(r,'phrase') for r in PHRASES]:
                for match in expression.finditer(text):
                    if any(a<=match.start() and match.end()<=b for a,b in spans):continue
                    repeated=match.group(0)
                    actual='number' if all(t.isdecimal() for t in repeated.split()) else kind
                    findings.append({'id':f'AVRU-REPEAT-{len(findings)+1:03}',
                                     'line':line,'source':entry.get('source'),
                                     'word':entry['word'],'field':path,'kind':actual,
                                     'span':[match.start(),match.end()],
                                     'repeat':repeated,'current':text})
                    spans.append(match.span())
    return findings


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=ROOT/'data/av-ru.jsonl')
    parser.add_argument('--output-prefix',type=Path,required=True)
    args=parser.parse_args()
    entries=[json.loads(line) for line in args.input.read_text().splitlines() if line.strip()]
    findings=scan(entries)
    prefix=args.output_prefix;prefix.parent.mkdir(parents=True,exist_ok=True)
    if prefix.resolve().is_relative_to((ROOT/'data').resolve()):parser.error('Reports must be outside data/')
    summary={'input':str(args.input.relative_to(ROOT)) if args.input.is_relative_to(ROOT) else str(args.input),
             'sha256':hashlib.sha256(args.input.read_bytes()).hexdigest(),
             'entries':len(entries),'findings':len(findings),'kinds':dict(Counter(r['kind'] for r in findings)),
             'note':'Candidates only. Preserve puns, legitimate reduplication and number formatting.'}
    prefix.with_suffix('.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in findings))
    prefix.with_suffix('.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__':main()
