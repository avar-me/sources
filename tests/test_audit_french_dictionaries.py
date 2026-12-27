import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_french_dictionaries import structural_errors,language_candidates,signature,av_match,foreign_letters,reference_resolution


class FrenchAuditTests(unittest.TestCase):
    def test_avar_morphology_is_not_a_french_leak(self):
        entry={'word':'ццин','forms':['ццин','ццидаца'],'senses':[{'text':'colère','comment':'гӏадамасул','comment_lang':'av','examples':[{'av':'дир ццин бахъана','fr':'je me suis fâché'}]}]}
        self.assertEqual(language_candidates(entry,'av-fr'),[])
        self.assertEqual(structural_errors(entry),[])

    def test_mixed_french_translation_is_reported(self):
        e={'word':'биинабизе','senses':[{'text':'faire fondre; растапливать'}]}
        self.assertEqual(language_candidates(e,'av-fr')[0][1],'non_latin_in_french_translation')

    def test_foreign_scripts_in_headword_and_latin_diacritics(self):
        self.assertEqual(foreign_letters("l'œuvre; café; cœur; d'accord"),[])
        self.assertTrue(foreign_letters('chیک'))
        self.assertTrue(language_candidates({'word':'de юфть'},'fr-av'))

    def test_reference_only_article_is_valid(self):
        self.assertEqual(structural_errors({'word':'venir','see_also':[{'target':'arriver','kind':'see'}]}),[])

    def test_example_requires_both_languages(self):
        errors=structural_errors({'word':'venir','senses':[{'examples':[{'av':'вачӏине'}]}]})
        self.assertIn(('senses[0].examples[0].fr','missing_example_side'),errors)

    def test_no_fake_forms_requirement_and_no_boolean_stress(self):
        self.assertEqual(structural_errors({'word':'venir','senses':[{'text':'вачӏине'}]}),[])
        self.assertIn(('stress','invalid_positive_integer'),structural_errors({'word':'venir','stress':True}))

    def test_source_signature_preserves_stress_and_homonym(self):
        self.assertNotEqual(signature({'forms':['провидение'],'stress':5}),signature({'forms':['провидение'],'stress':7}))

    def test_ambiguous_avar_homographs_are_not_forced_to_one_entry(self):
        candidates=[(1,{'forms':['а']}),(2,{'forms':['а']})]
        self.assertIsNone(av_match({'forms':['а']},candidates))

    def test_identical_forms_are_disambiguated_by_grammatical_base(self):
        candidates=[(1,{'forms':['гьаркьал'],'senses':[{'pluralfor':'гьаракь'}]}),
                    (2,{'forms':['гьаркьал'],'senses':[{'pluralfor':'гьоркьо'}]})]
        self.assertEqual(av_match({'forms':['гьаркьал'],'senses':[{'pluralfor':'гьоркьо'}]},candidates)[0],2)

    def test_no_example_homographs_can_differ_in_sense_structure(self):
        candidates=[(1,{'forms':['гуризабизе'],'senses':[{'text':'а'},{'text':'б'}]}),
                    (2,{'forms':['гуризабизе'],'senses':[{'text':'в'}]})]
        self.assertEqual(av_match({'forms':['гуризабизе'],'senses':[{'text':'tourner'}]},candidates)[0],2)

    def test_forms_and_explicit_helpers_are_valid_reference_resolutions(self):
        heads={'бурятазул'}
        self.assertEqual(reference_resolution({'target':'берал'},heads,set(),{'берал'}),'morphological_form')
        self.assertEqual(reference_resolution({'target':'бурятиязул','link_helper':'бурятазул'},heads,set(),set()),'link_helper')
        self.assertIsNone(reference_resolution({'target':'бурятиязул'},heads,set(),set()))


if __name__=='__main__':unittest.main()
