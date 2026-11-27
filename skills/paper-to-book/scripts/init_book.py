#!/usr/bin/env python3
"""Create a new book only from an already confirmed outline specification."""
import argparse
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit

from _common import (add_diagnostic, base_report, emit_report, latex_text,
                     safe_version, slugify)
from outline_approval import effective_experiment_layout, verify_approval, spec_sha256

REQUIRED_TEMPLATES = ("main.tex", "cover.tex", "style.tex", "math_macros.tex")
OPTIONAL_TEMPLATES = ("symbols.tex", "math-appendix.tex", "review-index.tex")
WORK_FILES = ("source-map.csv", "learning-notes.md", "book-state.md", "terminology-glossary.md")
# Selected-only Figure/Algorithm list is a workspace record, never a book chapter.
WORK_FILES += ("selected-core-materials.json",)


def check_url(url):
    try:
        parts = urlsplit(url)
        return parts.scheme in ("http", "https") and bool(parts.netloc) and not any(c in url for c in "{}\\\n\r")
    except ValueError:
        return False


def validate_spec(spec):
    if not isinstance(spec, dict) or not spec.get("outline_confirmed") is True:
        raise ValueError("仅允许在用户明确确认书名与大纲后建书：spec.outline_confirmed 必须为 true")
    for key in ("title", "version", "chapters", "papers"):
        if not spec.get(key):
            raise ValueError(f"缺少必填 spec.{key}")
    if not isinstance(spec["title"], str):
        raise ValueError("title 必须是字符串")
    version = safe_version(str(spec["version"]))
    slug = spec.get("slug") or slugify(spec["title"])
    if not re.fullmatch(r"[a-z0-9_]+", slug):
        raise ValueError("slug 仅可包含小写英文、数字、下划线")
    chapters = spec["chapters"]
    if not isinstance(chapters, list) or not chapters or any(not isinstance(c, str) or not c.strip() for c in chapters):
        raise ValueError("chapters 必须是已确认的非空章节标题列表")
    layout = effective_experiment_layout(spec)
    if layout not in ("final_chapter", "per_paper"):
        raise ValueError("experiment_layout 必须为 final_chapter 或 per_paper")
    if layout == "final_chapter":
        if chapters[-1] != "实验设置":
            raise ValueError("final_chapter 模式最后一章必须为‘实验设置’")
    else:
        if len(spec["papers"]) <= 1 or len(chapters) != len(spec["papers"]):
            raise ValueError("per_paper 仅适用于多篇论文且一篇对应一个主体章")
        if any(ch.strip() == "实验设置" for ch in chapters):
            raise ValueError("per_paper 不再创建独立的实验设置章")
    if spec.get('one_paper_per_chapter') is True:
        method_count = len(chapters) - (1 if layout == 'final_chapter' else 0)
        if len(spec['papers']) < 2 or method_count != len(spec['papers']):
            raise ValueError('one_paper_per_chapter 为 true 时，方法章必须与多篇论文一一对应')
    if "author" in spec and (not isinstance(spec["author"], str) or not spec["author"].strip()):
        raise ValueError("author 若提供，必须为非空作者姓名")
    # A boolean confirmation flag is insufficient: enforce 3 title candidates,
    # complete chapter/section outlines, and a separate matching approval record.
    candidates = spec.get('title_candidates')
    if (not isinstance(candidates, list) or len(candidates) != 3
            or any(not isinstance(t, str) or not t.strip() for t in candidates)
            or len(set(candidates)) != 3 or spec['title'] not in candidates):
        raise ValueError('需要三个不同的候选书名，且选定 title 必须来自候选书名')
    outline = spec.get('chapter_outline')
    if not isinstance(outline, list) or len(outline) != len(chapters):
        raise ValueError('必须提供与 chapters 一一对应的完整 chapter_outline')
    for i, chapter in enumerate(outline):
        if not isinstance(chapter, dict) or chapter.get('chapter') != chapters[i]:
            raise ValueError(f'chapter_outline 第 {i+1} 章标题必须与 chapters 一致')
        sections = chapter.get('sections')
        if not isinstance(sections, list) or not sections:
            raise ValueError(f'第 {i+1} 章缺少逐节大纲')
        for section in sections:
            if (not isinstance(section, dict)
                    or not isinstance(section.get('title'), str) or not section['title'].strip()
                    or not isinstance(section.get('summary'), str) or not section['summary'].strip()):
                raise ValueError(f'第 {i+1} 章存在缺少标题或核心要点的小节')
    for field in ("papers", "code_sources"):
        entries = spec.get(field, [])
        if not isinstance(entries, list):
            raise ValueError(f"{field} 必须是列表")
        for entry in entries:
            if not isinstance(entry, dict) or not entry.get("title") or not check_url(entry.get("url", "")):
                raise ValueError(f"{field} 中每一项需提供非空 title 和真实格式的 http(s) url；链接真实性仍需核实")
    return slug, version


