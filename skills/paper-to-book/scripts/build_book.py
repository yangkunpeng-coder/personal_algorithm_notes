#!/usr/bin/env python3
"""Run latexmk against an existing book project using externally installed tools."""
import argparse
from pathlib import Path
import re
import subprocess

from _common import (add_diagnostic, base_report, emit_report, load_config,
                     resolve_tool, tool_env_with_paths, bibliography_engine)


def main():
    p = argparse.ArgumentParser(description="调用本地 latexmk + XeLaTeX 编译书稿并记录日志；不自动安装软件")
    p.add_argument("--project", required=True)
    p.add_argument("--main", default="main.tex", help="主文件，必须位于书籍项目内")
    p.add_argument("--tools-config", "--config", dest="config")
    for name in ("xelatex", "latexmk", "bibtex", "biber"):
        p.add_argument("--" + name, help=f"覆盖 {name} 路径")
    p.add_argument("--timeout", type=int, default=300, help="编译超时秒数")
    p.add_argument("--report")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    root = Path(args.project).expanduser().resolve()
    report = base_report("build_book", root)
    try:
        source = (root / args.main).resolve()
        if not root.is_dir() or not source.is_file() or root not in source.parents:
            raise ValueError("书籍目录或主文件不存在，或主文件位于书籍目录外")
        config, config_file = load_config(args.config)
        report["config_file"] = str(config_file) if config_file else None
        tools = {name: resolve_tool(name, config, getattr(args, name))
                 for name in ("xelatex", "latexmk", "bibtex", "biber")}
        report["tools"] = tools
        required = {"xelatex", "latexmk"}
        bib_engine = bibliography_engine(root)
        if bib_engine:
            required.add(bib_engine)
            report["bibliography_backend_guess"] = bib_engine
        for name in ("xelatex", "latexmk", "bibtex", "biber"):
            info = tools[name]
            if info["status"] != "ok" and (name in required or info["source"] != "自动检测"):
                add_diagnostic(report, "error", "MISSING_OR_INVALID_COMPILE_TOOL", f"{name}: {info['message']}", hint=info["suggestion"])
        if report["status"] == "error":
            return emit_report(report, args.report, args.json)
        if args.timeout <= 0:
            raise ValueError("--timeout 必须为正整数")
        command = [tools["latexmk"]["path"], "-xelatex", "-interaction=nonstopmode",
                   "-halt-on-error", "-file-line-error", source.name]
        report["command"] = command
        # Prepend resolved executable directories; latexmk will invoke the selected XeLaTeX,
        # BibTeX or Biber by name. Do not mutate system PATH.
        env = tool_env_with_paths(tools["xelatex"], tools["bibtex"], tools["biber"], tools["latexmk"])
        logpath = root / "paper-to-book-build.log"
        try:
            proc = subprocess.run(command, cwd=str(root), env=env, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  errors="replace", timeout=args.timeout)
            output = proc.stdout or ""
            logpath.write_text(output, encoding="utf-8")
            report["log"] = str(logpath)
            report["exit_code"] = proc.returncode
            pdf = source.with_suffix(".pdf")
            if proc.returncode or not pdf.is_file() or not pdf.stat().st_size:
                for missing in sorted(set(re.findall(r"(?:LaTeX Error: )?File [`']([^`']+\.(?:sty|cls|def|fd))[\u2019'] not found", output, re.I))):
                    add_diagnostic(report, "error", "MISSING_LATEX_PACKAGE", f"缺少 LaTeX 文件或宏包：{missing}",
                                   hint="请使用已安装的 TeX Live/MiKTeX 包管理器补齐对应宏包；不用重装全部发行版")
                if re.search(r"(?:biber|bibtex).*?(?:not found|not recognized|no such file|failed)", output, re.I | re.S):
                    add_diagnostic(report, "warning", "BIB_TOOL_PROBLEM", "可能缺少所需 BibTeX/Biber 工具或文献配置不匹配，请检查完整编译日志")
                add_diagnostic(report, "error", "COMPILE_FAILED", "latexmk 未成功生成 PDF；请查看完整编译日志", str(logpath))
            else:
                report["pdf"] = str(pdf)
                report["pdf_bytes"] = pdf.stat().st_size
            issue_patterns = (
                (r"(?:LaTeX Warning:.*(?:undefined|multiply defined)|Reference .* undefined)", "LATEX_REFERENCE_WARNING"),
                (r"Overfull \\hbox[^\n]*", "OVERFULL_HBOX"),
                (r"Citation .* undefined", "UNDEFINED_CITATION"),
            )
            for pat, code in issue_patterns:
                matches = re.findall(pat, output, re.I)
                if matches:
                    add_diagnostic(report, "warning", code, f"编译日志检测到 {len(matches)} 处相关警告，须核查：{str(matches[0])[:170]}")
            if proc.returncode == 0:
                add_diagnostic(report, "info", "COMPILED_NOT_REVIEWED", "PDF 生成不等于技术、来源或视觉排版审校通过")
        except subprocess.TimeoutExpired as exc:
            partial = exc.stdout or b""
            if isinstance(partial, bytes):
                partial = partial.decode("utf-8", errors="replace")
            logpath.write_text(partial, encoding="utf-8")
            report["log"] = str(logpath)
            add_diagnostic(report, "error", "BUILD_TIMEOUT", f"编译超过 {args.timeout} 秒，日志已保留")
    except (ValueError, OSError) as exc:
        add_diagnostic(report, "error", "BUILD_FAILED", str(exc))
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
