"""Run: python -m unittest discover -s tests -v (from skill root). Standard library."""
import json
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from _common import latex_text, load_config, resolve_tool, safe_version, tex_uncommented
from check_project import run_checks
from init_book import render_main, validate_spec
from outline_approval import make_approval, effective_experiment_layout
from inspect_sources import inspect
from render_pdf import page_spec
from package_book import enumerate_files


class ToolPathTests(unittest.TestCase):
    def test_auto_python_works(self):
        result = resolve_tool("python", {})
        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["path"])

    def test_invalid_explicit_path_does_not_fall_back(self):
        result = resolve_tool("xelatex", {"xelatex": "/this/path/does/not/exist/xelatex"})
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["source"], "共享配置")

    def test_cli_overrides_config(self):
        result = resolve_tool("python", {"python": "/invalid"}, sys.executable)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["source"], "命令行配置")

    def test_explicit_config_missing_errors(self):
        with self.assertRaises(ValueError):
            load_config("/this/config/missing.json")

    def test_mixed_config(self):
        with tempfile.TemporaryDirectory() as d:
            config = Path(d) / "tools.json"
            config.write_text(json.dumps({"tools": {"python": sys.executable, "xelatex": "auto"}}))
            tools, _ = load_config(str(config))
            self.assertEqual(tools["xelatex"], "auto")
            self.assertEqual(resolve_tool("python", tools)["status"], "ok")


