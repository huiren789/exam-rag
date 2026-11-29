"""API 可选令牌鉴权与 IP 限流测试：缺 fastapi/httpx 时整类跳过。"""

import os
import unittest
from unittest import mock

from tests.helpers import SAMPLE_CHUNKS, stub_ask

try:
    from fastapi.testclient import TestClient
    from examrag.api import create_app
    HAS_API_DEPS = True
except ImportError:
    HAS_API_DEPS = False


PAYLOAD = {"question": "难度", "top_k": 2}
TOKEN = "guard-test-token"


@unittest.skipUnless(HAS_API_DEPS, "未安装 fastapi/httpx，跳过 API 测试")
class GuardTests(unittest.TestCase):
    def _client(self, env):
        # create_app 在构造时读取配置到闭包，因此 patch 只覆盖构造阶段。
        with mock.patch.dict(os.environ, env, clear=False), \
             mock.patch("examrag.config._load_dotenv", return_value={}):
            return TestClient(create_app(chunks=SAMPLE_CHUNKS, ask_fn=stub_ask))

    def test_default_open(self):
        """默认不设令牌：本地与公开演示页零配置可用。"""
        client = self._client({})
        self.assertEqual(client.post("/retrieve", json=PAYLOAD).status_code, 200)

    def test_missing_token_rejected(self):
        client = self._client({"EXAMRAG_API_TOKEN": TOKEN})
        r = client.post("/retrieve", json=PAYLOAD)
        self.assertEqual(r.status_code, 401)
        self.assertNotIn(TOKEN, r.text)

    def test_wrong_token_rejected(self):
        client = self._client({"EXAMRAG_API_TOKEN": TOKEN})
        r = client.post("/retrieve", json=PAYLOAD, headers={"X-API-Key": "wrong"})
        self.assertEqual(r.status_code, 401)

    def test_bearer_accepted(self):
        client = self._client({"EXAMRAG_API_TOKEN": TOKEN})
        r = client.post(
            "/retrieve", json=PAYLOAD,
            headers={"Authorization": "Bearer " + TOKEN},
        )
        self.assertEqual(r.status_code, 200)

    def test_api_key_accepted(self):
        client = self._client({"EXAMRAG_API_TOKEN": TOKEN})
        r = client.post("/retrieve", json=PAYLOAD, headers={"X-API-Key": TOKEN})
        self.assertEqual(r.status_code, 200)

    def test_health_stays_public(self):
        """监控探针不需要令牌，且只暴露开关不暴露令牌值。"""
        client = self._client({"EXAMRAG_API_TOKEN": TOKEN})
        r = client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["auth_enabled"])
        self.assertNotIn(TOKEN, r.text)

    def test_rate_limit_rejects_excess(self):
        client = self._client({"EXAMRAG_RATE_LIMIT": "2"})
        self.assertEqual(client.post("/retrieve", json=PAYLOAD).status_code, 200)
        self.assertEqual(client.post("/retrieve", json=PAYLOAD).status_code, 200)
        r = client.post("/retrieve", json=PAYLOAD)
        self.assertEqual(r.status_code, 429)
        self.assertIn("频繁", r.json()["detail"])

    def test_health_does_not_consume_quota(self):
        client = self._client({"EXAMRAG_RATE_LIMIT": "1"})
        self.assertEqual(client.get("/health").status_code, 200)
        self.assertEqual(client.get("/health").status_code, 200)
        self.assertEqual(client.post("/retrieve", json=PAYLOAD).status_code, 200)


if __name__ == "__main__":
    unittest.main()
