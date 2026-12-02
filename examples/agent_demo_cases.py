"""Agent 演示用的离线数据与桩配置。

全部为演示数据：决策路由与回答文本都由本地字典给出，
不读取密钥、不发起网络请求、不宣称模型能力。
"""

from pathlib import Path

from examrag import service
from examrag.agent import AgentStub

DEMO_MATERIAL = Path(__file__).with_name("agent_demo_material.txt")
DEMO_CHUNKS = service.load_material(str(DEMO_MATERIAL))

CASES = [
    {
        "id": "c1",
        "question": "重测信度和复本信度分别适用于什么场景？",
        "expect_action": "retrieve",
        "expect_keywords": ["重测信度", "复本信度"],
        "expect_tags": ["掌握·重测信度", "掌握·复本信度"],
    },
    {
        "id": "c2",
        "question": "岗位 JD 里对生产级系统经验是怎么写的？",
        "expect_action": "query",
        "expect_keywords": ["不要求生产级系统经验"],
        "expect_tags": ["掌握·岗位要求原文"],
    },
    {
        "id": "c3",
        "question": "这门课期末考试的报名截止日期是哪天？",
        "expect_action": "refuse",
        "expect_keywords": ["资料中未提及"],
        "expect_tags": [],
    },
    {
        "id": "c4",
        "question": "信度和效度有什么关系？",
        "expect_action": "retrieve",
        "expect_keywords": ["信度", "效度"],
        "expect_tags": ["理解·效度的性质"],
    },
    {
        "id": "c5",
        "question": "教材里难度通常用哪个符号表示？",
        "expect_action": "query",
        "expect_keywords": ["P"],
        "expect_tags": ["掌握·难度的定义"],
    },
]

ROUTES = {
    "重测信度和复本信度": ("retrieve", "需要综合两块资料分别说明适用场景，走检索工具"),
    "岗位 JD": ("query", "只问原话，本地查询取原句即可，不需要生成"),
    "报名截止日期": ("refuse", "资料范围内没有考试报名信息，超出本资料库"),
    "信度和效度有什么关系": ("retrieve", "跨块综合两个概念的关系，走检索工具"),
    "哪个符号": ("query", "只要一个公式符号，直接取原文"),
}

ANSWERS = {
    "重测信度": (
        "【离线桩·演示数据】重测信度适用于 IQ、人格等相对稳定的特质；"
        "复本信度适用于有平行测验、需要一次施测的场景，等值稳定性系数还同时考察稳定性。"
        "依据【掌握·重测信度】【掌握·复本信度】；本演示未调用真实模型。"
    ),
    "信度和效度": (
        "【离线桩·演示数据】信度高是效度高的必要而非充分条件：信度低效度必然低，"
        "信度高效度未必高；效度始终针对一定的测量目的。"
        "依据【理解·效度的性质】；本演示未调用真实模型。"
    ),
}


def make_stub() -> AgentStub:
    """构造演示用离线桩；同一对象会统计决策/回答调用次数。"""
    return AgentStub(routes=ROUTES, answers=ANSWERS)
