"""最终报告图文版（Docs/report/build_report.py）：插图锚点都能在 Result.md 中找到、图号连续、图片都存在。

Result.md 改动后若这里失败，说明某个插图锚点的文字被改掉了：按报错更新 build_report.py 的 INSERTS，
再运行 python Docs/report/build_report.py 重新生成图文版。不需要 Chrome 与 PySide6。
"""

import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("build_report", ROOT / "Docs" / "report" / "build_report.py")
report = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(report)


class ReportTests(unittest.TestCase):
    def test_inserts_match_result_md(self):
        """每处插图都能定位；图号从 1 连续编排，图片文件都存在，没有未替换的占位符。"""
        markdown, figures = report.assemble(report.SOURCE.read_text(encoding="utf-8"), "../")
        self.assertEqual(len({fig.key for fig in figures}), len(figures))
        for fig in figures:
            self.assertTrue((report.HERE / fig.src).is_file(), fig.src)
        numbers = [int(n) for n in re.findall(r"^\*\*图 (\d+)\*\*", markdown, re.M)]
        self.assertEqual(numbers, list(range(1, len(figures) + 1)))
        self.assertNotIn("{fig", markdown)
        self.assertIn("](../ext/experiment-plan.md)", markdown)   # 相对链接改到 Docs/report/ 下

    def test_inserts_match_final_report_md(self):
        """英文版（Final_report.md）同样检查；路线图使用英文标题的 *_en.png。"""
        edition = report.EDITIONS["en"]
        markdown, figures = report.assemble(edition.source.read_text(encoding="utf-8"), "../", edition)
        zh_keys = {item.key for insert in report.EDITIONS["zh"].inserts for item in insert.items
                   if isinstance(item, report.Fig)}
        # 与中文版插图相同，只是没有中文的结果表格截图附录
        self.assertEqual({fig.key for fig in figures}, zh_keys - {"table_basic", "table_x1", "table_x2", "table_x3"})
        for fig in figures:
            self.assertTrue((report.HERE / fig.src).is_file(), fig.src)
            if fig.src.startswith("figures/routes_"):
                self.assertTrue(fig.src.endswith("_en.png"), fig.src)
        numbers = [int(n) for n in re.findall(r"^\*\*Figure (\d+)\*\*", markdown, re.M)]
        self.assertEqual(numbers, list(range(1, len(figures) + 1)))
        self.assertNotIn("{fig", markdown)
        self.assertNotIn("图", markdown)
        self.assertIn("](../ext/experiment-plan.md)", markdown)

    def test_escape_letter_stars(self):
        """A*、D* 的星号被转义，代码、粗体结尾与期刊名斜体不受影响。"""
        self.assertEqual(report.escape_letter_stars("**发现 3　重复 A* 更快**，D* Lite"),
                         "**发现 3　重复 A\\* 更快**，D\\* Lite")
        for text in ("`A*`", "**重复 A***", "*Artificial Intelligence*", "```\nA* x\n```"):
            self.assertEqual(report.escape_letter_stars(text), text)


if __name__ == "__main__":
    unittest.main()
