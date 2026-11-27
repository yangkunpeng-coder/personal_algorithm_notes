"""先将技术汇报 Markdown 转为 LaTeX 工程，再按需导出 Word 和 PDF。"""

import argparse
from copy import deepcopy
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote

TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "templates"
READER = "markdown+pipe_tables+tex_math_dollars-implicit_figures-raw_tex-smart"
FENCE = re.compile(r"^ {0,3}([~]{3,}|\x60{3,})(.*)$")
TABLE_RULE = re.compile(r":?-{3,}:?")
WEB_LINK = re.compile(r"https?://|mailto:", re.IGNORECASE)
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf"}
PAIRED_DELIMITER = re.compile(
    r"^\\DeclarePairedDelimiterX?\{\\([a-zA-Z]+)\}(?:\[(\d+)\])?"
    r"\{([^{}\n]+)\}\{([^{}\n]+)\}(?:\{([^{}\n]+)\})?[ \t]*$",
    re.MULTILINE,
)


def nodes(value: object, tag: str | None = None) -> Iterator[dict]:
    """遍历 Pandoc 文档中的节点，保留文档顺序。"""
    if isinstance(value, dict):
        if "t" in value and (tag is None or value["t"] == tag):
            yield value
        for item in value.values():
            yield from nodes(item, tag)
    elif isinstance(value, list):
        for item in value:
            yield from nodes(item, tag)


def inline_text(inline: dict) -> str:
    """提取用于识别标题、图注和资料名称的可见文字。"""
    tag = inline["t"]
    if tag in {"Space", "SoftBreak", "LineBreak"}:
        return " "
    if tag == "Str":
        return inline["c"]
    if tag in {"Code", "Math"}:
        return inline["c"][1]
    if tag in {"Link", "Image", "Span", "Quoted"}:
        return "".join(map(inline_text, inline["c"][1]))
    if tag in {"Emph", "Strong", "Underline", "Strikeout", "SmallCaps"}:
        return "".join(map(inline_text, inline["c"]))
    return ""


def pipe_cells(line: str) -> list[str]:
    """读取首尾带竖线的 Markdown 表格行。"""
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return []
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line)[1:-1]]


def normalize_table_rules(markdown: str) -> tuple[str, list[dict]]:
    """表头与数据行一致时，移除分隔行多出的尾列。"""
    lines = markdown.splitlines()
    repairs = []
    fence = None
    in_math = False
    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        if line.strip() == "$$":
            in_math = not in_math
        if index == 0 or in_math:
            continue
        rule = pipe_cells(line)
        if not rule or not all(TABLE_RULE.fullmatch(cell) for cell in rule):
            continue
        column_count = len(pipe_cells(lines[index - 1]))
        if not 1 < column_count < len(rule):
            continue
        end = index + 1
        while end < len(lines) and len(pipe_cells(lines[end])) == column_count:
            end += 1
        if end == index + 1 or (end < len(lines) and pipe_cells(lines[end])):
            continue
        indent = line[: len(line) - len(line.lstrip())]
        lines[index] = indent + "| " + " | ".join(rule[:column_count]) + " |"
        repairs.append({"line": index + 1, "before": len(rule), "after": column_count})
    return "\n".join(lines) + "\n", repairs


