"""Agent 决策层测试：全部使用离线桩，绝不联网、不读密钥。"""

import json
import unittest

from examrag import agent
from examples.agent_demo_cases import CASES, DEMO_CHUNKS, make_stub
from tests.helpers import make_agent_stub

try:
    from fastapi.testclient import TestClient
    from examrag.api import create_app
    HAS_API_DEPS = True
except ImportError:
    HAS_API_DEPS = False


def case_by_id(case_id):
    for case in CASES:
        if case["id"] == case_id:
            return case
    raise AssertionError("找不到演示样例 " + case_id)


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.stub = make_stub()

    def test_decide_three_actions(self):
        for keyword, expected in (
            ("重测信度和复本信度", "retrieve"),
            ("岗位 JD", "query"),
            ("报名截止日期", "refuse"),
        ):
            with self.subTest(keyword=keyword):
                trace = agent.decide(keyword + "？", ask_fn=self.stub)
                self.assertEqual(trace.action.value, expected)
                self.assertEqual(
                    json.loads(trace.decision_raw)["action"], expected
                )
                self.assertTrue(trace.tool)
                self.assertIn("route:" + expected, trace.steps)

    def test_decide_invalid_json_falls_back_and_keeps_raw(self):
        trace = agent.decide("任意问题", ask_fn=lambda prompt: "not json")
        self.assertIs(trace.action, agent.Action.RETRIEVE)
        self.assertIn("回退", trace.reason)
        self.assertEqual(trace.decision_raw, "not json")

    def test_decide_missing_action_falls_back(self):
        trace = agent.decide("任意问题", ask_fn=lambda prompt: '{"reason":"缺字段"}')
        self.assertIs(trace.action, agent.Action.RETRIEVE)
        self.assertIn("KeyError", trace.reason)

    def test_retrieve_evidence_is_traceable(self):
        case = case_by_id("c1")
        result = agent.run_agent(case["question"], DEMO_CHUNKS, ask_fn=self.stub)
        self.assertEqual(result.action.value, "retrieve")
        self.assertTrue(result.answer.startswith("【离线桩"))
        self.assertTrue(result.sources)
        self.assertTrue(result.evidence)
        texts = [chunk["text"] for chunk in result.chunks]
        for item in result.evidence:
            self.assertTrue(
                any(item["sentence"] in text for text in texts),
                "依据句必须能在命中原文中找到：" + item["sentence"],
            )

    def test_query_does_not_call_answer_stub(self):
        stub = make_stub()
        case = case_by_id("c5")
        result = agent.run_agent(case["question"], DEMO_CHUNKS, ask_fn=stub)
        self.assertEqual(result.action.value, "query")
        self.assertEqual(stub.calls["decide"], 1)
        self.assertEqual(stub.calls["answer"], 0)
        self.assertTrue(result.answer.startswith("【查询工具"))

    def test_query_jd_fact_uses_original_sentence(self):
        case = case_by_id("c2")
        result = agent.run_agent(case["question"], DEMO_CHUNKS, ask_fn=self.stub)
        self.assertEqual(result.action.value, "query")
        self.assertIn("不要求生产级系统经验", result.answer)
        self.assertIn("掌握·岗位要求原文", [item["tag"] for item in result.evidence])
        self.assertEqual(self.stub.calls["answer"], 0)

    def test_refuse_is_empty_and_honest(self):
        stub = make_stub()
        case = case_by_id("c3")
        result = agent.run_agent(case["question"], DEMO_CHUNKS, ask_fn=stub)
        self.assertEqual(result.action.value, "refuse")
        self.assertIn("资料中未提及", result.answer)
        self.assertEqual(result.sources, [])
        self.assertEqual(result.chunks, [])
        self.assertEqual(result.evidence, [])
        self.assertEqual(stub.calls["answer"], 0)

    def test_all_demo_cases_match_expected_actions(self):
        for case in CASES:
            with self.subTest(case=case["id"]):
                result = agent.run_agent(
                    case["question"], DEMO_CHUNKS, ask_fn=make_stub(), top_k=5
                )
                self.assertEqual(result.action.value, case["expect_action"])
                haystack = result.answer + json.dumps(result.evidence, ensure_ascii=False)
                for keyword in case["expect_keywords"]:
                    self.assertIn(keyword, haystack, "样例 %s 缺少关键词 %s" % (case["id"], keyword))

    def test_result_as_dict_is_json_serializable(self):
        result = agent.run_agent(CASES[0]["question"], DEMO_CHUNKS, ask_fn=self.stub)
        data = json.loads(json.dumps(result.as_dict(), ensure_ascii=False))
        self.assertEqual(data["action"], "retrieve")
        self.assertIn("decision_raw", data["trace"])

    def test_decision_prompt_marker_is_present(self):
        seen = []

        def probe(prompt):
            seen.append(prompt)
            return json.dumps({"action": "refuse", "reason": "探针"}, ensure_ascii=False)

        agent.decide("问题", ask_fn=probe, catalog="标签A")
        self.assertTrue(seen)
        self.assertIn(agent.DECISION_MARKER, seen[0])
        self.assertIn("标签A", seen[0])

    @unittest.skipUnless(HAS_API_DEPS, "未安装 fastapi/httpx，跳过 API 测试")
    def test_agent_endpoint(self):
        client = TestClient(create_app(chunks=DEMO_CHUNKS, ask_fn=make_stub()))
        r = client.post("/agent", json={"question": CASES[1]["question"], "top_k": 5})
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["action"], "query")
        self.assertIn("不要求生产级系统经验", data["answer"])
        self.assertIn("trace", data)


if __name__ == "__main__":
    unittest.main()
