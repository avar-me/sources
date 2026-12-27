import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from clean_french_dictionaries import changes, clean_fr


class FrenchCleanupTests(unittest.TestCase):
    def test_source_morphology_and_grammar_are_removed_without_french_invention(self):
        source = {'word': 'arbre', 'forms': ['дерево'], 'stem': 'дерев', 'stress': 2,
                  'labels': ['neutre', 'botanique'], 'homonym': 2,
                  'senses': [{'text': 'гъветӏ', 'comment': 'arbre fruitier', 'comment_lang': 'ru',
                              'examples': [{'av': 'гъветӏ', 'fr': 'arbre', 'labels': ['ботаника']}]}]}
        before = copy.deepcopy(source)
        result, counts = clean_fr(source, {}, {'ботаника': 'botanique'})
        self.assertEqual(source, before)
        self.assertNotIn('forms', result)
        self.assertNotIn('stem', result)
        self.assertNotIn('stress', result)
        self.assertEqual(result['labels'], ['botanique'])
        self.assertEqual(result['homonym'], 2)
        self.assertEqual(result['senses'][0]['text'], 'гъветӏ')
        self.assertEqual(result['senses'][0]['comment_lang'], 'fr')
        self.assertEqual(result['senses'][0]['examples'][0]['labels'], ['botanique'])

    def test_missing_or_ambiguous_reference_is_not_guessed_and_notes_are_archived(self):
        source = {'word': 'test', 'see_also': [
            {'target': 'дерево', 'kind': 'see', 'comment': 'множественное', 'comment_lang': 'ru'},
            {'target': 'нет', 'kind': 'see'}, {'target': 'разный', 'kind': 'see'}]}
        result, _ = clean_fr(source, {'дерево': {'arbre'}, 'разный': {'a', 'b'}}, {})
        self.assertEqual([r['target'] for r in result['see_also']], ['arbre', 'нет', 'разный'])
        self.assertNotIn('comment', result['see_also'][0])
        delta = changes(source, result)
        note = next(c for c in delta if c['path'] == ['see_also', 0, 'comment'])
        self.assertEqual(note['before'], 'множественное')
        self.assertFalse(note['after_present'])

    def test_delta_can_restore_removed_arrays_and_nested_changes(self):
        source = {'word': ' test', 'forms': ['тест'], 'labels': ['neutre'],
                  'senses': [{'comment': 'génitif de тест', 'comment_lang': 'ru'}]}
        result, _ = clean_fr(source, {}, {})
        restored = copy.deepcopy(result)
        for change in reversed(changes(source, result)):
            parent = restored
            for key in change['path'][:-1]:
                parent = parent[key]
            key = change['path'][-1]
            if change['before_present']:
                parent[key] = change['before']
            else:
                del parent[key]
        self.assertEqual(restored, source)


if __name__ == '__main__':
    unittest.main()
