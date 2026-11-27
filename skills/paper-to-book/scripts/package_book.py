#!/usr/bin/env python3
"""Package a clean self-contained source ZIP; optionally compile it after clean extraction."""
import argparse
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from _common import add_diagnostic, base_report, emit_report
from check_project import run_checks

ARTIFACT_SUFFIXES = {".aux", ".log", ".fls", ".fdb_latexmk", ".xdv", ".toc", ".out",
                     ".blg", ".bbl", ".bcf", ".run.xml", ".synctex.gz", ".lof", ".lot",
                     ".nav", ".snm", ".dvi", ".ps", ".tmp"}
EXCLUDED_DIRS = {"__pycache__", ".git", ".pytest_cache", ".venv", "venv", "node_modules", ".mypy_cache"}


def ignore_file(rel):
    if any(x in EXCLUDED_DIRS or x.startswith(".ptb-") for x in rel.parts[:-1]):
        return True
    name = rel.name.lower()
    if name.startswith(".") or name == "paper-to-book-build.log":
        return True
    return any(name.endswith(suffix) for suffix in ARTIFACT_SUFFIXES) or (len(rel.parts) == 1 and name == "main.pdf")


def enumerate_files(root):
    files = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if path.is_symlink():
            raise ValueError(f"项目中存在符号链接，交付前必须转为明确的普通文件：{relative}")
        if not path.is_file() or ignore_file(relative):
            continue
        files.append((path, relative))
    return files


def main():
    p = argparse.ArgumentParser(description="安全打包独立 LaTeX 书籍项目；默认验证干净解压后可编译")
    p.add_argument("--project", required=True)
    p.add_argument("--output-dir", required=True, help="交付 ZIP / PDF 的目标目录")
    p.add_argument("--tools-config", "--config", dest="config")
    p.add_argument("--skip-verify", action="store_true", help="环境不能编译时仅打包源码；报告未完成验证")
    p.add_argument("--report")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    report = base_report("package_book", args.project)
    try:
        root = Path(args.project).expanduser().resolve()
        outdir = Path(args.output_dir).expanduser().resolve()
        if not root.is_dir():
            raise ValueError("项目目录不存在")
        if not re.fullmatch(r"[a-z0-9_]+_v\d+\.\d+", root.name):
            raise ValueError("工程根目录必须为 slug_v1.0 形式（英文小写、数字、下划线）")
        if outdir == root or root in outdir.parents:
            raise ValueError("输出目录必须位于书籍源码目录之外")
        zip_dest = outdir / (root.name + ".zip")
        pdf_dest = outdir / (root.name + ".pdf")
        if zip_dest.exists() or (not args.skip_verify and pdf_dest.exists()):
            raise ValueError("目标 ZIP/PDF 已存在，默认禁止覆盖；请更换交付目录或文件版本")
        check = run_checks(root)
        report["static_check_status"] = check["status"]
        for d in check["diagnostics"]:
            if d["severity"] == "error":
                add_diagnostic(report, "error", "SOURCE_PROJECT_INVALID", f"{d['code']}: {d['message']}", d.get("file"), d.get("line"))
        if report["status"] == "error":
            return emit_report(report, args.report, args.json)
        files = enumerate_files(root)
        if not files:
            raise ValueError("项目中没有可打包文件")
        outdir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="ptb-package-") as tmp:
            tmpdir = Path(tmp)
            zip_temp = tmpdir / (root.name + ".zip")
            with zipfile.ZipFile(zip_temp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=7) as zf:
                for file, rel in files:
                    arcname = PurePosixPath(root.name, *rel.parts).as_posix()
                    zf.write(file, arcname)
            with zipfile.ZipFile(zip_temp) as zf:
                if zf.testzip() is not None:
                    raise ValueError("ZIP CRC 验证失败")
                entries = zf.namelist()
                if any(PurePosixPath(entry).is_absolute() or ".." in PurePosixPath(entry).parts or
                       PurePosixPath(entry).parts[0] != root.name for entry in entries):
                    raise ValueError("ZIP 包含不安全路径")
                clean_dir = tmpdir / "clean"
                zf.extractall(clean_dir)
            pdf_verified = None
            if not args.skip_verify:
                script = Path(__file__).resolve().parent / "build_book.py"
                command = [sys.executable, str(script), "--project", str(clean_dir / root.name), "--json"]
                if args.config:
                    command += ["--tools-config", args.config]
                proc = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=420)
                if proc.returncode != 0:
                    add_diagnostic(report, "error", "CLEAN_COMPILE_FAILED",
                                   "干净解压后独立编译失败；可能缺少环境、宏包或源码依赖", hint=proc.stdout[-1400:] or proc.stderr[-1000:])
                    return emit_report(report, args.report, args.json)
                pdf_verified = clean_dir / root.name / "main.pdf"
                if not pdf_verified.is_file():
                    raise ValueError("独立编译没有产生 main.pdf")
                report["clean_compile_verified"] = True
            else:
                report["clean_compile_verified"] = False
                add_diagnostic(report, "warning", "VERIFICATION_SKIPPED", "用户明确跳过独立编译；只交付源码 ZIP，不能宣称 PDF 或源码编译已验证")
            shutil.copy2(zip_temp, zip_dest)
            report["zip"] = str(zip_dest)
            report["source_files"] = len(files)
            if pdf_verified:
                shutil.copy2(pdf_verified, pdf_dest)
                report["pdf"] = str(pdf_dest)
    except (OSError, ValueError, subprocess.TimeoutExpired, zipfile.BadZipFile) as exc:
        add_diagnostic(report, "error", "PACKAGE_FAILED", str(exc))
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
