"""可选的 HTTP API 层（FastAPI）。

核心 CLI 保持零第三方依赖；只有显式安装 `examrag[api]` 并运行本模块时
才需要 FastAPI / uvicorn。模块顶层不 import fastapi，避免污染 `import examrag`。

启动：
    pip install -e ".[api]"
    python -m examrag.api            # 或 uvicorn examrag.api:app --reload
访问 http://127.0.0.1:8000/docs 查看自动生成的接口文档。
"""

from typing import Any, Callable, Dict, List, Optional
import hmac
import importlib.util
import os
import threading
import time

from . import agent as agent_mod
from . import config, service
from .llm import ExamRAGError, ask as default_ask
from .models import Chunk, tags_of
from .vector import EmbedFn


def _require_fastapi():
    """惰性导入 FastAPI；缺依赖时给出可操作的中文提示。"""
    try:
        from fastapi import FastAPI, HTTPException
        from pydantic import BaseModel
    except ImportError as exc:
        raise RuntimeError(
            "HTTP API 需要额外依赖。请先运行：pip install -e \".[api]\"\n"
            "（CLI 不需要这一步，仍可零依赖使用。）"
        ) from exc
    return FastAPI, HTTPException, BaseModel


def create_app(
    chunks: Optional[List[Chunk]] = None,
    ask_fn: Optional[Callable[[str], str]] = None,
    embed_fn: Optional[EmbedFn] = None,
) -> Any:
    """构造 FastAPI 应用。

    参数注入让测试可以传入固定资料与模型桩，无需联网或真实密钥。
    """
    FastAPI, HTTPException, BaseModel = _require_fastapi()
    from fastapi.responses import JSONResponse

    class AskBody(BaseModel):
        question: str
        top_k: int = 3
        material: Optional[str] = None
        semantic: bool = False
        vector: bool = False

    class ExamBody(BaseModel):
        topic: str
        top_k: int = 3
        material: Optional[str] = None
        semantic: bool = False
        vector: bool = False

    class RetrieveBody(BaseModel):
        question: str
        top_k: int = 3
        weighted: bool = False
        material: Optional[str] = None
        semantic: bool = False
        vector: bool = False

    class AgentBody(BaseModel):
        question: str
        top_k: int = 3
        material: Optional[str] = None
        semantic: bool = False
        vector: bool = False

    class PromptBody(BaseModel):
        question: Optional[str] = None
        topic: Optional[str] = None
        top_k: int = 3
        material: Optional[str] = None
        semantic: bool = False
        vector: bool = False

    app = FastAPI(
        title="ExamRAG API",
        description="有据可依的课程复习工具：本地检索 + 可溯源回答。/docs 可交互调试。",
        version=config.VERSION,
    )

    # 对外暴露时的可选防护：令牌鉴权 + 每 IP 固定窗口限流。
    # 两项默认都不启用，本地开发与公开演示页零配置可用；只有显式设置
    # EXAMRAG_API_TOKEN / EXAMRAG_RATE_LIMIT 才生效。
    api_token = config.get_api_token()
    rate_limit = config.get_rate_limit()
    _hits: Dict[str, List[float]] = {}
    _hits_lock = threading.Lock()
    PROTECTED_PATHS = ("/ask", "/exam", "/retrieve", "/prompt", "/agent")

    @app.middleware("http")
    async def _guard(request: Any, call_next: Callable[..., Any]) -> Any:
        # /health、/docs、静态页不设防，便于监控与演示。
        if request.url.path not in PROTECTED_PATHS:
            return await call_next(request)

        if api_token:
            auth = request.headers.get("authorization", "")
            supplied = request.headers.get("x-api-key", "")
            if auth.startswith("Bearer "):
                supplied = auth[len("Bearer "):].strip()
            # 常量时间比较，避免通过响应耗时逐字符猜令牌；错误响应不回显令牌。
            if not hmac.compare_digest(supplied, api_token):
                return JSONResponse(
                    status_code=401,
                    content={
                        "detail": "缺少或错误的 API 令牌；请用 Authorization: Bearer 或 X-API-Key 提供。"
                    },
                )

        if rate_limit:
            client = request.client.host if request.client else "unknown"
            now = time.monotonic()
            with _hits_lock:
                recent = [t for t in _hits.get(client, []) if now - t < 60.0]
                if len(recent) >= rate_limit:
                    return JSONResponse(
                        status_code=429,
                        content={"detail": "请求过于频繁，请稍后再试。"},
                    )
                recent.append(now)
                _hits[client] = recent
        return await call_next(request)

    def _chunks(override: Optional[str]) -> List[Chunk]:
        if chunks is not None and not override:
            return chunks
        return service.load_material(override)

    def _call_model(prompt: str) -> str:
        fn = ask_fn or default_ask
        try:
            return fn(prompt)
        except ExamRAGError as exc:
            # 401/无密钥等错误转为 400，message 已是面向用户的中文提示；
            # 这里只回传消息，绝不回传密钥或请求头。
            raise HTTPException(status_code=400, detail=str(exc))

    def _check_top_k(value: int) -> None:
        if value < 1:
            raise HTTPException(status_code=400, detail="top_k 必须大于等于 1。")

    # FileNotFoundError 的报错文本天然含本机绝对路径，绝不能原样回传给客户端；
    # 统一转为固定文案，只提示配置项，不暴露文件系统细节。
    MATERIAL_NOT_FOUND = "资料文件不存在或不可读，请检查 EXAMRAG_MATERIAL 配置。"

    def _endpoint_error(exc: Exception) -> HTTPException:
        """把业务异常转为安全的 400 响应。"""
        if isinstance(exc, FileNotFoundError):
            raise HTTPException(status_code=400, detail=MATERIAL_NOT_FOUND)
        raise HTTPException(status_code=400, detail=str(exc))

    @app.get("/health")
    def health() -> Dict[str, Any]:
        """健康检查：只读一次本地资料，不暴露密钥或本机绝对路径。"""
        try:
            available = len(_chunks(None))
            material_error = None
        except (ExamRAGError, FileNotFoundError) as exc:
            available = 0
            material_error = (
                "资料文件不可读" if isinstance(exc, FileNotFoundError) else str(exc)
            )
        return {
            "status": "ok" if material_error is None else "degraded",
            "version": config.VERSION,
            "chunks_available": available,
            # 只暴露资料文件名，不回传本机绝对路径。
            "material": config.resolve_material().name,
            "material_error": material_error,
            "model": config.get_model(),
            "api_key_configured": bool(config.get_api_key()),
            # 只报告开关与阈值，不回传令牌本身。
            "auth_enabled": bool(api_token),
            "rate_limit_per_minute": rate_limit,
            "vector_available": importlib.util.find_spec("sentence_transformers") is not None,
        }

    @app.post("/prompt")
    def prompt_endpoint(body: PromptBody) -> Dict[str, Any]:
        """免密钥接口：返回组装好的提示词与检索结果，不调用模型。

        供前端（如演示页经云服务 LLM）拿提示词后自行调用模型：
        提示词组装复用 service 层，保证与 /ask /exam 单一来源不漂移。
        system 字段对应模型调用的 messages[0]，与 llm.ask 用法一致。
        """
        _check_top_k(body.top_k)
        try:
            if body.topic is not None:
                topic = body.topic.strip()
                if not topic:
                    raise ExamRAGError("出题模式需要提供 topic。")
                related, levels, prompt = service.prepare_exam(
                    topic, _chunks(body.material),
                    top_k=body.top_k,
                    semantic_mode=body.semantic,
                    vector_mode=body.vector, embed_fn=embed_fn,
                )
                return {
                    "mode": "exam",
                    "prompt": prompt,
                    "system": config.SYSTEM_PROMPT,
                    "chunks": [c.as_dict() for c in related],
                    "sources": [tags_of(related)] if related else [],
                    "evidence": service.evidence_for_question(topic, related),
                    "levels": levels,
                    "note": None,
                }
            question = (body.question or "").strip()
            if not question:
                raise ExamRAGError("请提供 question（提问）或 topic（出题）。")

            # 本接口不调用模型：给一个恒抛 ExamRAGError 的桩，让 smart_context
            # / focus_retrieve 走既有的「模型不可用→回退普通检索」分支。
            def _no_model(prompt: str) -> str:
                raise ExamRAGError("提示词接口不调用模型")

            related, note, prompt = service.prepare_question(
                question, _chunks(body.material),
                top_k=body.top_k, ask_fn=_no_model,
                semantic_mode=body.semantic,
                vector_mode=body.vector, embed_fn=embed_fn,
            )
            return {
                "mode": "ask",
                "prompt": prompt,
                "system": config.SYSTEM_PROMPT,
                "chunks": [c.as_dict() for c in related],
                "sources": [tags_of(related)] if related else [],
                "evidence": service.evidence_for_question(question, related),
                "note": note,
            }
        except (ExamRAGError, FileNotFoundError) as exc:
            _endpoint_error(exc)

    @app.post("/retrieve")
    def retrieve_endpoint(body: RetrieveBody) -> Dict[str, Any]:
        """纯本地检索，无需密钥：返回命中的资料块、标签和掌握等级。"""
        _check_top_k(body.top_k)
        try:
            data = service.retrieve_only(
                body.question, _chunks(body.material),
                top_k=body.top_k, weighted=body.weighted,
                semantic_mode=body.semantic,
                vector_mode=body.vector, embed_fn=embed_fn,
            )
        except (ExamRAGError, FileNotFoundError) as exc:
            _endpoint_error(exc)
        return data

    @app.post("/ask")
    def ask_endpoint(body: AskBody) -> Dict[str, Any]:
        """提问：检索相关资料后调用模型，回答注明依据。需要 API Key。"""
        _check_top_k(body.top_k)
        try:
            # 共用 service 的组装逻辑，避免 API 与 CLI 两处实现分叉。
            return service.answer_question(
                body.question, _chunks(body.material),
                top_k=body.top_k, ask_fn=_call_model,
                semantic_mode=body.semantic,
                vector_mode=body.vector, embed_fn=embed_fn,
            )
        except (ExamRAGError, FileNotFoundError) as exc:
            _endpoint_error(exc)

    @app.post("/agent")
    def agent_endpoint(body: AgentBody) -> Dict[str, Any]:
        """单步 Agent：先决定调 retrieve / query / refuse，再返回可核对的轨迹。

        决策与回答都走注入的 ask_fn；演示服务注入离线桩，绝不联网。
        """
        _check_top_k(body.top_k)
        try:
            result = agent_mod.run_agent(
                body.question, _chunks(body.material),
                ask_fn=_call_model,
                top_k=body.top_k,
                semantic_mode=body.semantic,
                vector_mode=body.vector,
                embed_fn=embed_fn,
            )
        except (ExamRAGError, FileNotFoundError) as exc:
            _endpoint_error(exc)
        return result.as_dict()

    @app.post("/exam")
    def exam_endpoint(body: ExamBody) -> Dict[str, Any]:
        """出题：按掌握等级加权检索后让模型出题。需要 API Key。"""
        _check_top_k(body.top_k)
        try:
            return service.generate_exam(
                body.topic, _chunks(body.material),
                top_k=body.top_k, ask_fn=_call_model,
                semantic_mode=body.semantic,
                vector_mode=body.vector, embed_fn=embed_fn,
            )
        except (ExamRAGError, FileNotFoundError) as exc:
            _endpoint_error(exc)

    return app