def render_main(template, spec, chapters):
    main = template.replace("【填写书名】", latex_text(spec["title"]))
    author = latex_text(spec.get("author", "Yang kunpeng"))
    main, n_author = re.subn(r"\\newcommand\{\\BookAuthor\}\{[^}]*\}",
                             lambda m: r"\newcommand{\BookAuthor}{" + author + "}", main, count=1)
    if n_author != 1:
        raise ValueError("main.tex 模板缺少 BookAuthor 宏")
    subtitle = latex_text(spec.get("subtitle", ""))
    main = main.replace(r"\newcommand{\BookSubtitle}{}", r"\newcommand{\BookSubtitle}{" + subtitle + "}")
    paper_lines = "\n".join("  \\PaperSource{" + latex_text(x["title"]) + "}{" + latex_text(x["url"]) + "}%" for x in spec["papers"])
    main, np = re.subn(r"(?m)^  % \\PaperSource\{【原论文标题】\}\{【论文链接】\}%", lambda m: paper_lines, main)
    if np != 1:
        raise ValueError("main.tex 模板缺少预期的 PaperSource 占位符")
    code_lines = "\n".join("  \\CodeSource{" + latex_text(x["title"]) + "}{" + latex_text(x["url"]) + "}%" for x in spec.get("code_sources", []))
    main, nc = re.subn(r"(?m)^  % \\CodeSource\{【仓库名称】\}\{【GitHub 链接】\}%", lambda m: code_lines or "  % 无官方代码", main)
    if nc != 1:
        raise ValueError("main.tex 模板缺少预期的 CodeSource 占位符")
    new_includes = "\n".join(f"\\include{{chapters/chapter{i:02d}}}" for i in range(1, len(chapters) + 1))
    main, ni = re.subn(r"\\include\{chapters/chapter01\}\s*\\include\{chapters/chapter02\}",
                       lambda m: new_includes, main, count=1)
    if ni != 1:
        raise ValueError("main.tex 模板章节引用与脚本预期不符")
    return main


def main():
    p = argparse.ArgumentParser(description="根据用户已确认的大纲 JSON 创建独立 LaTeX 项目（默认禁止覆盖）")
    p.add_argument("--spec", required=True, help="已确认的大纲 JSON 路径")
    p.add_argument("--output-dir", required=True, help="输出的父目录；脚本创建 slug_v版本 子目录")
    p.add_argument("--approval", required=True, help="用户在单独回复确认书名、目录、逐节大纲及实验布局之后生成的独立确认 JSON")
    p.add_argument("--workspace", help="可选：独立工作记录目录（必须与书籍目录分离）")
    p.add_argument("--report")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    report = base_report("init_book", args.output_dir)
    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8-sig"))
        slug, version = validate_spec(spec)
        approval = json.loads(Path(args.approval).read_text(encoding='utf-8-sig'))
        verify_approval(spec, approval)
        folder = f"{slug}_{version}"
        output_root = Path(args.output_dir).expanduser().resolve()
        destination = output_root / folder
        workspace = Path(args.workspace).expanduser().resolve() if args.workspace else None
        if destination.exists():
            raise ValueError(f"项目目录已存在，禁止覆盖：{destination}")
        if workspace and (workspace == destination or destination in workspace.parents or workspace in destination.parents):
            raise ValueError("工作记录目录不得位于书籍目录中或是书籍目录的父目录")
        if workspace and workspace.exists():
            raise ValueError(f"工作记录目录已存在，禁止覆盖：{workspace}")
        templates = Path(__file__).resolve().parent.parent / "assets" / "templates"
        for name in REQUIRED_TEMPLATES + WORK_FILES:
            if not (templates / name).is_file():
                raise ValueError(f"Skill 模板缺失：{templates / name}")
        rendered_main = render_main((templates / "main.tex").read_text(encoding="utf-8"), spec, spec["chapters"])
        output_root.mkdir(parents=True, exist_ok=True)
        temp_dir = Path(tempfile.mkdtemp(prefix=".ptb-init-", dir=str(output_root)))
        try:
            (temp_dir / "chapters").mkdir()
            (temp_dir / "figures").mkdir()
            (temp_dir / "codes").mkdir()
            for name in REQUIRED_TEMPLATES[1:]:
                shutil.copy2(templates / name, temp_dir / name)
            (temp_dir / "main.tex").write_text(rendered_main, encoding="utf-8")
            (temp_dir / "book-layout.json").write_text(json.dumps({
                "experiment_layout": effective_experiment_layout(spec),
                "outline_approved_sha256": spec_sha256(spec),
                "outline_approval_scope": 'title_toc_section_outlines_experiment_layout',
                "approved_title": spec['title'],
                "approved_title_candidates": spec['title_candidates'],
                "approved_chapter_outline": spec['chapter_outline'],
                "one_paper_per_chapter": spec.get('one_paper_per_chapter', False),
                "paper_count": len(spec["papers"]),
                "chapter_count": len(spec["chapters"])
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            for idx, chapter in enumerate(spec["chapters"], 1):
                (temp_dir / "chapters" / f"chapter{idx:02d}.tex").write_text(
                    f"\\chapter{{{latex_text(chapter)}}}\n\\label{{chap:chapter{idx:02d}}}\n% 待按原论文与核实记录撰写技术正文。\n", encoding="utf-8")
            for key, name in (("include_symbols", "symbols.tex"), ("include_math_appendix", "math-appendix.tex"), ("include_review_index", "review-index.tex")):
                if spec.get(key, False):
                    shutil.copy2(templates / name, temp_dir / name)
            temp_dir.rename(destination)
        finally:
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        report["project_dir"] = str(destination)
        report["chapters"] = len(spec["chapters"])
        if workspace:
            workspace.mkdir(parents=True, exist_ok=False)
            for name in WORK_FILES:
                shutil.copy2(templates / name, workspace / name)
            (workspace / 'approved-outline.json').write_text(
                json.dumps({
                    'title': spec['title'],
                    'title_candidates': spec['title_candidates'],
                    'chapters': spec['chapter_outline'],
                    'experiment_layout': effective_experiment_layout(spec),
                    'approved_spec_sha256': spec_sha256(spec),
                }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            report["workspace_dir"] = str(workspace)
        add_diagnostic(report, "info", "OUTLINE_ONLY", "已初始化工程，章节仍需技术写作、核实和验收；仅验证了 URL 形式，未验证链接内容")
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        add_diagnostic(report, "error", "INIT_FAILED", str(exc))
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
