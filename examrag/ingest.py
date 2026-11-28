"""资料导入：把 PDF / Word 教材转成 ExamRAG 资料块草稿。

设计原则：
1. 只做机械提取与分块，不替读者判断「掌握 / 理解 / 了解」——等级必须按课本学习目标人工核定；
2. 新增块一律标【了解·待标注】，提示人工改名，避免自动标注把出题权重带偏；
3. 解析依赖（pypdf / python-docx）按需导入，核心命令行零依赖不变；
4. 输出是草稿文件，不直接覆盖 data/material.txt，由人确认后再并入。
"""

import re
from pathlib import Path
from typing import List, Optional

from .llm import ExamRAGError

# 块标签正则：只要行首是完整【…】标签就算已有标签，原样保留、不重复加前缀。
# 既覆盖【掌握·…】三级标签，也覆盖【第一章·学习目标】【第六章·导图】这类无等级标签。
TAGGED = re.compile(r"^【[^】]{1,40}】")

# 一行里连续空白压成单个空格；中文段落里的换行视作空格。
_WS = re.compile(r"[ \t　]+")


def _clean(line: str) -> str:
    line = line.replace("\u3000", " ")
    line = _WS.sub(" ", line).strip()
    return line


def extract_text(path: Path) -> str:
    """按扩展名提取纯文本；缺依赖时给明确的安装提示。"""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ExamRAGError(
                "读取 PDF 需要额外依赖：pip install -e '.[import]'"
            ) from exc
        try:
            reader = PdfReader(str(path))
        except Exception as exc:
            raise ExamRAGError("无法打开 PDF：" + str(exc)) from exc
        parts = [page.extract_text() or "" for page in reader.pages]
        if not any(p.strip() for p in parts):
            raise ExamRAGError(
                "PDF 没有可提取的文字，可能是扫描件；请先 OCR 转成文本再导入。"
            )
        return "\n".join(parts)

    if suffix in (".docx", ".doc"):
        if suffix == ".doc":
            raise ExamRAGError("暂不支持旧版 .doc，请先另存为 .docx 再导入。")
        try:
            from docx import Document
        except ImportError as exc:
            raise ExamRAGError(
                "读取 Word 需要额外依赖：pip install -e '.[import]'"
            ) from exc
        try:
            doc = Document(str(path))
        except Exception as exc:
            raise ExamRAGError("无法打开 Word：" + str(exc)) from exc
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines.append(" ".join(cell.text for cell in row.cells))
        return "\n".join(lines)

    if suffix in (".txt", ".md"):
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise ExamRAGError("无法读取文本文件：" + str(exc)) from exc

    raise ExamRAGError("不支持的文件类型：" + suffix + "；请用 .pdf / .docx / .txt")


def split_blocks(text: str, min_chars: int = 40) -> List[str]:
    """把提取文本切成块：空行分段；已有标签的行整块保留。

    过短段落（如页码、页眉、孤立标题）默认丢弃，但带标签的块一律保留。
    """
    blocks: List[str] = []
    current: List[str] = []

    def flush():
        body = " ".join(_clean(x) for x in current if _clean(x)).strip()
        current.clear()
        if not body:
            return
        if len(body) < min_chars and not TAGGED.match(body):
            return
        blocks.append(body)

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if TAGGED.match(line):
            flush()
            current.append(line)
            continue
        current.append(line)
    flush()
    return blocks


def to_draft(blocks: List[str], source: Path) -> str:
    """生成草稿文本：已有标签原样保留，其余标【了解·待标注】。"""
    lines = [
        "# ExamRAG 导入草稿（未核定，勿直接并入资料库）",
        "# 来源：" + source.name,
        "# 待办：按课本学习目标把「待标注」改成 掌握 / 理解 / 了解，并补上知识点名称。",
        "# 说明：标签决定出题权重；不改标签会让出题集中在错误的知识点上。",
        "",
    ]
    for block in blocks:
        if TAGGED.match(block):
            lines.append(block)
        else:
            lines.append("【了解·待标注】" + block)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def ingest(source: Path, output: Optional[Path] = None) -> Path:
    """把 source 提取成草稿文件，返回草稿路径。"""
    if not source.is_file():
        raise ExamRAGError("文件不存在：" + str(source))
    text = extract_text(source)
    blocks = split_blocks(text)
    if not blocks:
        raise ExamRAGError("没有提取到可用段落，请检查文件内容或先做 OCR。")
    target = output or source.with_name(source.stem + "_import_draft.txt")
    try:
        target.write_text(to_draft(blocks, source), encoding="utf-8")
    except OSError as exc:
        raise ExamRAGError("无法写入草稿：" + str(exc)) from exc
    return target
