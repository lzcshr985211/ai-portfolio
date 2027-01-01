# -*- coding: utf-8 -*-
"""单元测试（不调用真实模型）。

跑法：
    cd job-radar-agent
    python -m unittest discover -s tests -v
"""
import os
import tempfile
import unittest
from unittest import mock

from pydantic import ValidationError

from job_agent import config, eval as eval_mod, jd_parser, matcher, store, tailor
from job_agent.schema import MatchDimension, MatchResult, ParsedJD


class TestSchema(unittest.TestCase):
    def test_score_out_of_range(self):
        with self.assertRaises(ValidationError):
            MatchDimension(name="x", score=101)

    def test_bad_verdict(self):
        with self.assertRaises(ValidationError):
            MatchResult(overall=50, verdict="随便")


class TestConfig(unittest.TestCase):
    def test_placeholder_key_treated_as_missing(self):
        self.assertEqual(config._usable_key("sk-替换成你的key"), "")
        self.assertEqual(config._usable_key("   "), "")
        self.assertEqual(config._usable_key("sk-live-abc"), "sk-live-abc")


class TestMockFlow(unittest.TestCase):
    def test_parse_and_match(self):
        with mock.patch.object(config, "MOCK", True):
            jd = jd_parser.parse_jd("随便一段 JD")
            self.assertEqual(jd.company, "科大讯飞")
            self.assertTrue(jd.must)
            result = matcher.match(jd, "简历文本")
            self.assertEqual(result.overall, 62)
            self.assertTrue(result.dimensions)
            tips = tailor.suggest(jd, "简历文本", result)
            self.assertTrue(tips.bullets)

    def test_eval_skips_in_mock(self):
        with mock.patch.object(config, "MOCK", True):
            out = eval_mod.evaluate(verbose=False)
        self.assertTrue(out.get("skipped"))
        self.assertTrue(out.get("mock_mode"))


class TestStore(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.patch = mock.patch.object(config, "DB_PATH", self.db_path)
        self.patch.start()
        store.init_db()

    def tearDown(self):
        self.patch.stop()
        try:
            os.remove(self.db_path)
        except OSError:
            pass

    def test_add_list_update(self):
        app_id = store.add_application("科大讯飞", "AI Agent 应用研发", 62, "可以试试", "jd")
        apps = store.list_applications()
        self.assertEqual(len(apps), 1)
        self.assertEqual(apps[0]["company"], "科大讯飞")
        self.assertEqual(apps[0]["status"], "待投")

        self.assertTrue(store.update_status(app_id, "已投"))
        self.assertEqual(store.list_applications()[0]["status"], "已投")
        self.assertFalse(store.update_status(99999, "已投"))


if __name__ == "__main__":
    unittest.main()