def run_pandoc(
    pandoc: str, args: list[str], data: str, *, cwd: Path | None = None
) -> str:
    """通过标准输入传递 Unicode 文档，保留转换诊断。"""
    result = subprocess.run(
        [pandoc, *args],
        cwd=cwd,
        input=data,
        capture_output=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Pandoc 转换失败")
    if result.stderr.strip():
        print(result.stderr.strip())
    return result.stdout


def read_document(pandoc: str, path: Path) -> tuple[dict, list[dict]]:
    """读取 Markdown，清理文档注释并检查可转写内容。"""
    markdown, repairs = normalize_table_rules(path.read_text(encoding="utf-8-sig"))
    result = run_pandoc(pandoc, ["-f", READER, "-t", "json"], markdown)
    document = json.loads(result)
    document["blocks"] = [
        block
        for block in document["blocks"]
        if not (
            block["t"] == "RawBlock"
            and block["c"][0] == "html"
            and re.fullmatch(r"\s*<!--.*?-->\s*", block["c"][1], re.S)
        )
    ]
    for item in nodes(document):
        if item["t"] in {"RawBlock", "RawInline"}:
            raise ValueError(f"请先将原始 {item['c'][0]} 内容改为 Markdown")
    return document, repairs


def check_reviewed_copy(original: dict, reviewed: dict) -> None:
    """比对审校副本中的技术内容、章节标题和链接。"""
    if original["meta"] != reviewed["meta"]:
        raise ValueError("审校副本的元数据与源稿不同")
    for tag in ("Header", "Table", "Image", "Math", "Link", "Code", "CodeBlock"):
        if list(nodes(original, tag)) != list(nodes(reviewed, tag)):
            raise ValueError(f"审校副本改变了源稿的 {tag} 节点")


def text_node(value: str) -> dict:
    """将普通文字交给 Pandoc 进行 LaTeX 转义。"""
    return {"t": "Str", "c": value}


def tex_node(value: str, inline: bool = False) -> dict:
    """构造由转换器生成的 LaTeX 结构标记。"""
    return {"t": "RawInline" if inline else "RawBlock", "c": ["latex", value]}


def set_report_header(document: dict) -> dict[str, str]:
    """提取报告抬头，并为正文标题设置稳定的 PDF 锚点。"""
    blocks = document["blocks"]
    meta = document["meta"]
    anchors = {"": "report-top"}
    if "title" not in meta:
        if not blocks or blocks[0]["t"] != "Header" or blocks[0]["c"][0] != 1:
            raise ValueError("请在 Markdown 开头提供一级标题或 YAML title")
        _, attr, title = blocks.pop(0)["c"]
        meta["title"] = {"t": "MetaInlines", "c": title}
        anchors[attr[0]] = "report-top"
    if "version" not in meta and blocks and blocks[0]["t"] == "Para":
        version_text = "".join(map(inline_text, blocks[0]["c"]))
        version = re.fullmatch(r"版本\s*[:：]?\s*([vV]?\d[\w.-]*)", version_text)
        if version:
            meta["version"] = {"t": "MetaString", "c": version[1]}
            blocks.pop(0)
    headers = list(nodes(blocks, "Header"))
    first_level = min((item["c"][0] for item in headers), default=1)
    for number, item in enumerate(headers, 1):
        attr = item["c"][1]
        anchor = f"report-section-{number}"
        if attr[0]:
            anchors[attr[0]] = anchor
        attr[0] = anchor
        if "unnumbered" not in attr[1]:
            attr[1].append("unnumbered")
        item["c"][0] -= first_level - 1
    return anchors


def read_caption(block: dict, prefix: str) -> tuple[int, list[dict]] | None:
    """识别独立的编号图注或表题，保留其中的格式和链接。"""
    if block["t"] != "Para" or not block["c"]:
        return None
    if block["c"][0]["t"] not in {"Emph", "Strong"}:
        return None
    head, *trailing = block["c"]
    inlines = head["c"]
    caption = "".join(map(inline_text, inlines))
    match = re.match(rf"{prefix}\s*([1-9]\d*)[\s.：:]+(?=\S)", caption)
    if not match:
        return None
    consumed = match.end()
    for index, item in enumerate(inlines):
        length = len(inline_text(item))
        if consumed < length:
            kept = inlines[index:]
            if consumed:
                if item["t"] != "Str":
                    return None
                kept = [text_node(item["c"][consumed:]), *kept[1:]]
            return int(match[1]), [*kept, *trailing]
        consumed -= length
    return None


def set_table_widths(blocks: list[dict]) -> None:
    """为文字列留出空间，允许原生长表按页续排。"""
    for table in nodes(blocks, "Table"):
        columns = table["c"][2]
        weights = [1 if align["t"] == "AlignRight" else 2 for align, _ in columns]
        total = sum(weights)
        for col, weight in zip(columns, weights):
            col[1] = {"t": "ColWidth", "c": weight / total}


def attach_captions(document: dict, anchors: dict[str, str]) -> dict[str, list[int]]:
    """将源稿的独立编号图注和表题合入 Pandoc 图表节点。"""
    blocks = document["blocks"]
    output = []
    numbers: dict[str, list[int]] = {"figure": [], "table": []}
    index = 0
    while index < len(blocks):
        current = blocks[index]
        following = blocks[index + 1] if index + 1 < len(blocks) else None
        if not following:
            output.append(current)
            break
        kind = None
        if current["t"] == "Para" and len(current["c"]) == 1:
            if current["c"][0]["t"] == "Image":
                caption = read_caption(following, "图")
                kind = "figure" if caption else None
        if following["t"] == "Table" and not following["c"][1][1]:
            caption = read_caption(current, "表")
            kind = "table" if caption else kind
        if not kind:
            output.append(current)
            index += 1
            continue
        number, inlines = caption
        if number in numbers[kind]:
            raise ValueError(f"存在重复的 {kind} 编号 {number}")
        numbers[kind].append(number)
        anchor = f"report-{kind}-{number}"
        anchors.setdefault(anchor, anchor)
        output.append(tex_node(rf"\setcounter{{{kind}}}{{{number - 1}}}"))
        native_caption = [None, [{"t": "Plain", "c": inlines}]]
        if kind == "figure":
            image = current["c"][0]
            if image["c"][0][0]:
                anchors[image["c"][0][0]] = anchor
                image["c"][0][0] = ""
            output.append(
                {
                    "t": "Figure",
                    "c": [[anchor, [], []], native_caption, [current]],
                }
            )
        else:
            following["c"][0][0] = anchor
            following["c"][1] = native_caption
            output.append(following)
        index += 2
    document["blocks"] = output
    set_table_widths(output)
    return numbers


def local_path(location: str, source_dir: Path) -> Path:
    """以源稿目录为基准解析本地 Markdown 路径。"""
    address = unquote(location)
    path = Path(address)
    if re.match(r"^[a-z][a-z0-9+.-]*:", address, re.I) and not path.is_absolute():
        raise ValueError(f"不支持此链接类型，请提供本地路径或公开 URL：{address}")
    return (source_dir / path).resolve()


def copy_targets(document: dict, source_dir: Path) -> dict[Path, str]:
    """检查配图，生成无平台路径字符的相对引用。"""
    images: dict[Path, str] = {}
    used = set()
    for image in nodes(document, "Image"):
        target = image["c"][2]
        path = local_path(target[0], source_dir)
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
            raise ValueError(f"配图须为存在的 PNG、JPEG 或 PDF 文件：{path}")
        if path not in images:
            stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", path.stem).strip("-") or "image"
            name = stem + path.suffix.lower()
            while name.casefold() in used:
                name = f"{len(used) + 1}-{name}"
            used.add(name.casefold())
            images[path] = f"figures/{name}"
        target[0] = images[path]
    return images


def link_sources(
    document: dict, source_dir: Path, source_root: Path, anchors: dict[str, str]
) -> list[dict]:
    """将资料路径映射到可点击的文内索引。"""
    sources: dict[str, dict] = {}
    for link in nodes(document, "Link"):
        _, inlines, target = link["c"]
        if WEB_LINK.match(target[0]):
            continue
        location, separator, fragment = target[0].partition("#")
        if not location:
            anchor = anchors.get(unquote(fragment))
            if anchor is None:
                raise ValueError(f"找不到文内链接目标：{target[0]}")
            target[0] = f"#{anchor}"
            continue
        path = local_path(location, source_dir)
        try:
            address = Path(os.path.relpath(path, source_root)).as_posix()
        except ValueError as exc:
            raise ValueError(f"资料与指定根目录位于不同磁盘：{path}") from exc
        address += separator + unquote(fragment)
        if address not in sources:
            sources[address] = {
                "anchor": f"report-source-{len(sources) + 1}",
                "name": "".join(map(inline_text, inlines)).strip() or "项目资料",
                "path": address,
                "exists": path.exists(),
            }
        target[0] = "#" + sources[address]["anchor"]
    return list(sources.values())


def remove_links(value: object) -> object:
    """去掉句末资料链接，保留行文中作为句子成分的链接文字。"""
    if isinstance(value, dict):
        if value.get("t") in {"Para", "Plain"}:
            inlines = value["c"]
            end = len(inlines)
            while end:
                item = inlines[end - 1]
                if item["t"] not in {"Link", "Space", "SoftBreak"} and item != text_node("·"):
                    break
                end -= 1
            is_citation = any(item["t"] == "Link" for item in inlines[end:])
            if is_citation and (
                end == 0 or inline_text(inlines[end - 1]).endswith(("。", "！", "？"))
            ):
                value = {**value, "c": inlines[:end]}
        return {key: remove_links(item) for key, item in value.items()}
    if not isinstance(value, list):
        return value
    cleaned = []
    for item in value:
        if isinstance(item, dict) and item.get("t") == "Link":
            cleaned.extend(remove_links(item["c"][1]))
        else:
            cleaned.append(remove_links(item))
    return cleaned


def source_index(sources: list[dict]) -> list[dict]:
    """生成资料索引，以正文的中文字体显示可换行的相对路径。"""
    if not sources:
        return []
    blocks = [
        {
            "t": "Header",
            "c": [1, ["report-source-index", ["unnumbered"], []], [text_node("项目资料索引")]],
        },
        tex_node(r"\begin{reportsources}"),
    ]
    for entry in sources:
        anchor = tex_node(rf"\phantomsection\label{{{entry['anchor']}}}", inline=True)
        address = []
        for segment in re.findall(r" +|[^ /_#-]+|[/_#-]", entry["path"]):
            if segment.isspace():
                address.append(tex_node(r"\ " * len(segment), True))
            else:
                address.append(text_node(segment))
            if segment[-1] in "/_#-":
                address.append(tex_node(r"\allowbreak{}", True))
        blocks.append(
            {
                "t": "Para",
                "c": [
                    anchor,
                    {"t": "Strong", "c": [text_node(entry["name"])]},
                    text_node("　"),
                    *address,
                ],
            }
        )
    return [*blocks, tex_node(r"\end{reportsources}")]


def word_document(document: dict, sources: list[dict]) -> dict:
    """从已审校的正文准备 Word 结构，沿用原稿图表编号和引用目标。"""
    word = deepcopy(document)
    metadata = word["meta"]
    version = metadata.get("version")
    if version and "subtitle" not in metadata:
        inlines = [text_node(version["c"])] if version["t"] == "MetaString" else version["c"]
        metadata["subtitle"] = {
            "t": "MetaInlines",
            "c": [text_node("版本"), {"t": "Space"}, *inlines],
        }
    if any(link["c"][2][0] == "#report-top" for link in nodes(word, "Link")):
        title = metadata["title"]
        inlines = [text_node(title["c"])] if title["t"] == "MetaString" else title["c"]
        metadata["title"] = {
            "t": "MetaInlines",
            "c": [{"t": "Span", "c": [["report-top", [], []], inlines]}],
        }
    for tag, kind, prefix in (("Figure", "figure", "图"), ("Table", "table", "表")):
        for item in nodes(word["blocks"], tag):
            label = re.fullmatch(rf"report-{kind}-(\d+)", item["c"][0][0])
            caption = item["c"][1][1]
            if label and caption and caption[0]["t"] in {"Para", "Plain"}:
                caption[0]["c"].insert(0, text_node(f"{prefix} {label[1]}　"))

    if sources:
        word["blocks"].append({
            "t": "Header",
            "c": [1, ["report-source-index", ["unnumbered"], []], [text_node("项目资料索引")]],
        })
    for entry in sources:
        word["blocks"].append({
            "t": "Para",
            "c": [
                {
                    "t": "Span",
                    "c": [
                        [entry["anchor"], [], []],
                        [{"t": "Strong", "c": [text_node(entry["name"])]}],
                    ],
                },
                text_node("　" + entry["path"]),
            ],
        })
    return word


def expand_word_math(pandoc: str, document: dict) -> None:
    """展开报告的通用宏，使 Pandoc 能将公式转成 Word 的原生公式。"""
    formulas = list(nodes(document, "Math"))
    if not formulas:
        return
    definitions = (TEMPLATES / "math_macros.tex").read_text(encoding="utf-8")
    delimiters = []

    def paired_commands(match: re.Match) -> str:
        name, arguments, left, right, body = match.groups()
        delimiters.append(name)
        body = body or "#1"
        args = arguments or "1"
        return (
            rf"\newcommand{{\{name}}}[{args}]{{{left} {body} {right}}}" + "\n"
            + rf"\newcommand{{\reportscale{name}}}[{args}]"
            rf"{{\left{left} {body} \right{right}}}"
        )

    definitions = PAIRED_DELIMITER.sub(paired_commands, definitions)
    scaled = re.compile(r"\\(" + "|".join(delimiters) + r")\s*(?:\*|\[\\(?:[bB]igg?)\])")
    blocks = []
    for formula in formulas:
        math = formula["c"][1].strip()
        if delimiters:
            math = scaled.sub(r"\\reportscale\1", math)
        blocks.append(f"$$\n{math}\n$$")
    parsed = run_pandoc(
        pandoc, ["-f", "markdown+raw_tex+latex_macros+tex_math_dollars", "-t", "json"],
        definitions + "\n\n" + "\n\n".join(blocks) + "\n",
    )
    expanded = list(nodes(json.loads(parsed), "Math"))
    if len(expanded) != len(formulas):
        raise ValueError("Word 导出时公式展开数量与源稿不一致")
    for original, replacement in zip(formulas, expanded, strict=True):
        original["c"][1] = replacement["c"][1].strip()


def prepare_word_figures(document: dict, project: Path, temporary: Path) -> None:
    """将 PDF 配图的第一页转成 Word 可嵌入的 PNG。"""
    previews = {}
    for image in nodes(document, "Image"):
        target = image["c"][2]
        path = Path(target[0])
        if path.suffix.lower() != ".pdf":
            continue
        if target[0] not in previews:
            renderer = shutil.which("pdftoppm")
            if renderer is None:
                raise ValueError(f"Word 中的 PDF 配图需要 pdftoppm：{path.name}")
            prefix = temporary / f"figure-{len(previews) + 1}"
            result = subprocess.run(
                [renderer, "-f", "1", "-l", "1", "-singlefile", "-r", "180", "-png",
                 str(project / path), str(prefix)],
                capture_output=True, timeout=90, check=False,
            )
            preview = prefix.with_suffix(".png")
            if result.returncode or not preview.is_file():
                reason = result.stderr.decode("utf-8", errors="replace").strip()
                raise ValueError(f"无法转换 Word 配图 {path.name}：{reason}")
            previews[target[0]] = preview.relative_to(project).as_posix()
        target[0] = previews[target[0]]


def write_docx(pandoc: str, document: dict, project: Path, filename: str) -> Path:
    """在 LaTeX 工程内发布含原生表格和公式的 Word 文件。"""
    destination = project / filename
    with tempfile.TemporaryDirectory(prefix=".word-", dir=project) as directory:
        temporary = Path(directory)
        prepare_word_figures(document, project, temporary)
        pending = temporary / "report.docx"
        expand_word_math(pandoc, document)
        run_pandoc(
            pandoc, [
                "-f", "json", "-t", "docx", "--standalone", "--fail-if-warnings",
                "--reference-doc", str(TEMPLATES / "reference.docx"),
                "--output", str(pending),
            ],
            json.dumps(document, ensure_ascii=False), cwd=project,
        )
        pending.replace(destination)
    return destination


def write_latex(pandoc: str, document: dict, template: Path | None = None) -> str:
    """用 Pandoc 写出正文片段或应用入口模板。"""
    args = [
        "-f", "json", "-t", "latex", "--wrap=none",
        "--top-level-division=section", "--syntax-highlighting=none",
    ]
    if template:
        args += ["--standalone", "--template", str(template)]
    return run_pandoc(pandoc, args, json.dumps(document, ensure_ascii=False))


def count_content(document: dict) -> dict[str, int]:
    """统计需要复核的结构、图片、表格、公式和链接。"""
    counted = {"Header", "Image", "Table", "Math", "Link"}
    return dict(
        Counter(
            item["c"][0]["t"] if item["t"] == "Math" else item["t"]
            for item in nodes(document)
            if item["t"] in counted
        )
    )


def convert(
    source: Path, reviewed: Path | None, destination: Path, source_root: Path,
    no_links: bool = False, *, word: bool = False,
) -> dict:
    """发布完整 LaTeX 工程后，按需生成 Word 并记录导出结果。"""
    pandoc = shutil.which("pandoc")
    if pandoc is None:
        raise ValueError("未找到 Pandoc，请将其加入 PATH")
    if destination.exists():
        raise ValueError(f"请为工程指定新的输出目录：{destination}")
    if not source_root.is_dir():
        raise ValueError(f"资料根目录不存在：{source_root}")
    document, repairs = read_document(pandoc, source)
    if reviewed:
        edited, _ = read_document(pandoc, reviewed)
        check_reviewed_copy(document, edited)
        document = edited
    inventory = count_content(document)
    anchors = set_report_header(document)
    if no_links:
        document = remove_links(document)
    captions = attach_captions(document, anchors)
    images = copy_targets(document, source.parent)
    sources = [] if no_links else link_sources(document, source.parent, source_root, anchors)
    base = {"pandoc-api-version": document["pandoc-api-version"], "meta": {}}
    metadata = {
        **document["meta"],
        "no_links": {"t": "MetaBool", "c": no_links},
        "has_sources": {"t": "MetaBool", "c": bool(sources)},
    }
    content = write_latex(pandoc, {**base, "blocks": document["blocks"]})
    main = write_latex(
        pandoc, {**base, "meta": metadata, "blocks": []}, TEMPLATES / "main.tex"
    )
    index = write_latex(pandoc, {**base, "blocks": source_index(sources)}) if sources else ""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=".report-to-latex-", dir=destination.parent
    ) as temp:
        project = Path(temp) / "project"
        project.mkdir()
        if images:
            (project / "figures").mkdir()
        for path, target in images.items():
            shutil.copyfile(path, project / target)
        for name in ("style.tex", "math_macros.tex"):
            shutil.copyfile(TEMPLATES / name, project / name)
        for name, text in (("main.tex", main), ("content.tex", content)):
            (project / name).write_text(text, encoding="utf-8", newline="\n")
        if index:
            (project / "sources.tex").write_text(index, encoding="utf-8", newline="\n")
        if destination.exists():
            raise ValueError(f"输出目录已存在：{destination}")
        project.rename(destination)
    report = {
        "source": str(source),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "reviewed_copy": str(reviewed) if reviewed else None,
        "output": str(destination),
        "inventory": inventory,
        "output_link_count": sum(1 for _ in nodes(document, "Link")),
        "table_rule_repairs": repairs,
        "numbered_captions": captions,
        "images": list(images.values()),
        "sources": sources,
        "artifacts": {"latex": str(destination / "main.tex")},
        "export_errors": {},
    }
    if word:
        try:
            result = write_docx(
                pandoc, word_document(document, sources), destination,
                source.stem + ".docx",
            )
            report["artifacts"]["word"] = str(result)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            report["export_errors"]["word"] = str(error)
    return report


