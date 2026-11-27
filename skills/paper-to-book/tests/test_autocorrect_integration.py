"""Mocked integration tests: no upstream binary needed; no TeX source modified."""
from pathlib import Path
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "lint_chinese_prose.py"
spec = importlib.util.spec_from_file_location("lint_chinese_prose", SCRIPT)
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


class AutoCorrectIntegrationTest(unittest.TestCase):
    def test_platform_only_win_and_linux_64(self):
        self.assertEqual(lint.binary_path("win32", "AMD64").name, "autocorrect.exe")
        self.assertEqual(lint.binary_path("linux", "x86_64").name, "autocorrect")
        for system, cpu in (("darwin", "x86_64"), ("win32", "arm64"), ("linux", "aarch64")):
            with self.assertRaises(RuntimeError):
                lint.binary_path(system, cpu)

    def test_magic_check_and_missing_binary(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "autocorrect"
            with self.assertRaises(FileNotFoundError):
                lint.verify_binary(path, "linux")
            path.write_bytes(b"MZ-not-an-ELF")
            with self.assertRaises(RuntimeError):
                lint.verify_binary(path, "linux")
            path.write_bytes(b"\x7fELF-test")
            path.chmod(0o755)
            lint.verify_binary(path, "linux")

    def test_directory_scans_only_tex_and_skips_generated_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "chapter.tex").write_text("中文。", encoding="utf-8")
            (root / "notes.md").write_text("说明", encoding="utf-8")
            (root / "build").mkdir()
            (root / "build" / "skip.tex").write_text("跳过", encoding="utf-8")
            basedir, files = lint.files_to_lint(root)
            self.assertEqual(basedir, root)
            self.assertEqual([f.name for f in files], ["chapter.tex"])

    def test_tex_goes_directly_to_latex_parser_without_fix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = "公式 $x_t$ 和 \\ref{eq:test} 紧邻中文。\n"
            file = root / "chapter.tex"
            file.write_text(content, encoding="utf-8")
            binary = root / "autocorrect"
            seen = []
            def fake_run(cmd, cwd, timeout=90):
                seen.append((cmd, cwd))
                return subprocess.CompletedProcess(cmd, 1, '[{"line":1,"message":"space"}]', "")
            with mock.patch.object(lint, "run_command", fake_run):
                result = lint.lint_file(binary, file, root)
            self.assertEqual(result["status"], "issues")
            self.assertEqual(seen[0][0][-1], str(file))
            self.assertNotIn("--fix", seen[0][0])
            self.assertEqual(file.read_text(encoding="utf-8"), content)

    def test_read_only_report_when_executable_unavailable(self):
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch.object(lint, "VENDOR_ROOT", Path(temp)):
                report = lint.inspect(Path(temp))
            self.assertEqual(report["status"], "unavailable")
            self.assertEqual(report["files"], [])

    def test_unexpected_output_does_not_claim_clean(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            file = root / "x.tex"
            file.write_text("文本", encoding="utf-8")
            with mock.patch.object(lint, "run_command", return_value=subprocess.CompletedProcess([], 0, "unexpected", "")):
                result = lint.lint_file(root / "autocorrect", file, root)
            self.assertEqual(result["status"], "error")

    def test_issue_output_helper(self):
        self.assertFalse(lint.has_reported_issues([]))
        self.assertTrue(lint.has_reported_issues([{"message": "bad"}]))
        self.assertTrue(lint.has_reported_issues({"errors": 1}))
        self.assertFalse(lint.has_reported_issues({"errors": 0}))


    def test_real_v2163_json_schema_and_error_conditions(self):
        clean = {"count": 0, "messages": []}
        found = {"count": 1, "messages": [{"filepath": "x.tex", "lines": [
            {"l": 2, "c": 1, "new": "使用 Transformer。", "old": "使用Transformer。", "severity": 1}
        ], "error": ""}]}
        self.assertEqual(lint.classify_autocorrect_json(clean)[:2], ("ok", 0))
        self.assertEqual(lint.classify_autocorrect_json(found)[:2], ("issues", 1))
        self.assertTrue(lint.has_reported_issues(found))
        bad_cases = [
            {"count": 0, "messages": found["messages"]},
            {"count": 1, "messages": []},
            {"count": 0, "messages": [{"filepath": "x.tex", "lines": [], "error": "read failed"}]},
            {"count": "0", "messages": []},
            {"errors": 0},
            {"count": 0, "messages": [{"filepath": "x.tex", "lines": "not an array", "error": ""}]},
        ]
        for payload in bad_cases:
            with self.subTest(payload=payload):
                self.assertEqual(lint.classify_autocorrect_json(payload)[0], "error")

    def test_return_code_zero_can_still_have_issues(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            file = root / "x.tex"
            file.write_text("中文Transformer。\n", encoding="utf-8")
            output = json.dumps({"count": 1, "messages": [{"filepath": "x.tex", "lines": [
                {"l": 1, "c": 1, "new": "中文 Transformer。", "old": "中文Transformer。", "severity": 1}
            ], "error": ""}]})
            with mock.patch.object(lint, "run_command", return_value=subprocess.CompletedProcess([], 0, output, "")):
                response = lint.lint_file(root / "autocorrect", file, root)
            self.assertEqual(response["status"], "issues")
            self.assertEqual(response["issue_count"], 1)

    def test_failure_cannot_be_reported_as_clean(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            file = root / "x.tex"
            file.write_text("中文。\n", encoding="utf-8")
            for stdout, stderr, code in [
                ('{"count":0,"messages":[]}', "", 1),
                ('{"count":0,"messages":[]}', "read error", 0),
                ('Failed to read file: utf8 error\n{"count":0,"messages":[]}', "", 0),
                ('{"count":0,"messages":[]}', "", 2),
            ]:
                with self.subTest(stdout=stdout, stderr=stderr, code=code):
                    with mock.patch.object(lint, "run_command", return_value=subprocess.CompletedProcess([], code, stdout, stderr)):
                        response = lint.lint_file(root / "autocorrect", file, root)
                    self.assertEqual(response["status"], "error")

    def test_stderr_with_diagnostics_does_not_approve_lint(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            file = root / "x.tex"
            file.write_text("中文Transformer。\n", encoding="utf-8")
            output = json.dumps({"count": 1, "messages": [{"filepath": "x.tex", "lines": [
                {"l": 1, "c": 1, "new": "中文 Transformer。", "old": "中文Transformer。", "severity": 1}
            ], "error": ""}]})
            with mock.patch.object(lint, "run_command", return_value=subprocess.CompletedProcess([], 0, output, "read failed")):
                response = lint.lint_file(root / "autocorrect", file, root)
            self.assertEqual(response["status"], "error")

    def test_version_check_and_inspect_report(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "chapter.tex").write_text("正确文本。\n", encoding="utf-8")
            exe = root / "autocorrect"
            clean_json = '{"count":0,"messages":[]}'
            def fake_run(cmd, cwd, timeout=90):
                if "--version" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, "AutoCorrect 2.16.3\n", "")
                return subprocess.CompletedProcess(cmd, 0, clean_json, "")
            with mock.patch.object(lint, "binary_path", return_value=exe), \
                 mock.patch.object(lint, "verify_binary"), \
                 mock.patch.object(lint, "run_command", side_effect=fake_run):
                response = lint.inspect(root)
            self.assertEqual(response["status"], "ok")
            self.assertEqual(response["version_status"], "verified")
            self.assertEqual(response["summary"], {"checked": 1, "ok": 1, "issues": 0, "error": 0})

    def test_version_mismatch_is_not_approved(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "chapter.tex").write_text("正确文本。\n", encoding="utf-8")
            exe = root / "autocorrect"
            def fake_run(cmd, cwd, timeout=90):
                if "--version" in cmd:
                    return subprocess.CompletedProcess(cmd, 0, "AutoCorrect 2.16.4\n", "")
                self.fail("版本不匹配时不应执行并宣称格式检查完成")
            with mock.patch.object(lint, "binary_path", return_value=exe), \
                 mock.patch.object(lint, "verify_binary"), \
                 mock.patch.object(lint, "run_command", side_effect=fake_run):
                response = lint.inspect(root)
            self.assertEqual(response["status"], "error")
            self.assertEqual(response["version_status"], "mismatch")
            self.assertEqual(response["files"], [])
            self.assertIn("2.16.3", response["message"])

    def test_real_bundled_binary_if_available(self):
        # Optional true integration, without shipping/replacing the user's binary.
        # Set AUTOCORRECT_TEST_BINARY to an independently verified Windows/Linux
        # x64 executable; otherwise check the user's vendor location.
        supplied = os.environ.get("AUTOCORRECT_TEST_BINARY")
        try:
            executable = Path(supplied) if supplied else lint.binary_path()
            lint.verify_binary(executable)
        except (OSError, RuntimeError) as exc:
            self.skipTest(f"本机真实二进制不存在或不可执行：{exc}")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            v = lint.run_command([str(executable.resolve()), "--version"], cwd=root)
            self.assertEqual(v.returncode, 0)
            self.assertEqual(lint.autocorrect_version(v.stdout), lint.VERIFIED_AUTOCORRECT_VERSION)
            clean = root / "clean.tex"
            bad = root / "bad.tex"
            clean_text = "\\documentclass{article}\n\\begin{document}\n这是一个正常句子。\n\\end{document}\n"
            bad_text = "\\documentclass{article}\n\\begin{document}\n该模型使用Transformer，并通过 $x_t$ 与 \\ref{eq:test} 进行说明。\n\\end{document}\n"
            clean.write_text(clean_text, encoding="utf-8")
            bad.write_text(bad_text, encoding="utf-8")
            ok_result = lint.lint_file(executable.resolve(), clean, root)
            bad_result = lint.lint_file(executable.resolve(), bad, root)
            self.assertEqual(ok_result["status"], "ok", ok_result)
            self.assertEqual(bad_result["status"], "issues", bad_result)
            self.assertGreater(bad_result["issue_count"], 0)
            self.assertEqual(clean.read_text(encoding="utf-8"), clean_text)
            self.assertEqual(bad.read_text(encoding="utf-8"), bad_text)


if __name__ == "__main__":
    unittest.main()
