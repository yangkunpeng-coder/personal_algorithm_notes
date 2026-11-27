#!/usr/bin/env python3
"""Read-only locator of potential AI Agent mistranslations in LaTeX prose.

This is deliberately NOT an automatic replacement or semantic judge.
"""
import argparse
from pathlib import Path
import re

from _common import add_diagnostic, base_report, emit_report, tex_uncommented

CANDIDATE = re.compile(r"(?:多代理|代理)(?:智能体|系统|机制|模型|框架|策略)?")


def run_checks(root: Path) -> dict:
    report = base_report("check_terminology", root)
    report["candidate_count"] = 0
    if not root.is_dir():
        add_diagnostic(report, "error", "PROJECT_NOT_FOUND", "书籍工程目录不存在")
        return report
    chapters = sorted((root / "chapters").glob("*.tex")) if (root / "chapters").is_dir() else []
    extras = [root / f for f in ("review-index.tex", "symbols.tex") if (root / f).is_file()]
    files = chapters + extras
    if not files:
        add_diagnostic(report, "warning", "NO_TEXT_FILES", "没有找到可审校的章节；不能宣称术语已核查")
    for file in files:
        try:
            lines = file.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeError) as exc:
            add_diagnostic(report, "error", "READ_FAILED", str(exc), str(file.relative_to(root)))
            continue
        for line_num, original in enumerate(lines, 1):
            line = tex_uncommented(original)
            # Suspicious words in inline code or URLs are still only candidates.
            for match in CANDIDATE.finditer(line):
                report["candidate_count"] += 1
                add_diagnostic(report, "warning", "AGENT_TRANSLATION_CANDIDATE",
                               f"检测到‘{match.group()}’；核实是否为 AI Agent 误译（若为 proxy 等合法语义，应记录例外）",
                               str(file.relative_to(root)), line_num,
                               "逐项对照原文及上下文；不得自动全文替换")
    report["semantic_review"] = "NEEDS_REVIEW" if report["candidate_count"] else "NOT_VERIFIED_BY_SCANNER"
    return report


def main():
    parser = argparse.ArgumentParser(description="只读定位 AI Agent 可能被误译成‘代理’的位置")
    parser.add_argument("--project", required=True)
    parser.add_argument("--report")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    return emit_report(run_checks(Path(args.project).expanduser().resolve()), args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