def main() -> int:
    """解析命令行参数并输出转换清单。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--reviewed", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--no-links", action="store_true", help="输出无链接、无资料索引的报告")
    parser.add_argument("--word", action="store_true", help="附加可编辑的 Word 文件")
    parser.add_argument("--pdf", action="store_true", help="附加 XeLaTeX 编译的 PDF")
    parser.add_argument("--work-dir", type=Path, help="PDF 编译和日志目录")
    parser.add_argument("--render-dir", type=Path, help="PDF 逐页 PNG 的输出目录")
    args = parser.parse_args()
    if args.render_dir and not args.pdf:
        parser.error("--render-dir 需要与 --pdf 一起使用")
    source = args.source.expanduser().resolve()
    destination = args.output_dir.expanduser().resolve()
    try:
        report = convert(
            source,
            args.reviewed.expanduser().resolve() if args.reviewed else None,
            destination,
            (args.source_root or source.parent).expanduser().resolve(),
            no_links=args.no_links,
            word=args.word,
        )
        if args.pdf:
            from build_report import build

            work = args.work_dir or Path("temp/logs/report-to-latex")
            render = args.render_dir.expanduser().resolve() if args.render_dir else None
            try:
                result = build(
                    destination, work.expanduser().resolve(), source.stem + ".pdf",
                    render, dpi=135,
                )
                report["artifacts"]["pdf"] = str(result)
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                report["export_errors"]["pdf"] = str(error)
        if args.audit:
            args.audit.parent.mkdir(parents=True, exist_ok=True)
            args.audit.write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"转换失败：{error}\n")
    for name, path in report["artifacts"].items():
        print(f"已生成 {name}", path)
    print("内容清单", json.dumps(report["inventory"], ensure_ascii=False))
    for repair in report["table_rule_repairs"]:
        print(f"第 {repair['line']} 行分隔列 {repair['before']} → {repair['after']}")
    for source_entry in report["sources"]:
        if not source_entry["exists"]:
            print(f"资料索引未找到本地目标：{source_entry['path']}")
    for name, error in report["export_errors"].items():
        print(f"{name} 导出失败：{error}")
    return 1 if report["export_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
