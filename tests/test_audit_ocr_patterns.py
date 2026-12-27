import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from audit_ocr_patterns import findings, structural_findings, source_paths


def rules(text,path='senses[0].text',source='magna'):
    return {x['rule'] for x in findings(text,path,source)}


class PatternAuditTests(unittest.TestCase):
    def test_confirmed_gemination_and_authorial_digraphs_are_preserved(self):
        for word in ['ццим','цӏцӏеллълъар','лӏалӏ','пӏач','кӏкӏал','И́ШТӀИ']:
            self.assertFalse(rules(word,'word'),word)

    def test_triple_grapheme_is_not_confused_with_digraph_letters(self):
        self.assertIn('triple_consonant_grapheme',rules('тӏтӏтӏараб'))
        self.assertNotIn('triple_consonant_grapheme',rules('тӏтӏараб'))

    def test_roman_numerals_are_not_avar_palochkas(self):
        for token in ['Хӏӏ','ХХӀ','XVIII']:
            self.assertNotIn('palochka_after_unexpected_base',rules(token,'word'))
            self.assertNotIn('triple_consonant_grapheme',rules(token,'word'))

    def test_consecutive_modifiers_and_ordinary_russian_soft_sign(self):
        self.assertIn('consecutive_modifiers',rules('гьъал'))
        self.assertNotIn('consecutive_modifiers',rules('пальто'))

    def test_hyphen_candidates_keep_original_offsets(self):
        text='Цо гӏада-\nмал рачӏана.'
        hit=next(x for x in findings(text,'text','magna') if x['rule']=='hyphen_with_space')
        self.assertEqual(text[hit['start']:hit['end']],hit['fragment'])
        self.assertEqual(hit['suggestion'],'гӏадамал')
        self.assertNotIn('hyphen_with_space',rules('социально-экономический'))

    def test_stress_on_consonant_vs_correct_vowel(self):
        self.assertIn('stress_on_consonant',rules('ГӀАД́ИЛАБ','word'))
        self.assertNotIn('stress_on_consonant',rules('ГӀАДИ́ЛАБ','word'))

    def test_isolated_section_letter_is_not_a_short_real_headword(self):
        self.assertIn('isolated_example_or_gloss_letters',rules('Щ','examples[0].av'))
        self.assertNotIn('isolated_example_or_gloss_letters',rules('Щ','word'))

    def test_internal_capital_vs_abbreviation(self):
        self.assertIn('internal_capital',rules('рагӏуларелЪуве'))
        self.assertNotIn('internal_capital',rules('СССРялъ'))

    def test_parenthetical_translation_split_across_senses(self):
        e={'senses':[{'text':'лъим (гӏ.м. водолаз'},{'text':'водовоз).'}]}
        hits=list(structural_findings(e))
        self.assertEqual(hits[0]['suggestion'],'лъим (гӏ.м. водолаз; водовоз).')

    def test_numbers_and_known_acronyms_are_not_consonant_repetitions(self):
        for word in ['1000','2000','222','СССР']:
            self.assertNotIn('triple_consonant_grapheme',rules(word))

    def test_headword_with_parenthetical_qualifier_inside_example(self):
        e={'examples':[{'av':'КВЕР ГӀАТӀИДАВ (ЦӀалтарав) прил. Барахщи гьечӏев.'}]}
        self.assertEqual(next(structural_findings(e))['rule'],'headword_inside_example')

    def test_derived_and_translated_sources_are_excluded(self):
        names={p.stem for p in source_paths([])}
        self.assertIn('magna',names)
        self.assertIn('av-ru.2006',names)
        self.assertFalse({'av-ru','av-ru.1936','av-ru.1936.latin','av-en','en-av'} & names)


if __name__=='__main__':
    unittest.main()
