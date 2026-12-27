#!/usr/bin/env python3
"""Lossless normalization and reading of the draft av-ru learning appendix.

Import: python3 src/cefr_appendix.py import --input cefr --output data/av-ru.cefr
Check:  python3 src/cefr_appendix.py validate
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('level','groups','register','frequency','concreteness',
          'culture_specific','gloss_ru','gloss_en')
TABLES = ('entries','profiles','profile_groups','metadata','changes','questions','source_patches')
DATASET_README = """# Черновая CEFR-разметка — приложение к av-ru

Это отдельный слой разметки, не второй словарь. Словарные статьи хранятся
только в `data/av-ru.jsonl`; `entries.jsonl` связывает их с неизменяемыми
профилями разметки и метаданных. Темы вынесены в упорядоченную связь
`profile_groups.jsonl`, определения тем — в `taxonomy.json`.

`changes.jsonl` объединяет общий журнал и аудит отдельных статей без
повторения событий. `questions.jsonl` ссылается на данные вместо их копий;
исторические несовпадающие определения сохранены. `source_patches.jsonl`
позволяет восстановить пять исходных статей до новых комментариев.

Разметка LLM не проверена носителем. Уровни и правила наследования сохранены
как получены; confidence не является оценкой подтверждённой надёжности.
Описание метода поставщика без изменений: `PIPELINE.md`.

