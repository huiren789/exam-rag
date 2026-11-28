"""资料导入测试：用 TXT 走通全链路，不需要 pypdf / python-docx。"""

import tempfile
import unittest
from pathlib import Path

from examrag import ingest
from examrag.llm import ExamRAGError


class IngestTests(unittest.TestCase):
    def test_split_blocks_keeps_tagged_and_drops_tiny(self):
        text = (
            "【掌握·难度的定义】难度是指测验试题的难易程度，通常用通过率表示。\n\n"
            "第 12 页\n\n"
            "信度是指测量结果的可靠性程度，等于真分数方差与实得分数方差之比，"
            "数值越接近一说明测量越稳定，误差方差越小则信度越高。"
        )
        blocks = ingest.split_blocks(text)
        self.assertEqual(len(blocks), 2)
        self.assertTrue(blocks[0].startswith("【掌握·难度的定义】"))
        self.assertTrue(blocks[1].startswith("信度是指"))

    def test_to_draft_marks_unknown_as_pending(self):
        blocks = [
            "【掌握·难度的定义】难度是指测验试题的难易程度。",
            "效度是指测验测到所要测特质的程度，等于有效变异占总变异的比例。",
        ]
        draft = ingest.to_draft(blocks, Path("教材.pdf"))
        self.assertIn("# 来源：教材.pdf", draft)
        self.assertIn("【掌握·难度的定义】", draft)
        self.assertIn("【了解·待标注】效度是指", draft)
        self.assertNotIn("【掌握·待标注】", draft)

    def test_ingest_txt_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.txt"
            src.write_text(
                "【理解·信度的定义】信度是测量结果的可靠性程度。\n\n"
                "区分度是项目区分受测者水平高低的程度，取值范围负一到正一。"
                * 3,
                encoding="utf-8",
            )
            out = Path(tmp) / "draft.txt"
            target = ingest.ingest(src, out)
            self.assertEqual(target, out)
            content = out.read_text(encoding="utf-8")
            self.assertIn("【理解·信度的定义】", content)
            self.assertIn("【了解·待标注】", content)

    def test_ingest_missing_file_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ExamRAGError):
                ingest.ingest(Path(tmp) / "nope.txt")

    def test_unsupported_extension_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.xlsx"
            src.write_text("x", encoding="utf-8")
            with self.assertRaises(ExamRAGError):
                ingest.ingest(src)

    def test_empty_document_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "empty.txt"
            src.write_text("短\n\n页\n", encoding="utf-8")
            with self.assertRaises(ExamRAGError):
                ingest.ingest(src)


if __name__ == "__main__":
    unittest.main()
