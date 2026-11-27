#!/usr/bin/env python3
"""Read-only Chinese typography lint using user-provided AutoCorrect binaries.

Only Windows x64 and Linux x64. .tex files are passed directly to AutoCorrect's
native LaTeX parser. We never use --fix, edit content, download, or use PATH.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

SKILL_ROOT = Path(__file__).resolve().parents[1]
VENDOR_ROOT = SKILL_ROOT / "vendor" / "autocorrect"
ALLOWED_SUFFIXES = {".tex", ".md", ".txt"}
VERIFIED_AUTOCORRECT_VERSION = "2.16.3"
VERSION_RE = re.compile(r"\bAutoCorrect\s+(\d+\.\d+\.\d+)\b", re.IGNORECASE)
EXCLUDED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", "vendor", "build", "_build", "out", "dist"}


def binary_path(system: str | None = None, machine: str | None = None) -> Path:
    system = sys.platform if system is None else system
    machine = platform.machine() if machine is None else machine
    arch = machine.lower()
    if arch not in {"amd64", "x86_64"}:
        raise RuntimeError(f"不支持的 CPU 架构：{machine}（仅 Windows/Linux x64）")
    if system == "win32":
        return VENDOR_ROOT / "windows-x64" / "autocorrect.exe"
    if system.startswith("linux"):
        return VENDOR_ROOT / "linux-x64" / "autocorrect"
    raise RuntimeError(f"不支持的操作系统：{system}（仅 Windows/Linux x64）")


def verify_binary(path: Path, system: str | None = None) -> None:
    system = sys.platform if system is None else system
    if path.is_symlink():
        raise RuntimeError(f"AutoCorrect 不允许使用符号链接：{path}")
    if not path.is_file():
        raise FileNotFoundError(f"未找到 Skill 内 AutoCorrect：{path}；参见 vendor/autocorrect/README.md")
    with path.open("rb") as f:
        signature = f.read(4)
    expected = b"MZ" if system == "win32" else b"\x7fELF"
    if not signature.startswith(expected):
        raise RuntimeError(f"AutoCorrect 可执行文件格式与平台不匹配：{path}")
    if system != "win32" and not os.access(path, os.X_OK):
        raise PermissionError(f"AutoCorrect 没有执行权限：{path}；请执行 chmod +x")


def files_to_lint(target: Path) -> tuple[Path, list[Path]]:
    if target.is_symlink():
        raise ValueError("检查目标不得是符号链接")
    target = target.absolute()
    if target.is_file():
        if target.suffix.lower() not in ALLOWED_SUFFIXES:
            raise ValueError("单文件仅支持 .tex/.md/.txt")
        return target.parent, [target]
    if not target.is_dir():
        raise FileNotFoundError(f"检查目标不存在：{target}")
    # Directory scans limit themselves to book sources; Markdown notes are not
    # silently included in a LaTeX delivery review.
    selected = []
    for file in sorted(target.rglob("*.tex")):
        if file.is_symlink() or not file.is_file():
            continue
        if set(file.relative_to(target).parts) & EXCLUDED_DIRS:
            continue
        selected.append(file)
    return target, selected


def run_command(command: list[str], cwd: Path, timeout: int = 90) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout, check=False)


def has_reported_issues(data: object) -> bool:
    """Best-effort detection; preserve upstream JSON verbatim for real review."""
    if isinstance(data, list):
        return bool(data)
    if isinstance(data, dict):
        # AutoCorrect 2.16.3 reports {"count": <number of files with
        # findings>, "messages": [{"lines": [...], "error": ""}, ...]}.
        count = data.get("count")
        if type(count) is int and count > 0:
            return True
        for key in ("errors", "warnings", "issues", "diagnostics", "messages", "results"):
            value = data.get(key)
            if isinstance(value, (list, dict)) and bool(value):
                return True
            if isinstance(value, int) and value > 0:
                return True
        for key in ("error_count", "warning_count", "total"):
            value = data.get(key)
            if isinstance(value, int) and value > 0:
                return True
    return False


def classify_autocorrect_json(data: object) -> tuple[str, int, str | None]:
    """Classify the *observed* AutoCorrect 2.16.3 --lint --format json schema.

    Returns (status, number_of_diagnostic_lines, reason). Unknown or contradictory
    output is an error, NEVER an empty/clean lint result. A legacy list of
    diagnostics remains supported for existing consumers/tests.
    """
    if isinstance(data, list):
        if any(not isinstance(item, dict) for item in data):
            return "error", 0, "列表式诊断包含非法元素"
        return ("issues" if data else "ok"), len(data), None
    if not isinstance(data, dict):
        return "error", 0, "AutoCorrect JSON 根节点不是对象"
    count, messages = data.get("count"), data.get("messages")
    if type(count) is not int or count < 0 or not isinstance(messages, list):
        return "error", 0, "未知 JSON 结构：缺少合法 count/messages 字段"
    diagnostic_lines = 0
    for group in messages:
        if not isinstance(group, dict) or not isinstance(group.get("lines"), list):
            return "error", diagnostic_lines, "messages 中存在无效项目或缺少 lines 数组"
        tool_error = group.get("error", "")
        if not isinstance(tool_error, str):
            return "error", diagnostic_lines, "messages.error 类型不正确"
        if tool_error.strip():
            return "error", diagnostic_lines, f"AutoCorrect 文件检查失败：{tool_error.strip()}"
        for issue in group["lines"]:
            if not isinstance(issue, dict):
                return "error", diagnostic_lines, "lines 中存在非对象诊断"
            # The v2.16.3 format reports line, column, old/new text, severity.
            if not all(key in issue for key in ("l", "c", "old", "new", "severity")):
                return "error", diagnostic_lines, "lines 中存在不完整诊断项"
            diagnostic_lines += 1
    if (count == 0 and diagnostic_lines != 0) or (count > 0 and diagnostic_lines == 0):
        return "error", diagnostic_lines, "count 与 messages[].lines 不一致"
    return ("issues" if diagnostic_lines else "ok"), diagnostic_lines, None


def autocorrect_version(output: str) -> str | None:
    match = VERSION_RE.search(output)
    return match.group(1) if match else None


def lint_file(executable: Path, file: Path, cwd: Path) -> dict:
    # Important: AutoCorrect gets the original .tex, not a .txt export, so it
    # retains native LaTeX parsing. Never add --fix here.
    command = [str(executable), "--lint", "--format", "json", str(file)]
    try:
        proc = run_command(command, cwd=cwd)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"file": str(file), "status": "error", "message": str(exc)}
    raw = proc.stdout.strip()
    try:
        diagnostics = json.loads(raw) if raw else None
    except json.JSONDecodeError:
        diagnostics = None
    if diagnostics is None:
        status, issue_count, reason = "error", 0, "AutoCorrect 未返回有效 JSON"
    else:
        status, issue_count, reason = classify_autocorrect_json(diagnostics)
    # v2.16.3 may return code 0 even when findings exist; return code alone
    # cannot indicate clean lint. Conversely, a nonzero code with zero findings
    # must NOT be reported as an ordinary formatting issue.
    if proc.returncode not in (0, 1) or (proc.returncode == 1 and status != "issues"):
        status = "error"
        reason = f"AutoCorrect 异常退出：{proc.returncode}"
    if proc.stderr.strip():
        status, reason = "error", "AutoCorrect 向 stderr 输出内容；需要人工确认工具是否执行完整"
    result = {"file": str(file), "status": status, "exit_code": proc.returncode,
              "diagnostics": diagnostics, "issue_count": issue_count,
              "raw_stdout": raw if diagnostics is None else None,
              "stderr": proc.stderr.strip()}
    if reason:
        result["message"] = reason
    return result


def inspect(target: Path) -> dict:
    result = {"tool": "AutoCorrect", "mode": "read-only-lint", "target": str(target),
              "status": "unavailable", "files": [], "tool_path": None,
              "tool_version": None, "verified_version": VERIFIED_AUTOCORRECT_VERSION,
              "version_status": "not_checked", "config": None,
              "platform": sys.platform, "architecture": platform.machine(),
              "summary": {"checked": 0, "ok": 0, "issues": 0, "error": 0},
              "note": "AutoCorrect 仅检查排版形式，不能代替分号语义、可读性与技术审校。"}
    try:
        executable = binary_path()
    except RuntimeError as exc:
        result["message"] = str(exc)
        return result
    try:
        verify_binary(executable)
    except (FileNotFoundError, PermissionError) as exc:
        result["message"] = str(exc)
        return result
    except (RuntimeError, OSError) as exc:
        result["status"], result["message"] = "error", str(exc)
        return result
    result["tool_path"] = str(executable)
    try:
        cwd, files = files_to_lint(target)
        if not files:
            raise ValueError("没有找到可检查的 .tex 文件；单文件也支持 .md/.txt")
        conf = cwd / ".autocorrectrc"
        result["config"] = str(conf) if conf.is_file() else "AutoCorrect built-in defaults (no project .autocorrectrc)"
        version = run_command([str(executable), "--version"], cwd=cwd)
        result["tool_version"] = (version.stdout or version.stderr).strip()
        if version.returncode != 0:
            raise RuntimeError(f"AutoCorrect 版本检查失败（退出码 {version.returncode}）：{result['tool_version']}")
        detected = autocorrect_version(result["tool_version"])
        if detected != VERIFIED_AUTOCORRECT_VERSION:
            result["version_status"] = "mismatch" if detected else "unknown"
            raise RuntimeError(
                f"当前仅验证 AutoCorrect {VERIFIED_AUTOCORRECT_VERSION}；"
                f"检测结果为 {result['tool_version'] or '空版本信息'}。"
                "请核对程序版本并做兼容性测试，不能将本次检查标为通过。"
            )
        result["version_status"] = "verified"
        result["files"] = [lint_file(executable, path, cwd) for path in files]
        for entry in result["files"]:
            result["summary"][entry["status"]] += 1
        result["summary"]["checked"] = len(result["files"])
        statuses = {x["status"] for x in result["files"]}
        result["status"] = "error" if "error" in statuses else "issues" if "issues" in statuses else "ok"
    except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        result["status"], result["message"] = "error", str(exc)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="使用 Skill 内 AutoCorrect 原生检查 .tex 中文排版，不自动修复")
    parser.add_argument("--target", required=True, type=Path, help="书籍工程目录或单个 .tex/.md/.txt 文件")
    parser.add_argument("--json", action="store_true", help="兼容统一脚本接口；默认即打印 JSON")
    parser.add_argument("--report", type=Path, help="输出 JSON 报告路径（只允许显式指定）")
    parser.add_argument("--fail-on-issues", action="store_true", help="发现排版问题时返回 1")
    args = parser.parse_args(argv)
    report = inspect(args.target)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["status"] in {"error", "unavailable"}:
        return 1
    return 1 if args.fail_on_issues and report["status"] == "issues" else 0


if __name__ == "__main__":
    sys.exit(main())