class TextAndSpecTests(unittest.TestCase):
    def test_latex_escape(self):
        self.assertEqual(latex_text("x_y & 10%"), r"x\_y \& 10\%")

    def test_tex_comment_escaped(self):
        self.assertEqual(tex_uncommented(r"\text{10\%} % note"), r"\text{10\%} ")

    def test_version(self):
        self.assertEqual(safe_version("1.9"), "v1.9")
        with self.assertRaises(ValueError):
            safe_version("../../evil")

    def test_unconfirmed_outline_rejected(self):
        with self.assertRaises(ValueError):
            validate_spec({"outline_confirmed": False})

    def test_verified_outline_structure(self):
        spec = {"outline_confirmed": True, "slug": "book", "title": "书",
                "title_candidates": ["书", "技术书", "论文精读"],
                "chapter_outline": [
                    {"chapter":"架构","sections":[{"title":"表示","summary":"数据表示与计算"}]},
                    {"chapter":"实验设置","sections":[{"title":"验证设置","summary":"数据与指标"}]}],
                "version": "1.0", "chapters": ["架构", "实验设置"],
                "papers": [{"title": "Title", "url": "https://example.org/paper"}]}
        slug, ver = validate_spec(spec)
        self.assertEqual((slug, ver), ("book", "v1.0"))
        template = (SCRIPTS.parent / "assets" / "templates" / "main.tex").read_text(encoding="utf-8")
        rendered = render_main(template, spec, spec["chapters"])
        self.assertIn(r"\PaperSource{Title}{https://example.org/paper}", rendered)

    def test_init_workspace_has_project_terminology_glossary(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            spec = root / "spec.json"
            content = {
                "outline_confirmed": True, "slug": "term_book", "title": "书",
                "title_candidates": ["书", "方法整理", "论文技术"],
                "chapter_outline": [
                    {"chapter":"核心方法","sections":[{"title":"计算过程","summary":"输入与核心机制"}]},
                    {"chapter":"实验设置","sections":[{"title":"测试设计","summary":"测试数据与指标"}]}],
                "version": "1.0", "chapters": ["核心方法", "实验设置"],
                "papers": [{"title": "Paper", "url": "https://example.org/paper"}]
            }
            spec.write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
            approval=root/'approval.json'
            approval.write_text(json.dumps(make_approval(content, '确认书名、目录、逐节大纲及集中实验布局'),ensure_ascii=False),encoding='utf-8')
            workdir = root / "workspace"
            result = subprocess.run([
                sys.executable, str(SCRIPTS / "init_book.py"),
                "--spec", str(spec), "--approval", str(approval), "--output-dir", str(root / "output"),
                "--workspace", str(workdir), "--json"
            ], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, msg=result.stderr + result.stdout)
            glossary = workdir / "terminology-glossary.md"
            self.assertTrue(glossary.exists())
            self.assertIn("项目术语表", glossary.read_text(encoding="utf-8"))

    def test_review_index_is_optional_and_template_has_conditional_include(self):
        template = (SCRIPTS.parent / "assets" / "templates" / "main.tex").read_text(encoding="utf-8")
        self.assertIn(r"\IfFileExists{review-index.tex}{\input{review-index.tex}}{}", template)
        self.assertIn("include_review_index", (SCRIPTS.parent / "assets" / "templates" / "book-spec.example.json").read_text(encoding="utf-8"))

    def test_page_spec(self):
        self.assertEqual(page_spec("1,3-5,3"), [1, 3, 4, 5])
        with self.assertRaises(ValueError):
            page_spec("0,3")
        with self.assertRaises(ValueError):
            page_spec("7-2")


class SourceAndPackageTests(unittest.TestCase):
    def test_scan_source_zip_without_extract(self):
        with tempfile.TemporaryDirectory() as d:
            archive = Path(d) / "paper.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("paper/main.tex", "\\includegraphics{fig/a}\n\\begin{equation}E=mc^2\\label{eq:energy}\\end{equation}\n")
                zf.writestr("paper/fig/a.png", b"not an actual image")
            report = inspect(archive)
            self.assertEqual(report["status"], "ok")
            self.assertGreaterEqual(report["counts"].get("figure", 0), 1)
            self.assertGreaterEqual(report["counts"].get("label", 0), 1)

    def test_scan_additional_figure_algorithm_environment_hints(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "p.tex").write_text(
                r"\begin{figure*}\input{figures/model}\end{figure*}"
                + "\n" + r"\begin{algorithm*}\end{algorithm*}", encoding="utf-8")
            report = inspect(Path(d))
            self.assertEqual(report["counts"].get("figure_environment"), 1)
            self.assertEqual(report["counts"].get("algorithm_variant"), 1)

    def test_scan_directory(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "p.tex").write_text(r"\begin{algorithm} \end{algorithm}", encoding="utf-8")
            report = inspect(Path(d))
            self.assertEqual(report["counts"].get("algorithm"), 1)

    def test_check_missing_reference_and_placeholder(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for f in ("main.tex", "style.tex", "cover.tex", "math_macros.tex"):
                (root / f).write_text("", encoding="utf-8")
            (root / "main.tex").write_text(r"\PaperSource{Paper}{https://example.org}" + "\n" + r"\ref{missing} 【填写内容】", encoding="utf-8")
            report = run_checks(root)
            codes = [x["code"] for x in report["diagnostics"]]
            self.assertIn("UNDEFINED_REFERENCE", codes)
            self.assertIn("UNFILLED_PLACEHOLDER", codes)

    def test_hyperref_bookmark_target_is_checked(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for f in ("style.tex", "cover.tex", "math_macros.tex"):
                (root / f).write_text("", encoding="utf-8")
            (root / "main.tex").write_text(
                r"\PaperSource{Paper}{https://example.org}"
                + "\n" + r"\include{chapters/chapter01}"
                + "\n" + r"\IfFileExists{review-index.tex}{\input{review-index.tex}}{}",
                encoding="utf-8")
            (root / "chapters").mkdir()
            (root / "chapters" / "chapter01.tex").write_text(
                r"\chapter{实验设置}\label{sec:valid}", encoding="utf-8")
            (root / "review-index.tex").write_text(
                r"\hyperref[eq:missing]{不存在的公式} "
                r"\hyperref[sec:valid]{存在的章节}", encoding="utf-8")
            report = run_checks(root)
            missing = [x for x in report["diagnostics"]
                       if x["code"] == "UNDEFINED_REFERENCE"]
            self.assertEqual(len(missing), 1)
            self.assertIn("eq:missing", missing[0]["message"])

    def test_package_omits_intermediate_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "main.tex").write_text("source", encoding="utf-8")
            (root / "main.pdf").write_bytes(b"PDF")
            (root / "main.aux").write_text("aux")
            (root / "figures").mkdir()
            (root / "figures" / "figure.pdf").write_bytes(b"FIGURE")
            names = [r.as_posix() for _, r in enumerate_files(root)]
            self.assertEqual(names, ["figures/figure.pdf", "main.tex"])

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "real.tex").write_text("test")
            try:
                (root / "link.tex").symlink_to(root / "real.tex")
            except (OSError, NotImplementedError):
                self.skipTest("This OS forbids symlinks")
            with self.assertRaises(ValueError):
                enumerate_files(root)


if __name__ == "__main__":
    unittest.main()
