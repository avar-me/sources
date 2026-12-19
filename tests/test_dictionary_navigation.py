import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_site


class DictionaryNavigationTest(unittest.TestCase):
    def test_stress_is_optional_and_digraphs_remain_one_letter(self):
        legacy = build_site.make_tokenizer("av")
        stressless = build_site.make_tokenizer("av", ignore_stress=True)
        self.assertEqual(legacy("А́БАБ")[:3], ["а", "́", "б"])
        self.assertEqual(stressless("А́БАБ")[:3], ["а", "б", "а"])
        self.assertEqual(stressless("ЖАНА́ХӀ"), ["ж", "а", "н", "а", "хӏ"])

    def test_stressed_and_unstressed_entries_share_bucket_without_changing_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            docs = root / "site"
            docs.mkdir()
            entries = [{"word": word, "senses": [{"text": "толкование"}]} for word in ("А́БАБ", "АБАБ")]
            (root / "data/test.jsonl").write_text(
                "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries), encoding="utf-8"
            )
            source = {
                "id": "test", "title": "Тест", "subtitle": "av → av",
                "description": "Тест", "format": "jsonl", "data_path": "data/test.jsonl",
                "language_from": "av", "navigation_ignore_stress": True,
            }
            with patch.object(build_site, "ROOT", root), patch.object(build_site, "DOCS", docs):
                stats = build_site.build_dictionary(source)
            self.assertEqual(stats["entry_count"], 2)
            self.assertEqual(stats["bucket_count"], 1)
            page = (docs / "test/аба.html").read_text(encoding="utf-8")
            self.assertIn("А́БАБ", page)
            self.assertIn("АБАБ", page)


if __name__ == "__main__":
    unittest.main()
