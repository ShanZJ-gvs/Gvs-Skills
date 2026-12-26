import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import anthropic_source as source
import translate

class Categories(unittest.TestCase):
    def test_category_url(self):
        self.assertEqual(source.page_url("https://www.anthropic.com/research/team/alignment"), source.SITE + "/research/team/alignment")
        self.assertEqual(source.page_url("https://www.anthropic.com/science"), source.SITE + "/science")
    def test_catalog_reads_selected_team(self):
        page = {"posts": [{"slug": {"current": "demo"}, "publishedOn": "2026-01-01", "title": "Demo"}], "hasNextPage": False}
        data = '"articleCount":1,"initialPage":' + json.dumps(page)
        with patch.object(source,"read_page",return_value="html") as read, patch.object(source,"payloads",return_value=data):
            articles = source.catalog("alignment")
        self.assertEqual(articles[0]["category"], "alignment")
        read.assert_called_once_with(source.SITE + "/research/team/alignment")
    def test_cross_category_casefold_dedup(self):
        with tempfile.TemporaryDirectory() as tmp:
            previous = Path.cwd()
            try:
                os.chdir(tmp)
                p = Path("engineering/Demo")
                p.mkdir(parents=True)
                for name in translate.NAMES:
                    (p / name).write_text("existing")
                self.assertEqual(translate.present("demo"), set(translate.NAMES))
            finally:
                os.chdir(previous)
    def test_no_full_translation_without_permission(self):
        with tempfile.TemporaryDirectory() as tmp:
            prev = Path.cwd()
            try:
                os.chdir(tmp)
                with patch.object(translate,"article_source") as read:
                    with self.assertRaisesRegex(ValueError,"授权"):
                        translate.prepare(source.SITE + "/research/demo")
                    read.assert_not_called()
            finally:
                os.chdir(prev)
    def test_non_article_listing_link_is_counted_but_excluded(self):
        page = {"posts": [{"slug": None, "linkedUrl": "/constitution"}, {"slug": {"current": "demo"}, "publishedOn": "2026-01-01", "title": "Demo"}], "hasNextPage": False}
        data = '"articleCount":2,"initialPage":' + json.dumps(page)
        with patch.object(source,"read_page",return_value="html"), patch.object(source,"payloads",return_value=data):
            articles = source.catalog("alignment")
        self.assertEqual([a["slug"] for a in articles], ["demo"])
    def test_selected_category_is_verified_from_teams(self):
        self.assertEqual(source.team_category([{"title":"Science"}, {"title":"Alignment"}]), "alignment")
        with self.assertRaises(ValueError):
            source.team_category([{"title":"Unknown"}])
    def test_permission_and_summary_are_independent(self):
        with tempfile.TemporaryDirectory() as tmp:
            prev = Path.cwd()
            try:
                os.chdir(tmp)
                body = Path("note.txt")
                body.write_text("这是一段独立撰写的测试摘要，仅用于验证栏目化收录流程。")
                doc = {"slug":"demo", "category":"science", "date":"2026-01-01", "url":source.SITE+"/research/demo"}
                with patch.object(translate,"article_metadata",return_value=(doc,{})):
                    translate.write_summary(doc["url"], "测试标题", body)
                self.assertTrue(Path("science/demo/summary.md").is_file())
                self.assertFalse(translate.permitted("demo"))
                Path("translation-permissions.json").write_text(json.dumps({"demo":{"allow_full_translation":True,"evidence":"fixture only"}}))
                self.assertTrue(translate.permitted("DEMO"))
                self.assertEqual(translate.article_target(doc), Path("science/demo"))
            finally:
                os.chdir(prev)

if __name__ == "__main__":
    unittest.main()