Схема и использование: `schemas/av-ru.cefr.md` в репозитории sources.
Проверка: `python3 src/cefr_appendix.py validate`.
"""


def read(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def dump(value):
    return json.dumps(value, ensure_ascii=False)


def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def article_keys(entries):
    seen=Counter()
    for e in entries:
        group=(e['word'],e.get('homonym',0))
        yield f'{group[0]}#{group[1]}#{seen[group]}'
        seen[group]+=1


def source_patch(current, annotated, path=()):
    if current==annotated:return []
    if isinstance(current,dict) and isinstance(annotated,dict):
        changes=[]
        for key in dict.fromkeys([*current,*annotated]):
            if key in current and key in annotated:
                changes.extend(source_patch(current[key],annotated[key],(*path,key)))
            elif key in annotated:
                changes.append({'path':list((*path,key)),'present':True,'value':annotated[key]})
            else:
                changes.append({'path':list((*path,key)),'present':False})
        return changes
    if isinstance(current,list) and isinstance(annotated,list) and len(current)==len(annotated):
        return [c for i,(a,b) in enumerate(zip(current,annotated)) for c in source_patch(a,b,(*path,i))]
    return [{'path':list(path),'present':True,'value':annotated}]


def apply_source_patch(entry, changes):
    result=copy.deepcopy(entry)
    for change in changes:
        parent=result
        for key in change['path'][:-1]:parent=parent[key]
        key=change['path'][-1]
        if change['present']:parent[key]=copy.deepcopy(change['value'])
        else:del parent[key]
    return result


def validate_profile(profile,taxonomy):
    if set(profile)!=set(FIELDS):raise ValueError('Incomplete CEFR profile')
    for field,options in [('level','levels'),('register','registers'),('frequency','frequency'),('concreteness','concreteness')]:
        if profile[field] not in taxonomy[options]:raise ValueError((field,profile[field]))
    groups=profile['groups']
    if not isinstance(groups,list) or not 1<=len(groups)<=taxonomy['max_groups'] or len(set(groups))!=len(groups):
        raise ValueError(('groups',groups))
    if any(g not in taxonomy['groups'] for g in groups):raise ValueError(('unknown group',groups))
    if type(profile['culture_specific']) is not bool:raise ValueError('culture_specific must be boolean')
    for field in ('gloss_ru','gloss_en'):
        if not isinstance(profile[field],str) or not profile[field].strip():raise ValueError(field)


def normalize(enriched, canonical, questions, final_log, taxonomy):
    """Pure transformation; no estimates, levels, inheritance or flags changed."""
    canonical_by_key=dict(zip(article_keys(canonical),canonical))
    original_by_key=dict(zip(article_keys(enriched),enriched))
    dictionary_fields=set().union(*(set(e)-set(FIELDS)-{'enrich_meta'} for e in enriched))
    if canonical_by_key.keys()!=original_by_key.keys():raise ValueError('Dictionary article identities differ; align first')
    tables={name:[] for name in TABLES}
    profiles={};metadata={};events={};word_counts=Counter(e['word'] for e in enriched)
    ambiguity=0
    def intern(store,value,prefix):
        identity=prefix+digest(value)[:24]
        if identity in store and store[identity]!=value:raise ValueError('Hash collision')
        store[identity]=copy.deepcopy(value)
        return identity
    for key,e in original_by_key.items():
        base={k:v for k,v in e.items() if k not in (*FIELDS,'enrich_meta')}
        current=canonical_by_key[key]
        original_meta=copy.deepcopy(e['enrich_meta'])
        curations=original_meta.pop('curation',None)
        if curations==[]:raise ValueError('Unexpected empty curation array')
        meta_id=intern(metadata,original_meta,'m-')
        binding={'article_key':key,'source_sha256':digest(current),'metadata_id':meta_id}
        if 'level' in e:
            profile={k:e[k] for k in FIELDS}
            validate_profile(profile,taxonomy)
            binding['profile_id']=intern(profiles,profile,'p-')
        elif any(k in e for k in FIELDS):raise ValueError(('Partial annotation',key))
        if original_meta.get('status')=='unresolved' and 'profile_id' in binding:raise ValueError(key)
        if 'inherited_from' in original_meta and word_counts[original_meta['inherited_from']]>1:ambiguity+=1
        if base!=current:
            tables['source_patches'].append({'article_key':key,'source_sha256':digest(current),
                'annotated_sha256':digest(base),'changes':source_patch(current,base)})
        tables['entries'].append(binding)
        for position,event in enumerate(curations or []):
            value={'article_key':key,**event}
            identity='c-'+digest(value)[:24]
            if identity in events:raise ValueError('Duplicate curation event')
            events[identity]={'id':identity,**copy.deepcopy(value),'curation_position':position}
    for position,event in enumerate(final_log):
        key=event['key']
        if event['word']!=original_by_key[key]['word']:raise ValueError('Wrong log article')
        value={'article_key':key,**{k:v for k,v in event.items() if k not in ('key','word')}}
        identity='c-'+digest(value)[:24]
        record=events.setdefault(identity,{'id':identity,**copy.deepcopy(value)})
        if 'log_position' in record:raise ValueError('Duplicate log event')
        record['log_position']=position
    for event in events.values():
        event['outcome']='rejected' if event['why'].startswith('REJECTED:') else 'applied' if 'log_position' in event else 'recorded'
    for q in questions:
        row=copy.deepcopy(q);entry=original_by_key[row['article_key']]
        if row.pop('word')!=entry['word']:raise ValueError('Wrong question article')
        context=row['context']
        expected=[s['text'] for s in entry.get('senses',[]) if 'text' in s]
        if context.get('definition')==expected:
            del context['definition'];context['definition_from_entry']=True
        final=context.pop('final')
        if final!={k:entry.get(k) for k in final}:raise ValueError('Question differs from final annotation')
        context['final_fields']=list(final)
        evidence=context.get('evidence',{})
        copied=[k for k,v in evidence.items() if k in dictionary_fields and v==entry.get(k)]
        if copied:
            context['evidence_from_entry']=copied
            for k in copied:del evidence[k]
        for report in row['reports']:
            if report.get('reason')==row['reason']:del report['reason']
        tables['questions'].append(row)
    for identity,profile in profiles.items():
        tables['profiles'].append({'id':identity,**{k:v for k,v in profile.items() if k!='groups'}})
        for position,group in enumerate(profile['groups'],1):
            tables['profile_groups'].append({'profile_id':identity,'group_id':group,'position':position})
    tables['metadata']=[{'id':identity,**value} for identity,value in metadata.items()]
    tables['changes']=list(events.values())
    counts={k:len(v) for k,v in tables.items()}
    counts.update(annotated=sum('profile_id' in e for e in tables['entries']),
                  unresolved=sum('profile_id' not in e for e in tables['entries']),
                  ambiguous_inherited_words=ambiguity,
                  changes_missing_from_final_log=sum('log_position' not in e for e in tables['changes']),
                  applied_changes=sum(e['outcome']=='applied' for e in tables['changes']),
                  rejected_proposals=sum(e['outcome']=='rejected' for e in tables['changes']))
    return tables,counts


class Dataset:
    def __init__(self, directory):
        self.directory=Path(directory)
        self.manifest=json.loads((self.directory/'manifest.json').read_text())
        self.taxonomy=json.loads((self.directory/'taxonomy.json').read_text())
        for name,expected in self.manifest['files'].items():
            if sha(self.directory/name)!=expected:raise ValueError(f'CEFR checksum mismatch: {name}')
        self.tables={name:read(self.directory/f'{name}.jsonl') for name in TABLES}
        self.entries={e['article_key']:e for e in self.tables['entries']}
        if len(self.entries)!=len(self.tables['entries']):raise ValueError('Duplicate article key')
        self.profiles={e['id']:{k:v for k,v in e.items() if k!='id'} for e in self.tables['profiles']}
        self.metadata={e['id']:{k:v for k,v in e.items() if k!='id'} for e in self.tables['metadata']}
        groups=defaultdict(list)
        for row in self.tables['profile_groups']:
            if row['profile_id'] not in self.profiles:raise ValueError('Unknown profile group owner')
            groups[row['profile_id']].append((row['position'],row['group_id']))
        for identity,profile in self.profiles.items():
            ranked=sorted(groups[identity])
            if [n for n,_ in ranked]!=list(range(1,len(ranked)+1)):raise ValueError('Invalid group ordering')
            profile['groups']=[g for _,g in ranked]
            validate_profile(profile,self.taxonomy)
            if identity!='p-'+digest(profile)[:24]:raise ValueError('Invalid profile ID')
        for identity,meta in self.metadata.items():
            if identity!='m-'+digest(meta)[:24]:raise ValueError('Invalid metadata ID')
        for row in self.entries.values():
            if row['metadata_id'] not in self.metadata:raise ValueError('Unknown metadata')
            if 'profile_id' in row and row['profile_id'] not in self.profiles:raise ValueError('Unknown profile')
        for table in ('changes','questions','source_patches'):
            if any(r['article_key'] not in self.entries for r in self.tables[table]):raise ValueError('Unknown article reference')

    def profile(self,binding):
        return self.profiles.get(binding.get('profile_id'),{})

    def reconstruct(self,canonical):
        """Reconstruct all three imported JSONL files, including historical state."""
        base=dict(zip(article_keys(canonical),canonical))
        patches={r['article_key']:r for r in self.tables['source_patches']}
        curations=defaultdict(list)
        for event in self.tables['changes']:
            if 'curation_position' in event:
                curations[event['article_key']].append((event['curation_position'],
                    {k:v for k,v in event.items() if k not in ('id','article_key','curation_position','log_position','outcome')}))
        enriched=[]
        for key,binding in self.entries.items():
            current=base[key]
            if digest(current)!=binding['source_sha256']:raise ValueError('Source changed; use the recorded dictionary version for reconstruction')
            e=apply_source_patch(current,patches[key]['changes']) if key in patches else copy.deepcopy(current)
            for field in FIELDS:
                if field in self.profile(binding):e[field]=copy.deepcopy(self.profile(binding)[field])
            meta=copy.deepcopy(self.metadata[binding['metadata_id']])
            if key in curations:meta['curation']=[event for _,event in sorted(curations[key])]
            e['enrich_meta']=meta;enriched.append(e)
        by_key=dict(zip(article_keys(enriched),enriched))
        questions=[]
        for q in self.tables['questions']:
            row=copy.deepcopy(q);e=by_key[row['article_key']];row['word']=e['word'];ctx=row['context']
            if ctx.pop('definition_from_entry',False):ctx['definition']=[s['text'] for s in e.get('senses',[]) if 'text' in s]
            ctx['final']={k:e.get(k) for k in ctx.pop('final_fields')}
            for field in ctx.pop('evidence_from_entry',[]):ctx['evidence'][field]=copy.deepcopy(e.get(field))
            for report in row['reports']:report.setdefault('reason',row['reason'])
            questions.append(row)
        log=[]
        for e in sorted((e for e in self.tables['changes'] if 'log_position' in e),key=lambda e:e['log_position']):
            log.append({'key':e['article_key'],'word':by_key[e['article_key']]['word'],
                        **{k:v for k,v in e.items() if k not in ('id','article_key','curation_position','log_position','outcome')}})
        return enriched,questions,log

    def bind(self,canonical):
        """Match exact article content, including after homograph reordering.

        Changed or missing articles are unbound rather than silently reattached
        by occurrence rank. Publication of the main dictionary still works.
        """
        keys=list(article_keys(canonical));by_key=dict(zip(keys,canonical));hashes=defaultdict(list)
        for key,e in by_key.items():hashes[digest(e)].append(key)
        matches={};unbound=[]
        for key,row in self.entries.items():
            expected=row['source_sha256']
            if key in by_key and digest(by_key[key])==expected:target=key
            elif len(hashes[expected])==1:target=hashes[expected][0]
            else:unbound.append(key);continue
            matches[key]=(target,by_key[target])
        return matches,unbound


def import_dataset(input_dir,output,source):
    enriched=read(input_dir/'av-ru.enriched.final.jsonl');canonical=read(source)
    questions=read(input_dir/'cefr-questions.jsonl');log=read(input_dir/'final-changes.jsonl')
    taxonomy=json.loads((input_dir/'taxonomy.json').read_text())
    tables,counts=normalize(enriched,canonical,questions,log,taxonomy)
    output.mkdir(parents=True,exist_ok=True)
    if (output/'manifest.json').exists():raise ValueError('Output already contains a dataset; do not overwrite curated data')
    for name,rows in tables.items():(output/f'{name}.jsonl').write_text(''.join(dump(r)+'\n' for r in rows),encoding='utf-8')
    (output/'taxonomy.json').write_text(json.dumps(taxonomy,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (output/'README.md').write_text(DATASET_README,encoding='utf-8')
    (output/'PIPELINE.md').write_text((input_dir/'README.md').read_text(),encoding='utf-8')
    manifest={'version':1,'id':'av-ru.cefr','status':'draft','source':'av-ru','annotation_source_date':'2026-12-22',
              'source_path':'data/av-ru.jsonl','source_sha256':sha(source),
              'inputs':{p.name:sha(p) for p in sorted(input_dir.iterdir()) if p.is_file()},
              'counts':counts,'files':{p.name:sha(p) for p in sorted(output.iterdir()) if p.is_file()},
              'identity':'article_key + source_sha256; shared profiles are immutable value records, not inferred lemma links'}
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    dataset=Dataset(output)
    restored=dataset.reconstruct(canonical)
    if restored!=(enriched,questions,log):raise ValueError('Lossless round-trip failed')
    if dataset.bind(canonical)[1]:raise ValueError('Unbound imported annotations')
    print(json.dumps(counts,ensure_ascii=False,indent=2))
    print('Round-trip verified for every enriched article, question and original change-log event.')


def appendix_files(root,appendix):
    """Published files, relative to the repository, including the manifest."""
    manifest_path=Path(appendix['data_path'])
    manifest=json.loads((root/manifest_path).read_text())
    files=[manifest_path]
    for name in manifest['files']:
        if Path(name).name!=name:raise ValueError('Appendix file must be a filename')
        files.append(manifest_path.parent/name)
    return [str(p) for p in files]


def build_appendix(parent,appendix,entry_links,root,docs):
    """Materialize navigation only; dictionary text is never copied into data."""
    import build_site
    dataset=Dataset(root/Path(appendix['data_path']).parent)
    canonical=read(root/parent['data_path'])
    matches,unbound=dataset.bind(canonical)
    destination=docs/appendix['site_path'];destination.mkdir(parents=True,exist_ok=True)
    relative='../'*len(Path(appendix['site_path']).parts)
    esc=build_site.esc
    buckets=defaultdict(list)
    source_counts=Counter()
    for key,binding in dataset.entries.items():
        if key not in matches:continue
        actual_key,entry=matches[key]
        if actual_key not in entry_links:raise ValueError('Dictionary navigation is missing an article')
        profile=dataset.profile(binding)
        metadata=dataset.metadata[binding['metadata_id']]
        item=(entry['word'],entry_links[actual_key],profile,metadata)
        source_counts[metadata['source']]+=1
        if profile:
            if metadata['source']=='inherited':source_counts['inherited_assigned']+=1
            buckets['level-'+profile['level']].append(item)
            for group in profile['groups']:buckets['group-'+group].append(item)
        else:buckets['unresolved'].append(item)
    intro="Слова аварского языка по уровням и темам — приложение к аварско-русскому словарю."
    asset_versions={name:sha(root/'src/templates'/name)[:12] for name in ('styles.css','app.js')
                    if (root/'src/templates'/name).exists()}
    def count(value):return f'{value:,}'.replace(',', '\u202f')
    def document(title,body,overview=False):
        heading='Уровни и темы' if overview else title[:1].upper()+title[1:]
        head=build_site.page_head(title+' — av-ru',intro,asset_prefix=relative)
        for name,version in asset_versions.items():
            head=head.replace(f'{relative}{name}"',f'{relative}{name}?v={version}"')
        return (head+
                f'<div class="cefr-layout"><header class="cefr-header">'
                f'<nav class="cefr-breadcrumb" aria-label="Хлебные крошки">'
                f'<a href="{relative}{esc(parent["site_path"])}">Аварско-русский словарь</a>'
                f'<span aria-hidden="true">/</span><a href="index.html">CEFR</a></nav>'
                f'<div class="cefr-title-row"><h1>{esc(heading)}</h1><span class="cefr-draft">Черновик</span></div>'
                f'<p class="cefr-intro">{esc(intro) if overview else "Словарные статьи и краткие значения. Нажмите на слово, чтобы открыть полную статью."}</p>'
                f'<p class="cefr-notice">Разметка предложена LLM и не проверена носителем.</p></header>'
                f'<main class="cefr-main">{body}</main></div>'+build_site.footer_html())
    def level_cards(current=None):
        return '<nav class="cefr-levels" aria-label="Уровни CEFR">'+''.join(
            f'<a class="cefr-level{(" is-current" if level==current else "")}" href="level-{level}.html"'
            + (' aria-current="page"' if level==current else '')+
            f'><span class="cefr-level-code">{level}</span>'
            f'<span class="cefr-level-count">{count(len(buckets["level-"+level]))} статей</span>'
            f'<span class="cefr-card-arrow" aria-hidden="true">↗</span></a>'
            for level in dataset.taxonomy['levels'])+'</nav>'
    topics=''.join(
        f'<a class="cefr-topic" href="group-{esc(key)}.html" data-cefr-topic="{esc(group["ru"])}">'
        f'<span class="cefr-topic-name">{esc(group["ru"][:1].upper()+group["ru"][1:])}</span>'
        f'<span class="cefr-topic-count">{count(len(buckets["group-"+key]))}</span></a>'
        for key,group in dataset.taxonomy['groups'].items())
    file_titles={'manifest.json':'Описание пакета','entries.jsonl':'Привязки к статьям',
                 'profiles.jsonl':'Профили разметки','profile_groups.jsonl':'Связи с темами',
                 'taxonomy.json':'Справочник тем','metadata.jsonl':'Метаданные',
                 'changes.jsonl':'Журнал изменений','questions.jsonl':'Вопросы для проверки',
                 'source_patches.jsonl':'История исходных статей','README.md':'Описание формата',
                 'PIPELINE.md':'Методика разметки'}
    downloads='<div class="cefr-downloads">'+''.join(
        f'<a href="{relative}{esc(path)}" download><span>{esc(file_titles.get(Path(path).name,Path(path).name))}</span>'
        f'<span class="cefr-file-type">{esc(Path(path).suffix[1:].upper())}</span></a>'
        for path in appendix_files(root,appendix))+'</div>'
    body=(f'<section class="cefr-section" aria-labelledby="cefr-level-heading">'
          f'<div class="cefr-section-heading"><h2 id="cefr-level-heading">По уровню</h2>'
          f'<span>{count(dataset.manifest["counts"]["annotated"])} статей с разметкой</span></div>'
          f'{level_cards()}</section>'
          f'<section class="cefr-section" aria-labelledby="cefr-topic-heading">'
          f'<div class="cefr-topic-toolbar"><div class="cefr-section-heading">'
          f'<h2 id="cefr-topic-heading">По теме</h2><span data-cefr-topic-count>{len(dataset.taxonomy["groups"])} тем</span></div>'
          f'<label class="cefr-search"><span class="cefr-sr-only">Найти тему</span>'
          f'<input type="search" placeholder="Найти тему…" aria-controls="cefr-topic-grid" data-cefr-topic-search></label></div>'
          f'<div class="cefr-topics" id="cefr-topic-grid" data-cefr-topics>{topics}</div>'
          f'<p class="cefr-empty" data-cefr-empty hidden>Таких тем нет. Попробуйте другое название.</p>'
          f'<p class="cefr-sr-only" role="status" aria-live="polite" data-cefr-search-status></p></section>'
          f'<section class="cefr-resources" aria-label="Об этом приложении">'
          f'<details class="cefr-details"><summary>О разметке <span>Статус и методика</span></summary>'
          f'<div class="cefr-details-body"><p>Это экспериментальная классификация слов для изучающих аварский, '
          f'а не подтверждённая оценка владения языком. Дата исходной разметки: '
          f'{esc(dataset.manifest["annotation_source_date"])}.</p>'
          f'<p>{count(source_counts["llm"])} статей размечены моделью, '
          f'{count(source_counts["inherited_assigned"])} получили метки от связанных слов. '
          f'<a href="unresolved.html">Без разметки — {count(dataset.manifest["counts"]["unresolved"])} статей</a>. '
          f'Сохранено {count(len(dataset.tables["questions"]))} вопросов для дальнейшей проверки.</p>'
          + (f'<p>{count(len(unbound))} записей требуют повторной привязки после изменения словаря.</p>' if unbound else '')+
          f'</div></details><details class="cefr-details"><summary>Скачать данные <span>JSONL, JSON и описание</span></summary>'
          f'<div class="cefr-details-body">{downloads}</div></details></section>')
    (destination/'index.html').write_text(document(appendix['title'],body,overview=True),encoding='utf-8')
    page_count=1
    titles={'level-'+level:level for level in dataset.taxonomy['levels']}
    titles.update({'group-'+key:group['ru'] for key,group in dataset.taxonomy['groups'].items()})
    titles['unresolved']='Без разметки'
    sort_key=build_site.make_sort_key(build_site.make_rank(build_site.AVAR_ALPHABET),build_site.make_tokenizer('av'))
    for name,title in titles.items():
        entries=sorted(buckets[name],key=lambda row:sort_key(row[0]))
        chunks=[entries[i:i+build_site.PAGE_SIZE] for i in range(0,len(entries),build_site.PAGE_SIZE)] or [[]]
        for number,chunk in enumerate(chunks):
            def filename(n):return name+('' if n==0 else '-'+str(n+1))+'.html'
            pager=(f'<nav class="cefr-pager" aria-label="Страницы"><span>{count(len(entries))} статей</span><div>'+
                   ''.join(f'<a href="{filename(i)}"'+(' aria-current="page"' if i==number else '')+
                           f'>{i+1}</a>' for i in range(len(chunks)))+'</div></nav>')
            table='<div class="cefr-word-table-wrap"><table class="cefr-word-table"><thead><tr><th>Аварское слово</th><th>Краткое значение</th><th>Уровень</th></tr></thead><tbody>'
            for word,url,profile,metadata in chunk:
                table+=(f'<tr><th scope="row"><a href="{relative}{esc(url)}">{esc(word)}</a></th>'
                        f'<td>{esc(profile.get("gloss_ru","—"))}</td>'
                        f'<td><span class="cefr-level-tag">{esc(profile.get("level","—"))}</span></td></tr>')
            table+='</tbody></table></div>'
            content=level_cards(title if name.startswith('level-') else None)+pager+table
            if len(chunks)>1:content+=pager
            (destination/filename(number)).write_text(document(title,content),encoding='utf-8')
            page_count+=1
    return {'entry_count':len(dataset.entries),'bound_count':len(matches),'unbound_count':len(unbound),
            'page_count':page_count,'status':'draft'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    imp=commands.add_parser('import')
    imp.add_argument('--input',type=Path,required=True);imp.add_argument('--output',type=Path,required=True)
    imp.add_argument('--source',type=Path,default=ROOT/'data/av-ru.jsonl')
    check=commands.add_parser('validate');check.add_argument('--dataset',type=Path,default=ROOT/'data/av-ru.cefr')
    export=commands.add_parser('export')
    export.add_argument('--dataset',type=Path,default=ROOT/'data/av-ru.cefr')
    export.add_argument('--source',type=Path,default=ROOT/'data/av-ru.jsonl')
    export.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='import':import_dataset(args.input,args.output,args.source)
    elif args.command=='validate':
        dataset=Dataset(args.dataset);matches,unbound=dataset.bind(read(ROOT/dataset.manifest['source_path']))
        print(f'{len(dataset.entries)} annotations; {len(matches)} bound; {len(unbound)} source articles changed or missing')
        if unbound:raise SystemExit(1)
    else:
        dataset=Dataset(args.dataset)
        enriched,questions,log=dataset.reconstruct(read(args.source))
        args.output.mkdir(parents=True,exist_ok=True)
        names=('av-ru.enriched.final','cefr-questions','final-changes')
        if any((args.output/(name+'.jsonl')).exists() for name in names):raise ValueError('Export files already exist')
        for name,rows in zip(names,(enriched,questions,log)):
            (args.output/(name+'.jsonl')).write_text(''.join(dump(row)+'\n' for row in rows),encoding='utf-8')
        (args.output/'taxonomy.json').write_text((args.dataset/'taxonomy.json').read_text(),encoding='utf-8')
        (args.output/'README.md').write_text((args.dataset/'PIPELINE.md').read_text(),encoding='utf-8')
        print('Original JSON values exported; whitespace and object key order may differ.')


if __name__=='__main__':main()
