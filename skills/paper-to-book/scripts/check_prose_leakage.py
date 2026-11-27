#!/usr/bin/env python3
"""Read-only screening for internal research/writing narration leaking into book prose."""
import argparse
from pathlib import Path
import re

from _common import add_diagnostic, base_report, emit_report, tex_uncommented

SUSPICIOUS = {
    "SOURCE_FILE_NARRATION": re.compile(r"(?:依据|根据|参照|来自|查阅)[^。；\n]{0,50}?(?:paper|main|source)[.]tex", re.I),
    "AUTHOR_PROCESS_NARRATION": re.compile(r"(?:本书|本章|本节)(?:不为|不会|仅保留|只保留|选择保留|不编造|不展开)"),
    "READER_INSTRUCTION": re.compile(r"(?:读者应|读者需要|阅读时应|复习时可|学习论文中的)"),
    "REPOSITORY_NEWS": re.compile(r"(?:当前|如今|目前)[^。；\n]{0,30}(?:官方项目|公开项目|GitHub|仓库)[^。；\n]{0,50}(?:迭代|产品阶段|后续版本|新版本|新增功能)"),
    "AUDIT_NARRATION": re.compile(r"(?:论文源码|源文件)[^。；\n]{0,45}(?:没有|缺少|无法)[^。；\n]{0,40}(?:实验|独立复核|验证)"),
}


def run_checks(root: Path) -> dict:
    report = base_report("check_prose_leakage", root)
    report["candidate_count"] = 0
    if not root.is_dir():
        add_diagnostic(report, "error", "PROJECT_NOT_FOUND", "书籍工程目录不存在")
        return report
    chapters = sorted((root / "chapters").glob("*.tex")) if (root / "chapters").is_dir() else []
    if not chapters:
        add_diagnostic(report, "warning", "NO_CHAPTERS", "没有找到章节文件；无法完成正文准入检查")
    for file in chapters:
        try:
            lines = file.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeError) as exc:
            add_diagnostic(report, "error", "READ_FAILED", str(exc), file.relative_to(root).as_posix())
            continue
        for line_num, original in enumerate(lines, 1):
            line = tex_uncommented(original)
            for code, pattern in SUSPICIOUS.items():
                if pattern.search(line):
                    report["candidate_count"] += 1
                    add_diagnostic(report, "warning", code,
                                   "正文疑似包含来源核验、写作决策、项目动态或阅读指导；按核心技术相关性判断保留／合并／删除",
                                   file.relative_to(root).as_posix(), line_num,
                                   "仅定位候选，正式引用、技术限制等合理表达应保留")
    report["semantic_review"] = "NEEDS_REVIEW" if report["candidate_count"] else "NOT_VERIFIED_BY_SCANNER"
    return report


def main():
    p = argparse.ArgumentParser(description="只读检查技术书稿的内部来源／写作过程语句")
    p.add_argument("--project", required=True)
    p.add_argument("--report")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    return emit_report(run_checks(Path(args.project).expanduser().resolve()), args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
