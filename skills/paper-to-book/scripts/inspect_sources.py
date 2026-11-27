#!/usr/bin/env python3
"""Index structural LaTeX artifacts in a directory, .tex file or .zip source.

Inventory is NOT an interpretation, a verified technical conclusion, or a PDF parser.
"""
import argparse
from pathlib import Path
import re
import zipfile

from _common import add_diagnostic, base_report, emit_report, tex_uncommented

IMAGE_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg", ".webp"}
RULES = (
    ("figure", r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}"),
    ("label", r"\\label\{([^}]*)\}"),
    ("algorithm", r"\\begin\{(?:algorithm|algorithm2e|algorithmic)\}"),
    ("table", r"\\begin\{(?:table\*?|longtable|tabularx?)\}"),
    ("formula", r"\\begin\{(?:equation\*?|align\*?|gather\*?|multline\*?|flalign\*?|math)\}"),
    ("input", r"\\(?:input|include)\{([^}]*)\}"),
    ("citation", r"\\(?:cite\w*|bibliography|addbibresource)\{([^}]*)\}"),
)

# Supplemental structure hints. Existing rules and counts remain unchanged;
# a source inventory does not decide which material deserves inclusion.
RULES += (
    ("figure_environment", r"\\begin\{(?:figure\*?|wrapfigure|subfigure|tikzpicture)\}"),
    ("algorithm_variant", r"\\begin\{(?:algorithm\*|algorithmic\*|algpseudocode)\}"),
    ("graphics_alternative", r"\\(?:pgfimage|epsfig)\s*(?:\[[^\]]*\])?\{([^}]*)\}"),
)


def documents(root):
    """yield (display_name, text|None, suffix); do not extract ZIP files."""
    if root.is_file() and root.suffix.lower() == ".zip":
        with zipfile.ZipFile(root) as zf:
            for zinfo in zf.infolist():
                path = Path(zinfo.filename)
                if zinfo.is_dir() or path.is_absolute() or ".." in path.parts or zinfo.file_size > 30_000_000:
                    continue
                suffix = path.suffix.lower()
                if suffix == ".tex":
                    yield zinfo.filename, zf.read(zinfo).decode("utf-8-sig", errors="replace"), suffix
                elif suffix in IMAGE_SUFFIXES or suffix == ".bib":
                    yield zinfo.filename, None, suffix
    elif root.is_file() and root.suffix.lower() == ".tex":
        yield root.name, root.read_text(encoding="utf-8-sig"), ".tex"
    elif root.is_dir():
        for file in sorted(root.rglob("*")):
            if not file.is_file() or any(part.startswith(".") for part in file.relative_to(root).parts):
                continue
            suffix = file.suffix.lower()
            if suffix == ".tex":
                yield file.relative_to(root).as_posix(), file.read_text(encoding="utf-8-sig", errors="replace"), suffix
            elif suffix in IMAGE_SUFFIXES or suffix == ".bib":
                yield file.relative_to(root).as_posix(), None, suffix
    else:
        raise ValueError("来源必须是存在的 LaTeX 目录、.tex 文件或包含 LaTeX Source 的 .zip 文件")


def inspect(root):
    report = base_report("inspect_sources", root)
    report["items"] = []
    report["counts"] = {}
    num_tex = 0
    for name, raw, suffix in documents(root):
        if suffix in IMAGE_SUFFIXES:
            report["items"].append({"kind": "asset", "file": name})
            continue
        if suffix == ".bib":
            report["items"].append({"kind": "bibliography_file", "file": name})
            continue
        num_tex += 1
        for number, line in enumerate(raw.splitlines(), 1):
            content = tex_uncommented(line)
            for kind, pattern in RULES:
                for match in re.finditer(pattern, content):
                    entry = {"kind": kind, "file": name, "line": number}
                    if match.lastindex:
                        entry["value"] = match.group(1)
                    report["items"].append(entry)
    for item in report["items"]:
        kind = item["kind"]
        report["counts"][kind] = report["counts"].get(kind, 0) + 1
    if not num_tex:
        add_diagnostic(report, "warning", "NO_LATEX_SOURCE", "未找到 LaTeX 源文件；如只有 PDF，请使用阅读/视觉分析，不能假设结构盘点完整")
    else:
        report["tex_files_scanned"] = num_tex
        add_diagnostic(report, "info", "STRUCTURE_ONLY", "仅扫描源码结构与定位；结果不是已验证的技术内容，不能据此判断创新性或推导正确性")
    return report


def main():
    p = argparse.ArgumentParser(description="盘点论文 LaTeX Source 的图片、算法、公式、表格、引用及依赖")
    p.add_argument("--source", required=True, help="论文 LaTeX 目录、.tex 文件或 .zip")
    p.add_argument("--report", help="输出完整 JSON 素材清单")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    try:
        report = inspect(Path(args.source).expanduser().resolve())
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        report = base_report("inspect_sources", args.source)
        add_diagnostic(report, "error", "SOURCE_READ_FAILED", str(exc))
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