# 供 uvicorn / `python -m examrag.api` 使用的默认实例；惰性构造，
# 只有真正运行 API 时才要求安装 fastapi。
_app: Any = None


def get_app() -> Any:
    """默认 ASGI app：带演示页。uvicorn examrag.api:app 与在线部署都用它。"""
    global _app
    if _app is None:
        # 延迟导入 web，避免与 web.py 循环导入。
        from .web import create_web_app
        _app = create_web_app()
    return _app


def __getattr__(name: str) -> Any:
    """让 `uvicorn examrag.api:app` 能取到 app，同时保持惰性加载。

    Python 在模块上找不到属性时调用本函数；只有真正访问 `app`（启动服务）
    才会构造应用并检查依赖，普通的 `import examrag` 完全不触发。
    """
    if name == "app":
        return get_app()
    raise AttributeError("module %r has no attribute %r" % (__name__, name))


def main() -> None:
    """CLI 入口：python -m examrag.api 启动开发服务器。"""
    try:
        import uvicorn
    except ImportError as exc:
        raise SystemExit(
            "缺少 uvicorn。请先运行：pip install -e \".[api]\""
        ) from exc
    # 端口可用 EXAMRAG_API_PORT 覆盖；非法值回落默认 8000。
    try:
        port = int(os.environ.get("EXAMRAG_API_PORT", "") or 8000)
    except ValueError:
        port = 8000
    uvicorn.run(get_app(), host="127.0.0.1", port=port)


if __name__ == "__main__":
    main()
