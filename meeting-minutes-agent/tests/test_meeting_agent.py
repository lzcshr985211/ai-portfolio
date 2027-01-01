# -*- coding: utf-8 -*-
"""单元测试（不调用真实模型，全部用 mock 打桩）。

跑法：
    cd meeting-minutes-agent
    python -m unittest discover -s tests -v
"""
import os
import tempfile
import unittest
from unittest import mock

from pydantic import ValidationError

from meeting_agent import config, extract, store, tools
from meeting_agent.eval import match_item
from meeting_agent.schema import ActionItem, MeetingMinutes


class TestSchema(unittest.TestCase):
    def test_bad_priority_rejected(self):
        with self.assertRaises(ValidationError):
            ActionItem(owner="张工", task="确认图纸", priority="紧急")

    def test_defaults(self):
        item = ActionItem(task="确认图纸")
        self.assertEqual(item.owner, "未指定")
        self.assertEqual(item.priority, "中")
        self.assertEqual(item.due, "")


class TestExtractRetry(unittest.TestCase):
    def test_retry_after_validation_error(self):
        bad = {"title": "周会", "summary": "s", "action_items": [{"task": "确认图纸", "priority": "紧急"}]}
        good = {"title": "周会", "summary": "s", "action_items": [{"task": "确认图纸", "priority": "高"}]}
        with mock.patch.object(config, "MOCK", False), \
                mock.patch.object(extract, "chat_json", side_effect=[bad, good]) as fake:
            result = extract.extract("会议记录")
        self.assertEqual(len(result.action_items), 1)
        self.assertEqual(result.action_items[0].priority, "高")
        self.assertEqual(fake.call_count, 2)

    def test_gives_up_after_max_retries(self):
        bad = {"title": "周会", "action_items": [{"task": "确认图纸", "priority": "紧急"}]}
        with mock.patch.object(config, "MOCK", False), \
                mock.patch.object(config, "MAX_RETRIES", 1), \
                mock.patch.object(extract, "chat_json", side_effect=[bad, bad]) as fake:
            with self.assertRaises(RuntimeError):
                extract.extract("会议记录")
        self.assertEqual(fake.call_count, 2)

    def test_mock_mode_returns_fixture(self):
        with mock.patch.object(config, "MOCK", True):
            result = extract.extract("随便写点什么")
        self.assertEqual(result.title, "示例项目周例会（虚构示例）")


class TestStoreAndTools(unittest.TestCase):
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

    def test_save_list_complete(self):
        minutes = MeetingMinutes(
            title="周会",
            summary="s",
            action_items=[ActionItem(owner="李工", task="确认泵房配管问题", due="周二")],
        )
        res = tools.save_meeting_tool(minutes, "transcript")
        self.assertIsInstance(res["meeting_id"], int)
        actions = tools.list_open_actions()
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0]["owner"], "李工")

        self.assertTrue(tools.complete_action(actions[0]["id"]))
        self.assertEqual(tools.list_open_actions(), [])
        # 重复标记应返回 False
        self.assertFalse(tools.complete_action(actions[0]["id"]))

    def test_export_ics(self):
        path = self.db_path + ".ics"
        tools.export_ics(
            [{"task": "确认图纸", "owner": "李工", "due": "周二", "priority": "高"}],
            path,
        )
        with open(path, encoding="utf-8") as f:
            text = f.read()
        os.remove(path)
        self.assertIn("BEGIN:VCALENDAR", text)
        self.assertIn("BEGIN:VTODO", text)
        self.assertIn("SUMMARY:确认图纸", text)


class TestEval(unittest.TestCase):
    def test_match_item_exact(self):
        pred = ActionItem(owner="李工", task="到设计院确认泵房配管与电气回路的问题")
        gold = {"owner": "李工", "task": "到设计院确认泵房配管与电气回路 3 条图审遗留问题"}
        self.assertTrue(match_item(pred, gold))

    def test_owner_mismatch(self):
        pred = ActionItem(owner="王工", task="到设计院确认泵房配管问题")
        gold = {"owner": "李工", "task": "到设计院确认泵房配管问题"}
        self.assertFalse(match_item(pred, gold))

    def test_unrelated_task(self):
        pred = ActionItem(owner="李工", task="组织聚餐")
        gold = {"owner": "李工", "task": "到设计院确认泵房配管问题"}
        self.assertFalse(match_item(pred, gold))


if __name__ == "__main__":
    unittest.main()
