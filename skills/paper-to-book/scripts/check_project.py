#!/usr/bin/env python3
"""Conservative, read-only project checks. Warn; do not rewrite prose or math."""
import argparse
import json
from pathlib import Path
import re

from _common import add_diagnostic, base_report, emit_report, read_tex

FILE_COMMAND = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
GRAPH_COMMAND = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\s*\{([^}]+)\}")
LABEL_COMMAND = re.compile(r"\\label\s*\{([^}]+)\}")
REF_COMMAND = re.compile(r"\\(?:ref|eqref|pageref|autoref|nameref|cref|Cref)\s*\{([^}]+)\}")
HYPERREF_COMMAND = re.compile(r"\\hyperref\s*\[([^]]+)\]\s*\{")
PATH_IN_PROSE = re.compile(r"(?:[\w.-]+/){2,}[\w.-]+\.(?:py|cpp|c|h|js|ts|rs)\b")
IMAGE_EXT = (".pdf", ".png", ".jpg", ".jpeg", ".eps")


def _pos(path, root):
    return path.relative_to(root).as_posix()


def run_checks(root):
    report = base_report("check_project", root)
    if not root.is_dir():
        add_diagnostic(report, "error", "PROJECT_NOT_FOUND", "书籍工程目录不存在")
        return report
    main = root / "main.tex"
    for name in ("main.tex", "style.tex", "math_macros.tex", "cover.tex"):
        if not (root / name).is_file():
            add_diagnostic(report, "error", "MISSING_CORE_FILE", f"缺少必须文件 {name}", name)
    if not main.exists():
        return report
    files = [p for p in root.rglob("*.tex") if p.is_file()]
    report["tex_file_count"] = len(files)
    labels = {}
    references = []
    all_contents = {}
    for file in files:
        rel = _pos(file, root)
        try:
            content = read_tex(file)
        except (UnicodeError, OSError) as exc:
            add_diagnostic(report, "error", "TEX_READ_FAILED", str(exc), rel)
            continue
        all_contents[rel] = content
        for index, line in enumerate(content.splitlines(), 1):
            if re.search(r"【[^】]+】", line):
                add_diagnostic(report, "error", "UNFILLED_PLACEHOLDER", "正文或配置含未替换的【...】占位符", rel, index)
            for m in LABEL_COMMAND.finditer(line):
                tag = m.group(1)
                if tag in labels:
                    add_diagnostic(report, "error", "DUPLICATE_LABEL", f"重复标签 {tag}；首次在 {labels[tag][0]}:{labels[tag][1]}", rel, index)
                else:
                    labels[tag] = (rel, index)
            for m in REF_COMMAND.finditer(line):
                references.append((m.group(1), rel, index))
            for m in HYPERREF_COMMAND.finditer(line):
                label = m.group(1).strip()
                # Literal labels are checked; dynamic macros are left to XeLaTeX.
                if not any(c in label for c in "\\{}#"):
                    references.append((label, rel, index))
            for m in FILE_COMMAND.finditer(line):
                target = m.group(1).strip()
                if "\\" in target or "#" in target:
                    continue  # dynamic/complex filename; leave to LaTeX
                dep = (file.parent / target)
                # TeX \input is relative to cwd (project root), not necessarily file.parent
                candidates = [dep, root / target, Path(str(dep) + ".tex"), root / (target + ".tex")]
                if not any(x.is_file() for x in candidates) and not re.search(r"\\IfFileExists\{" + re.escape(target) + r"\}", content):
                    add_diagnostic(report, "error", "MISSING_INPUT", f"\\input/\\include 目标不存在：{target}", rel, index)
            for m in GRAPH_COMMAND.finditer(line):
                name = m.group(1).strip()
                if "\\" in name or "#" in name:
                    continue
                candidates = [file.parent / name, root / name]
                if not Path(name).suffix:
                    candidates += [Path(str(candidate) + ext) for candidate in candidates for ext in IMAGE_EXT]
                if not any(candidate.is_file() for candidate in candidates):
                    add_diagnostic(report, "error", "MISSING_FIGURE", f"图片不存在：{name}", rel, index)
            if re.search(r"\\begin\{table\}(?!\[H\])", line):
                add_diagnostic(report, "warning", "TABLE_FLOAT_POSITION", "普通短表可能浮动；实验短表应使用 table[H]", rel, index)
            if r"\begin{lstlisting}" in line and "float=" in line:
                add_diagnostic(report, "warning", "CODE_FLOAT", "短代码浮动可能制造留白，建议使用 core-code.tex 非浮动方式", rel, index)
            if (r"\newpage" in line or r"\clearpage" in line) and not r"\let" in line:
                add_diagnostic(report, "warning", "EXPLICIT_PAGE_BREAK", "发现显式分页，请核实是否导致实验表一页一表", rel, index)
            if PATH_IN_PROSE.search(line) and not ("\\" in line and "{" in line):
                add_diagnostic(report, "warning", "POSSIBLE_SOURCE_TRACE", "发现疑似源码路径，检查是否为不必要的正文核查痕迹", rel, index)
        for table in re.finditer(r"\\begin\{table\}(?:\[[^]]*\])?(.*?)\\end\{table\}", content, re.S):
            block = table.group(1)
            caption = block.find(r"\caption")
            tabular = block.find(r"\begin{tabular")
            if caption >= 0 and tabular >= 0 and caption > tabular:
                line = content[:table.start()].count("\n") + 1
                add_diagnostic(report, "warning", "CAPTION_AFTER_TABLE", "表格标题应在表格内容上方并左对齐", rel, line)
    for tag, rel, line in references:
        if tag not in labels:
            add_diagnostic(report, "error", "UNDEFINED_REFERENCE", f"引用标签不存在：{tag}", rel, line)
    main_source = all_contents.get("main.tex", "")
    cover_source = all_contents.get("cover.tex", "")
    if not re.search(r"\\input\s*\{cover\.tex\}", main_source):
        add_diagnostic(report, "error", "COVER_NOT_LOADED", "main.tex 未调用 \\input{cover.tex}", "main.tex")
    if (root / "cover.tex").is_file():
        if not re.search(r"作者\s*：\s*\\BookAuthor", cover_source):
            add_diagnostic(report, "error", "COVER_AUTHOR_LABEL_MISSING", "封面缺少‘作者：\\BookAuthor’标注", "cover.tex")
        template_cover = Path(__file__).resolve().parent.parent / "assets" / "templates" / "cover.tex"
        if template_cover.is_file() and cover_source != template_cover.read_text(encoding="utf-8"):
            add_diagnostic(report, "warning", "COVER_TEMPLATE_CHANGED", "封面不同于原始模板，请核对是否经用户确认", "cover.tex")
    author_match = re.search(r"\\newcommand\s*\{\\BookAuthor\}\s*\{([^}]*)\}", main_source)
    if not author_match or not author_match.group(1).strip():
        add_diagnostic(report, "error", "BOOK_AUTHOR_MISSING", "main.tex 的 BookAuthor 不存在或为空", "main.tex")
    if not re.search(r"\\PaperSource\s*\{[^}]+\}\s*\{[^}]+\}", main_source):
        add_diagnostic(report, "error", "MISSING_PAPER_SOURCES", "main.tex 未填写至少一条 PaperSource 标题与原论文 URL", "main.tex")
    chapter_includes = re.findall(r"\\include\{(chapters/chapter\d+)\}", main_source)
    layout = "final_chapter"  # Old projects without a manifest keep the previous default.
    layout_file = root / "book-layout.json"
    if layout_file.is_file():
        try:
            setting = json.loads(layout_file.read_text(encoding="utf-8-sig"))
            layout = setting.get("experiment_layout", "final_chapter")
            if layout not in ("final_chapter", "per_paper"):
                raise ValueError("invalid experiment_layout")
            if layout == "per_paper" and (setting.get("paper_count", 0) < 2 or
                setting.get("chapter_count") != setting.get("paper_count")):
                raise ValueError("per_paper 需要多篇论文且每篇对应一章")
        except (ValueError, OSError, TypeError, AttributeError) as exc:
            add_diagnostic(report, "error", "INVALID_BOOK_LAYOUT", f"实验布局元数据不合法：{exc}", "book-layout.json")
            layout = "invalid"
    if chapter_includes:
        last = root / (chapter_includes[-1] + ".tex")
        if layout == "final_chapter" and last.exists() and not re.search(r"\\chapter\{实验设置\}", all_contents.get(_pos(last, root), "")):
            add_diagnostic(report, "warning", "EXPERIMENT_LAST_CHAPTER", "集中模式末章应为‘实验设置’，请核实大纲", _pos(last, root))
        if layout == "per_paper":
            for chapter in chapter_includes:
                source = all_contents.get(chapter + ".tex", "")
                if re.search(r"\\chapter\{实验设置\}", source):
                    add_diagnostic(report, "warning", "EXPERIMENT_LAYOUT_CONFLICT", "逐篇模式不得设独立实验设置章", chapter + ".tex")
                # Missing a per-paper experiment section is allowed when no verifiable experiments exist.
    if not chapter_includes:
        add_diagnostic(report, "warning", "NO_CHAPTERS", "main.tex 未发现标准的 chapters/chapterNN 引用，需人工核实")
    add_diagnostic(report, "info", "STATIC_ONLY", "静态检查无法验证论文事实、引用真实性、数学语义或 PDF 视觉排版；须另行审校和编译")
    return report


def main():
    p = argparse.ArgumentParser(description="只读检查 LaTeX 工程文件、引用、占位符与疑似排版问题")
    p.add_argument("--project", required=True)
    p.add_argument("--report")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    report = run_checks(Path(args.project).expanduser().resolve())
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
