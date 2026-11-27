#!/usr/bin/env python3
"""Diagnose tools in the *current* execution environment; do not install software."""
import argparse
from pathlib import Path
import subprocess

from _common import (TOOL_NAMES, add_diagnostic, base_report, emit_report,
                     load_config, resolve_tool, bibliography_engine)

PACKAGES = ("ctexbook.cls", "fontspec.sty", "FandolSong-Regular.otf", "hyperref.sty",
            "algorithm.sty", "algpseudocode.sty", "listings.sty", "float.sty",
            "tabularx.sty", "longtable.sty", "caption.sty")


def main():
    p = argparse.ArgumentParser(description="检测 Python、LaTeX、PDF 工具及核心宏包；不安装或修改软件")
    p.add_argument("--mode", choices=("writing", "compile", "render", "full"), default="full")
    p.add_argument("--project", help="可选书籍工程；据 references.bib 和 book-config 推断需 BibTeX/Biber")
    p.add_argument("--tools-config", "--config", dest="config", help="共享 tools.json；省略则尝试系统默认路径")
    for name in TOOL_NAMES:
        p.add_argument("--" + name, help=f"指定 {name} 可执行文件绝对路径（优先于共享配置）")
    p.add_argument("--check-packages", action="store_true", help="使用 kpsewhich 额外检查 LaTeX 主要宏包")
    p.add_argument("--report", help="将结构化结果写入 JSON 文件")
    p.add_argument("--json", action="store_true", help="向标准输出打印 JSON")
    args = p.parse_args()
    report = base_report("check_environment", args.mode)
    try:
        config, source = load_config(args.config)
        report["config_file"] = str(source) if source else None
    except ValueError as exc:
        add_diagnostic(report, "error", "INVALID_CONFIG", str(exc))
        return emit_report(report, args.report, args.json)
    required = {"python"}
    if args.mode in ("compile", "full"):
        required.update(("xelatex", "latexmk"))
        if args.project:
            project = Path(args.project).expanduser().resolve()
            if not project.is_dir():
                add_diagnostic(report, "error", "INVALID_PROJECT", f"书籍工程目录不存在：{project}")
            else:
                bib_engine = bibliography_engine(project)
                if bib_engine:
                    required.add(bib_engine)
                    report["bibliography_backend_guess"] = bib_engine
    if args.mode in ("render", "full"):
        required.add("pdftoppm")
    report["tools"] = {}
    for name in TOOL_NAMES:
        info = resolve_tool(name, config, getattr(args, name))
        info["required_for_current_task"] = name in required
        report["tools"][name] = info
        if info["status"] != "ok":
            # A user-selected invalid absolute path is an error even for an optional tool.
            if info["source"] != "自动检测":
                add_diagnostic(report, "error", "INVALID_EXPLICIT_TOOL", f"{name}: {info['message']}", hint=info["suggestion"])
            elif name in required:
                add_diagnostic(report, "error", "MISSING_REQUIRED_TOOL", f"{name}: {info['message']}", hint=info["suggestion"])
            else:
                add_diagnostic(report, "info", "OPTIONAL_TOOL_NOT_FOUND", f"{name}: {info['message']}", hint=info["suggestion"])
    if args.check_packages and args.mode in ("compile", "full"):
        kpse = report["tools"]["kpsewhich"]
        if kpse["status"] != "ok":
            add_diagnostic(report, "warning", "CANNOT_CHECK_PACKAGES", "缺少 kpsewhich，无法静态确认宏包；可尝试 XeLaTeX 编译诊断")
        else:
            report["latex_packages"] = {}
            for package in PACKAGES:
                try:
                    proc = subprocess.run([kpse["path"], package], capture_output=True,
                                          text=True, errors="replace", timeout=10)
                    found = proc.returncode == 0 and bool(proc.stdout.strip())
                except (OSError, subprocess.TimeoutExpired):
                    found = False
                report["latex_packages"][package] = found
                if not found:
                    add_diagnostic(report, "warning", "LATEX_PACKAGE_NOT_FOUND",
                                   f"宏包或字体支持文件 {package} 未找到；可能需要使用发行版包管理器补齐")
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
