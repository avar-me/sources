import copy
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import cefr_appendix as cefr
import build_site


class CEFRAppendixTests(unittest.TestCase):
    def fixture(self,root):
        taxonomy={'levels':['A1','A2'],'registers':['neutral'],'frequency':['common'],
                  'concreteness':['concrete'],'max_groups':3,'groups':{'home':{'ru':'Дом','hint':'home'}}}
        profile={'level':'A1','groups':['home'],'register':'neutral','frequency':'common',
                 'concreteness':'concrete','culture_specific':False,'gloss_ru':'дом','gloss_en':'house'}
        base=[{'word':'а','senses':[{'text':'дом','comment':'новое пояснение'}]},
              {'word':'а','homonym':2,'senses':[{'text':'жилище'}]}, {'word':'б','forms':['б']}]
        original=copy.deepcopy(base);del original[0]['senses'][0]['comment']
        originals=[]
        for e in original[:2]:
            originals.append({**e,**copy.deepcopy(profile),'enrich_meta':{'pv':'1','status':'ok','source':'llm','confidence':'high',
                'curation':[{'field':'level','from':'A2','to':'A1','why':'test'}]}})
        originals.append({**original[2],'enrich_meta':{'pv':'1','source':'inherited','status':'unresolved'}})
        originals[1]['enrich_meta']['curation']=[{'field':'gloss','from':'дом','to':'камень','why':'REJECTED: kept old'}]
        q={'id':'q1','article_key':'а#0#0','word':'а','reason':'проверить','reports':[{'reason':'проверить','stage':'test'}],
           'context':{'definition':['дом'],'final':{'level':'A1','groups':['home']},'evidence':{'forms':None,'blind':{'level':'A2'}}}}
        q2=copy.deepcopy(q);q2['id']='q2';q2['context']['definition']=['исторический контекст']
        log=[{'key':'а#0#0','word':'а','field':'level','from':'A2','to':'A1','why':'test'}]
        incoming=root/'input';incoming.mkdir();(root/'data').mkdir()
        source=root/'data/av-ru.jsonl'
        source.write_text(''.join(cefr.dump(e)+'\n' for e in base))
        for name,rows in [('av-ru.enriched.final',originals),('cefr-questions',[q,q2]),('final-changes',log)]:
            (incoming/(name+'.jsonl')).write_text(''.join(cefr.dump(e)+'\n' for e in rows))
        (incoming/'taxonomy.json').write_text(cefr.dump(taxonomy));(incoming/'README.md').write_text('Метод поставщика')
        output=root/'data/av-ru.cefr'
        with redirect_stdout(io.StringIO()):cefr.import_dataset(incoming,output,source)
        return base,originals,[q,q2],log,output

    def test_lossless_deduplication_and_missing_audit_event(self):
        with tempfile.TemporaryDirectory() as temp:
            base,original,questions,log,folder=self.fixture(Path(temp))
            ds=cefr.Dataset(folder)
            self.assertEqual(ds.reconstruct(base),(original,questions,log))
            self.assertEqual(len(ds.profiles),1)
            self.assertEqual(len(ds.metadata),2)
            self.assertEqual(len(ds.tables['changes']),2)
            self.assertEqual({e['outcome'] for e in ds.tables['changes']},{'applied','rejected'})
            self.assertEqual(ds.manifest['counts']['changes_missing_from_final_log'],1)
            self.assertEqual(len(ds.tables['source_patches']),1)
            self.assertNotIn('senses',ds.tables['entries'][0])
            self.assertNotIn('groups',ds.tables['profiles'][0])
            self.assertNotIn('curation',ds.tables['metadata'][0])
            self.assertIn('profile_id',ds.tables['entries'][0])
            self.assertNotIn('profile_id',ds.tables['entries'][2])

    def test_homograph_reordering_and_changed_source_never_silently_reattach(self):
        with tempfile.TemporaryDirectory() as temp:
            base,_,_,_,folder=self.fixture(Path(temp));ds=cefr.Dataset(folder)
            # Use same homonym marker, so occurrence ranks actually change.
            current=[{'word':'а','senses':[{'text':'one'}]},{'word':'а','senses':[{'text':'two'}]}]
            ds.entries={k:{'source_sha256':cefr.digest(e)} for k,e in zip(cefr.article_keys(current),current)}
            matches,missing=ds.bind(list(reversed(current)))
            self.assertFalse(missing)
            self.assertEqual(matches['а#0#0'][0],'а#0#1')
            changed=copy.deepcopy(current);changed[0]['senses'][0]['text']='different'
            matches,missing=ds.bind(changed)
            self.assertEqual(missing,['а#0#0'])
            self.assertNotIn('а#0#0',matches)

    def test_site_links_to_real_homograph_anchors_and_paginates(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);base,_,_,_,folder=self.fixture(root)
            docs=root/'site';docs.mkdir()
            source={'id':'av-ru','title':'Словарь','subtitle':'av → ru','description':'тест','format':'jsonl',
                    'data_path':'data/av-ru.jsonl','site_path':'av-ru/','language_from':'av',
                    'appendices':[{'id':'cefr','title':'CEFR (черновик)','site_path':'av-ru/cefr/',
                                   'data_path':'data/av-ru.cefr/manifest.json'}]}
            with patch.object(build_site,'ROOT',root),patch.object(build_site,'DOCS',docs),patch.object(build_site,'PAGE_SIZE',1):
                stats=build_site.build_dictionary(source);links=stats.pop('_entry_links')
                result=cefr.build_appendix(source,source['appendices'][0],links,root,docs)
            self.assertEqual(result['bound_count'],3)
            self.assertNotEqual(links['а#0#0'],links['а#2#0'])
            self.assertTrue((docs/'av-ru/cefr/level-A1-2.html').exists())
            for url in links.values():
                from urllib.parse import unquote
                path,anchor=unquote(url).split('#')
                self.assertIn(f'id="{anchor}"',(docs/path).read_text())
            overview=(docs/'av-ru/cefr/index.html').read_text()
            self.assertIn('не проверена носителем',overview)
            self.assertIn('entries.jsonl',overview)
            self.assertNotIn('confidence',overview)
            self.assertIn('av-ru/cefr/',(docs/'av-ru/index.html').read_text())

    def test_corrupt_tables_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            *_,folder=self.fixture(Path(temp))
            (folder/'profiles.jsonl').write_text('{}\n')
            with self.assertRaisesRegex(ValueError,'checksum'):cefr.Dataset(folder)

    def test_complete_build_publishes_appendix_downloads_and_checksums(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);*_,folder=self.fixture(root)
            source={'id':'av-ru','title':'Словарь','subtitle':'av → ru','description':'тест','format':'jsonl',
                    'data_path':'data/av-ru.jsonl','site_path':'av-ru/','language_from':'av',
                    'appendices':[{'id':'cefr','title':'CEFR (черновик)','site_path':'av-ru/cefr/',
                                   'data_path':'data/av-ru.cefr/manifest.json'}]}
            catalog=json.loads((cefr.ROOT/'sources.json').read_text());catalog['sources']=[source]
            (root/'sources.json').write_text(cefr.dump(catalog))
            (root/'dictionary-build.json').write_text('{"dictionaries": []}')
            docs=root/'site'
            with patch.object(build_site,'ROOT',root),patch.object(build_site,'CATALOG',root/'sources.json'),patch.object(build_site,'DOCS',docs),redirect_stdout(io.StringIO()):
                build_site.build()
            for name in cefr.appendix_files(root,source['appendices'][0]):
                self.assertEqual((docs/name).read_bytes(),(root/name).read_bytes())
                self.assertTrue((docs/(name+'.sha256')).exists())
            sums=(docs/'SHA256SUMS').read_text()
            self.assertIn('data/av-ru.cefr/profiles.jsonl',sums)
            self.assertIn('CEFR (черновик)',(docs/'index.html').read_text())
            stats=json.loads((docs/'build.json').read_text())['stats']['av-ru']
            self.assertNotIn('_entry_links',stats)
            self.assertEqual(stats['appendices']['cefr']['bound_count'],3)


if __name__=='__main__':unittest.main()
