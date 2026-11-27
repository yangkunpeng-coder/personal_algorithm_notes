"""Selected Figure/Algorithm static-coverage tests; no real-paper semantics implied."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check_core_materials import check
from outline_approval import make_approval


class CoreMaterialsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.book = self.root / "book"
        (self.book / "chapters").mkdir(parents=True)
        (self.book / "figures").mkdir()
        (self.book / "figures" / "arch.pdf").write_bytes(b"dummy")
        (self.book / "chapters" / "chapter01.tex").write_text(
            r"\begin{figure}[ht]" + "\n" + r"\includegraphics[width=.7\linewidth]{figures/arch.pdf}" + "\n"
            + r"\caption{架构图}\label{fig:arch}" + "\n" + r"\end{figure}" + "\n"
            + r"\begin{algorithm}" + "\n" + r"\caption{核心流程}\label{alg:core}" + "\n"
            + r"\begin{algorithmic}\State Compute\end{algorithmic}" + "\n" + r"\end{algorithm}", encoding="utf-8")
        (self.book / "main.tex").write_text(r"正文如图~\ref{fig:arch} 和算法~\ref{alg:core}。", encoding="utf-8")
        self.manifest = self.root / "selected-core-materials.json"

    def record(self, kind="figure", **extra):
        item = {"id": "P1-" + kind, "kind": kind, "source_locator": "Figure 2" if kind == "figure" else "Algorithm 1",
                "source_version": "v1", "why_selected": "展示核心机制", "book_file": "chapters/chapter01.tex",
                "book_label": "fig:arch" if kind == "figure" else "alg:core", "rights_review": "verified"}
        if kind == "figure":
            item["asset"] = "figures/arch.pdf"
        item.update(extra)
        return item

    def save(self, items, reviewed=True):
        self.manifest.write_text(json.dumps({"schema_version": 1, "selection_reviewed": reviewed,
                                              "selection_basis": "已核实并按信息增量筛选核心技术载体", "items": items}, ensure_ascii=False), encoding="utf-8")

    def test_init_book_workspace_auto_creates_selected_manifest(self):
        spec = self.root / "spec.json"
        content = {"outline_confirmed": True, "slug": "core_mat",
            "title": "核心素材测试", "version": "1.0", "chapters": ["核心方法", "实验设置"],
            "title_candidates": ["核心素材测试", "方法讲解", "技术学习"],
            "chapter_outline": [
              {"chapter": "核心方法", "sections": [{"title": "主要机制", "summary": "核心素材与计算"}]},
              {"chapter": "实验设置", "sections": [{"title": "实验条件", "summary": "评价指标与测试方法"}]}],
            "papers": [{"title":"Paper", "url":"https://example.org/paper"}]}
        spec.write_text(json.dumps(content,ensure_ascii=False), encoding="utf-8")
        approval = self.root / 'approval.json'
        approval.write_text(json.dumps(make_approval(content, '确认书名、逐节大纲、目录和集中实验'),ensure_ascii=False),encoding='utf-8')
        workspace = self.root / "workspace"
        proc = subprocess.run([sys.executable, str(SCRIPTS / "init_book.py"),
            "--spec", str(spec), "--approval", str(approval), "--output-dir", str(self.root / "output"),
            "--workspace", str(workspace)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        manifest = json.loads((workspace / "selected-core-materials.json").read_text(encoding="utf-8"))
        self.assertIs(manifest["selection_reviewed"], False)
        self.assertEqual(manifest["items"], [])

    def test_selected_figure_and_algorithm_placed_and_referenced(self):
        self.save([self.record(), self.record("algorithm")])
        r = check(self.book, self.manifest)
        self.assertEqual(r["status"], "ok", r["diagnostics"])
        self.assertEqual(r["selected_count"], 2)

    def test_missing_narrative_reference_not_pass(self):
        self.save([self.record("algorithm")])
        (self.book / "main.tex").write_text("只有正文内容，无算法引用", encoding="utf-8")
        r = check(self.book, self.manifest)
        self.assertEqual(r["status"], "issues")
        self.assertIn("MISSING_NARRATIVE_REFERENCE", [d["code"] for d in r["diagnostics"]])

    def test_missing_or_wrong_environment_label_not_pass(self):
        self.save([self.record(book_label="fig:no_such_label")])
        r = check(self.book, self.manifest)
        self.assertEqual(r["status"], "issues")
        self.assertIn("MISSING_OR_DUPLICATE_ENV_LABEL", [d["code"] for d in r["diagnostics"]])

    def test_missing_figure_asset_not_pass(self):
        self.save([self.record(asset="figures/missing.pdf")])
        r = check(self.book, self.manifest)
        self.assertIn("MISSING_ASSET", [d["code"] for d in r["diagnostics"]])

    def test_unreviewed_empty_selection_cannot_pass(self):
        self.save([], reviewed=False)
        self.assertEqual(check(self.book, self.manifest)["status"], "not_run")

    def test_reviewed_empty_selection_is_allowed(self):
        self.save([])
        result = check(self.book, self.manifest)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["selected_count"], 0)

    def test_rights_pending_must_be_reviewed(self):
        self.save([self.record(rights_review="pending")])
        self.assertEqual(check(self.book, self.manifest)["status"], "issues")

    def test_manifest_path_escape_rejected(self):
        self.save([self.record(book_file="../other.tex")])
        result = check(self.book, self.manifest)
        self.assertIn("INVALID_BOOK_PATH", [d["code"] for d in result["diagnostics"]])

    def test_cli_exit_code_and_json_report(self):
        self.save([self.record()])
        report_path = self.root / "report.json"
        proc = subprocess.run([sys.executable, str(SCRIPTS / "check_core_materials.py"),
                               "--book", str(self.book), "--manifest", str(self.manifest),
                               "--report", str(report_path), "--json"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 0, proc.stdout+proc.stderr)
        self.assertEqual(json.loads(report_path.read_text(encoding="utf-8"))["status"], "ok")


    def test_missing_included_graphic_without_asset_field(self):
        item = self.record()
        item.pop("asset")
        self.save([item])
        (self.book / "figures" / "arch.pdf").unlink()
        r = check(self.book, self.manifest)
        self.assertIn("MISSING_INCLUDED_GRAPHIC", [d["code"] for d in r["diagnostics"]])

    def test_duplicate_labels_in_different_float_environments(self):
        self.save([self.record()])
        (self.book / "chapters" / "chapter02.tex").write_text(
            r"\begin{figure}\includegraphics{figures/arch.pdf}\label{fig:arch}\end{figure}", encoding="utf-8")
        r = check(self.book, self.manifest)
        self.assertIn("DUPLICATE_BOOK_LABEL", [d["code"] for d in r["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
