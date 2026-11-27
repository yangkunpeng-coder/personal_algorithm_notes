#!/usr/bin/env python3
"""Read-only structural coverage check for SELECTED core Figure/Algorithm items.

This does not judge importance, scientific fidelity, copyright or rendered PDF quality.
No quota: a reviewed empty selection is allowed and is not proof of semantic coverage.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from _common import tex_uncommented

ENV_PATTERN = re.compile(
    r"\\begin\{(figure\*?|wrapfigure|algorithm\*?|algorithm2e)\}"
    r"(.*?)\\end\{\1\}", re.DOTALL
)
LABEL_PATTERN = re.compile(r"\\label\s*\{([^{}]+)\}")
REF_PATTERN = re.compile(r"\\(?:ref|autoref|cref|Cref|vref|Vref|nameref|eqref)\s*\{([^{}]+)\}")
HYPERREF_PATTERN = re.compile(r"\\hyperref\s*\[([^\[\]]+)\]")
GRAPHIC_PATTERN = re.compile(r"\\includegraphics(?:\s*\[[^\]]*\])?\s*\{([^{}]+)\}")
FIGURE_BODY_PATTERN = re.compile(r"\\begin\{tikzpicture\}|\\input\s*\{[^{}]+\}")
FIELDS = ("id", "kind", "source_locator", "source_version", "why_selected",
          "book_file", "book_label", "rights_review")


def _path_inside(root: Path, value: str) -> Path:
    p = Path(value)
    if p.is_absolute() or ".." in p.parts or not value.strip():
        raise ValueError(f"不安全的相对路径：{value}")
    candidate = (root / p).resolve()
    if not candidate.is_relative_to(root.resolve()):  # Python 3.9? Path.is_relative_to added in 3.9
        raise ValueError(f"路径超出书稿目录：{value}")
    return candidate


def _scan(book: Path):
    body_by_file = {}
    labels_by_file = {}
    ref_set = set()
    for p in sorted(book.rglob("*.tex")):
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(book).as_posix()
        source = p.read_text(encoding="utf-8-sig")
        cleaned = "\n".join(tex_uncommented(line) for line in source.splitlines())
        envs = []
        blanks = list(cleaned)
        for match in ENV_PATTERN.finditer(cleaned):
            env_name, env_body = match.group(1), match.group(2)
            env_kind = "figure" if "figure" in env_name else "algorithm"
            for label in LABEL_PATTERN.findall(env_body):
                envs.append({"kind": env_kind, "label": label, "body": env_body, "file": rel})
            # References inside float environments do not count as narrative citations.
            for idx in range(match.start(), match.end()):
                blanks[idx] = " " if cleaned[idx] != "\n" else "\n"
        outside = "".join(blanks)
        for expression in REF_PATTERN.findall(outside):
            ref_set.update(x.strip() for x in expression.split(","))
        ref_set.update(x.strip() for x in HYPERREF_PATTERN.findall(outside))
        body_by_file[rel] = cleaned
        labels_by_file[rel] = envs
    return body_by_file, labels_by_file, ref_set


def check(book: Path, manifest: Path) -> dict:
    report = {"schema_version": 1, "action": "check_core_materials", "status": "ok",
              "book": str(book), "manifest": str(manifest), "selected_count": 0,
              "selection_reviewed": False, "items": [], "diagnostics": [],
              "limitations": "仅静态检查选中项目的 LaTeX 环境、标签、正文引用及声明的资产；不验证技术意义、来源版本、许可证或 PDF 可读性。"}

    def problem(code, message, item_id=None):
        report["diagnostics"].append({"severity": "error", "code": code, "message": message, "item_id": item_id})
        report["status"] = "issues"

    if not book.is_dir():
        problem("BOOK_NOT_FOUND", "书稿根目录不存在")
        report["status"] = "error"
        return report
    if not manifest.is_file():
        problem("MANIFEST_NOT_FOUND", "选中素材清单不存在，尚无法证明已完成筛选")
        report["status"] = "not_run"
        return report
    try:
        data = json.loads(manifest.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("items"), list):
            raise ValueError("清单须包含 schema_version=1、items 数组")
        if not isinstance(data.get("selection_reviewed"), bool):
            raise ValueError("selection_reviewed 必须明确填写 true/false")
        if not isinstance(data.get("selection_basis"), str) or not data["selection_basis"].strip():
            raise ValueError("selection_basis 必须简要说明筛选依据")
    except (OSError, UnicodeError, ValueError) as exc:
        problem("INVALID_MANIFEST", str(exc))
        report["status"] = "error"
        return report
    report["selection_reviewed"] = data["selection_reviewed"]
    if not data["selection_reviewed"]:
        problem("SELECTION_NOT_REVIEWED", "尚未完成论文核心 Figure／Algorithm 的有选择筛选，不能报告已通过")
        report["status"] = "not_run"
        return report
    report["selected_count"] = len(data["items"])
    if not data["items"]:
        report["diagnostics"].append({"severity":"info", "code":"REVIEWED_EMPTY_SELECTION",
                                       "message":"筛选已登记且未选任何素材；需人工确认确实没有不可替代的重要图／算法。"})
        return report
    try:
        _, envs_by_file, refs = _scan(book)
    except (OSError, UnicodeError) as exc:
        problem("BOOK_READ_FAILED", str(exc))
        report["status"] = "error"
        return report
    seen_ids = set()
    seen_labels = set()
    for n, entry in enumerate(data["items"], 1):
        if not isinstance(entry, dict):
            problem("INVALID_ITEM", f"第 {n} 项不是对象")
            continue
        item_id = entry.get("id", f"#{n}")
        item_report = {"id": item_id, "status": "ok", "checks": {}}
        report["items"].append(item_report)

        def fail(code, message):
            problem(code, message, item_id)
            item_report["status"] = "issues"

        if any(not isinstance(entry.get(field), str) or not entry[field].strip() for field in FIELDS):
            fail("MISSING_FIELD", f"条目缺少字段：{', '.join(x for x in FIELDS if not isinstance(entry.get(x),str) or not entry[x].strip())}")
            continue
        if item_id in seen_ids:
            fail("DUPLICATE_ID", "素材 ID 重复")
        seen_ids.add(item_id)
        kind = entry["kind"]
        if kind not in {"figure", "algorithm"}:
            fail("INVALID_KIND", "kind 只能是 figure 或 algorithm")
            continue
        label = entry["book_label"]
        if label in seen_labels:
            fail("DUPLICATE_LABEL", f"两个选中项目共用同一标签：{label}")
        seen_labels.add(label)
        if not label.startswith("fig:" if kind == "figure" else "alg:"):
            fail("BAD_LABEL_PREFIX", f"{kind} 建议使用相应的 fig:/alg: 标签")
        if entry["rights_review"] not in {"verified", "pending"}:
            fail("INVALID_RIGHTS_STATE", "rights_review 只能是 verified 或 pending")
        elif entry["rights_review"] == "pending":
            fail("RIGHTS_PENDING", "来源／许可与必要署名尚待人工核实，不能标记素材全部验收完成")
        try:
            file = _path_inside(book, entry["book_file"])
            rel_file = file.relative_to(book.resolve()).as_posix()
        except ValueError as exc:
            fail("INVALID_BOOK_PATH", str(exc))
            continue
        if not file.is_file() or file.suffix.lower() != ".tex":
            fail("BOOK_TEX_MISSING", f"找不到声明的 .tex 文件：{entry['book_file']}")
            continue
        found = [x for x in envs_by_file.get(rel_file, []) if x["label"] == label and x["kind"] == kind]
        item_report["checks"]["environment_and_label"] = bool(found)
        if len(found) != 1:
            fail("MISSING_OR_DUPLICATE_ENV_LABEL", f"文件 {rel_file} 中没有唯一匹配的 {kind} 环境及标签 {label}")
        occurrences = sum(x["label"] == label for file_envs in envs_by_file.values() for x in file_envs)
        if occurrences > 1:
            fail("DUPLICATE_BOOK_LABEL", f"标签 {label} 在书稿多个 Figure／Algorithm 环境中出现")
        if label not in refs:
            fail("MISSING_NARRATIVE_REFERENCE", f"未发现正文对标签 {label} 的交叉引用；仅有 \\label 不代表已使用")
        item_report["checks"]["narrative_reference"] = label in refs
        if kind == "figure" and found:
            env_body = found[0]["body"]
            graphics = GRAPHIC_PATTERN.findall(env_body)
            has_content = bool(graphics or FIGURE_BODY_PATTERN.search(env_body))
            item_report["checks"]["figure_has_content"] = has_content
            if not has_content:
                fail("EMPTY_FIGURE_ENV", "Figure 环境没有可识别的图片、TikZ 或 \\input 图形内容")
            asset = entry.get("asset")
            # An omitted optional asset field must not hide a broken image path.
            # For nonliteral macro paths, defer to human/PDF and compilation checks.
            if graphics and asset is None:
                for name in graphics:
                    if "\\" in name or "#" in name:
                        fail("DYNAMIC_GRAPHIC_PATH", f"图片路径带宏，静态检查无法确认：{name}")
                        continue
                    candidates = []
                    for base in (book, file.parent):
                        for suffix in (("",) if Path(name).suffix else ("", ".pdf", ".png", ".jpg", ".jpeg", ".eps")):
                            try:
                                candidates.append(_path_inside(book, str((base / (name + suffix)).relative_to(book))))
                            except ValueError:
                                continue
                    if not any(pth.is_file() for pth in candidates):
                        fail("MISSING_INCLUDED_GRAPHIC", f"\\includegraphics 图片不存在：{name}")
            if asset is not None:
                if not isinstance(asset, str):
                    fail("INVALID_ASSET", "asset 必须是相对路径字符串")
                else:
                    try:
                        ap = _path_inside(book, asset)
                    except ValueError as exc:
                        fail("INVALID_ASSET_PATH", str(exc))
                    else:
                        if not ap.is_file():
                            fail("MISSING_ASSET", f"图像文件不存在：{asset}")
                        # Direct includegraphics must match declared asset; TikZ/input uses no asset.
                        if graphics and not any(Path(g).stem == ap.stem for g in graphics):
                            fail("ASSET_NOT_USED", f"Figure 环境引用的图与声明 asset 不对应：{asset}")
    return report


def main() -> int:
    p = argparse.ArgumentParser(description="只读核查选中的核心 Figure／Algorithm 是否实际入书并被正文引用；不评估技术语义与版权")
    p.add_argument("--book", required=True, help="实际 LaTeX 书稿根目录")
    p.add_argument("--manifest", required=True, help="工作区 selected-core-materials.json")
    p.add_argument("--report", help="输出 JSON 报告（可选）")
    p.add_argument("--json", action="store_true", help="标准输出 JSON")
    args = p.parse_args()
    report = check(Path(args.book).expanduser().resolve(), Path(args.manifest).expanduser().resolve())
    if args.report:
        pth = Path(args.report).expanduser()
        pth.parent.mkdir(parents=True, exist_ok=True)
        pth.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[check_core_materials] {report['status'].upper()} selected={report['selected_count']} reviewed={report['selection_reviewed']}")
        for d in report["diagnostics"]:
            print(f"  {d['severity'].upper()} {d['code']} {d['item_id'] or ''}: {d['message']}")
    return 0 if report["status"] == "ok" else 1 if report["status"] in {"issues", "not_run"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
