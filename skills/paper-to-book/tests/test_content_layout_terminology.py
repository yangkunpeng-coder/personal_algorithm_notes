"""Regression tests for experiment layout, cover and read-only prose/term scans."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_project import run_checks as check_project
from check_terminology import run_checks as check_terms
from check_prose_leakage import run_checks as check_prose
from init_book import validate_spec, render_main
from outline_approval import make_approval, effective_experiment_layout


def spec(papers=2, mode="final_chapter"):
    chapters = ["论文甲", "实验设置"] if mode == "final_chapter" else ["论文甲", "论文乙"]
    return {
        "outline_confirmed": True, "slug": "ab", "title": "智能体方法", "author": "测试作者",
        "title_candidates": ["智能体方法", "记忆机制", "论文技术"],
        "chapter_outline": [{"chapter": c, "sections": [{"title": "技术与设置", "summary": "已确认的核心要点"}]} for c in chapters],
        "version": "1.0", "experiment_layout": mode,
        "chapters": chapters,
        "papers": [{"title": str(i), "url": "https://example.org/p"} for i in range(papers)]
    }


class NewLayoutTests(unittest.TestCase):
    def test_default_layout_backward_compat(self):
        old = spec()
        del old["experiment_layout"]
        validate_spec(old)

    def test_per_paper_one_chapter_per_paper(self):
        validate_spec(spec(mode="per_paper"))
        for bad in (spec(papers=1, mode="per_paper"),
                    {**spec(mode="per_paper"), "chapters": ["论文甲", "实验设置"]},
                    {**spec(mode="per_paper"), "chapters": ["论文甲"]},
                    {**spec(), "experiment_layout": "other"}):
            with self.assertRaises(ValueError):
                validate_spec(bad)

    def test_author_configured_and_rendered(self):
        template = (ROOT / "assets" / "templates" / "main.tex").read_text(encoding="utf-8")
        self.assertIn(r"\newcommand{\BookAuthor}{测试作者}", render_main(template, spec(), []))

    def test_real_init_and_project_check(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            src = root / "spec.json"
            book_spec = spec(mode="per_paper")
            src.write_text(json.dumps(book_spec, ensure_ascii=False), encoding="utf-8")
            approval = root / 'approval.json'
            approval.write_text(json.dumps(make_approval(book_spec, '确认书名目录逐节大纲和逐篇实验'), ensure_ascii=False), encoding='utf-8')
            proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "init_book.py"),
                "--spec", str(src), "--approval", str(approval), "--output-dir", str(root), "--json"],
                text=True, capture_output=True, encoding="utf-8")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            dest = root / "ab_v1.0"
            self.assertEqual(json.loads((dest / "book-layout.json").read_text())['experiment_layout'], 'per_paper')
            self.assertIn('作者：', (dest / 'cover.tex').read_text(encoding='utf-8'))
            self.assertIn('测试作者', (dest / 'main.tex').read_text(encoding='utf-8'))
            codes = [x['code'] for x in check_project(dest)['diagnostics']]
            self.assertNotIn('EXPERIMENT_LAST_CHAPTER', codes)
            self.assertNotIn('BOOK_AUTHOR_MISSING', codes)
            self.assertNotIn('COVER_AUTHOR_LABEL_MISSING', codes)
            (dest / 'cover.tex').write_text('无作者标注', encoding='utf-8')
            self.assertIn('COVER_AUTHOR_LABEL_MISSING', [x['code'] for x in check_project(dest)['diagnostics']])


class ReadOnlyScanningTests(unittest.TestCase):
    def test_agent_mistranslation_flagged_but_proxy_not_rewritten(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'chapters';folder.mkdir()
            f=folder/'chapter01.tex'
            original='智能体调用代理服务器。\n多代理系统通过通信协作。\n% 注释：代理\n'
            f.write_text(original, encoding='utf-8')
            report=check_terms(Path(d))
            self.assertEqual(report['candidate_count'], 2)
            self.assertEqual(f.read_text(encoding='utf-8'), original)

    def test_prose_leakage_candidates_and_keep_technical_prose(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'chapters'/'chapter01.tex';f.parent.mkdir()
            text='依据paper.tex中的定义。\n读者应把MemCube理解为容器。\n本书不为它编造实验设置。\nMemCube存储记忆内容与管理元信息。\n'
            f.write_text(text,encoding='utf-8')
            report=check_prose(Path(d))
            self.assertGreaterEqual(report['candidate_count'], 3)
            self.assertEqual(f.read_text(encoding='utf-8'), text)

    def test_project_glossary_has_active_global_preference(self):
        template=(ROOT/'assets/templates/terminology-glossary.md').read_text(encoding='utf-8')
        self.assertIn('无需手动激活即可生效',template)
        self.assertIn('G001',template)
        self.assertIn('G002',template)


if __name__=='__main__': unittest.main()
