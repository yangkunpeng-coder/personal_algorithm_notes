#!/usr/bin/env python3
"""Render pages using external pdftoppm; optional contact sheet with installed Pillow."""
import argparse
from pathlib import Path
import re
import subprocess

from _common import (add_diagnostic, base_report, emit_report, load_config,
                     resolve_tool)


def page_spec(text):
    if not text:
        return None
    pages = set()
    for span in text.split(","):
        if re.fullmatch(r"\d+", span):
            pages.add(int(span))
        elif re.fullmatch(r"\d+-\d+", span):
            a, b = map(int, span.split("-"))
            if b < a or b - a > 300:
                raise ValueError("页码范围不正确或过长")
            pages.update(range(a, b + 1))
        else:
            raise ValueError(f"页码格式无效：{span}")
    if any(x < 1 for x in pages) or len(pages) > 500:
        raise ValueError("页码必须为正数，最多指定 500 页")
    return sorted(pages)


def render_contact_sheet(images, destination):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return False
    thumbs = []
    for f in images:
        with Image.open(f) as source:
            thumb = source.convert("RGB")
            thumb.thumbnail((280, 390))
            thumbs.append((f.name, thumb.copy()))
    if not thumbs:
        return False
    cols = 4
    rows = (len(thumbs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * 312, rows * 434), "white")
    d = ImageDraw.Draw(canvas)
    for idx, (name, pic) in enumerate(thumbs):
        x, y = (idx % cols) * 312 + 16, (idx // cols) * 434 + 10
        canvas.paste(pic, (x, y))
        d.text((x, y + 400), name[:42], fill="black")
    canvas.save(destination)
    return True


def main():
    p = argparse.ArgumentParser(description="将 PDF 渲染为 PNG 逐页图片；视觉判断仍由 AI/用户完成")
    p.add_argument("--pdf", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--pages", help="页码，例如 1,3-5；省略则渲染所有页")
    p.add_argument("--dpi", type=int, default=130)
    p.add_argument("--contact-sheet", action="store_true", help="若有 Pillow，另生成缩略图总览")
    p.add_argument("--tools-config", "--config", dest="config")
    p.add_argument("--pdftoppm", help="配置外部 pdftoppm 绝对路径")
    p.add_argument("--report")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    report = base_report("render_pdf", args.pdf)
    try:
        pdf = Path(args.pdf).expanduser().resolve()
        dest = Path(args.output_dir).expanduser().resolve()
        if not pdf.is_file() or pdf.suffix.lower() != ".pdf":
            raise ValueError("--pdf 必须是存在的 PDF 文件")
        if dest.exists() and any(dest.iterdir()):
            raise ValueError("输出目录已存在且非空；为避免覆盖，请使用空目录或新目录")
        if not 60 <= args.dpi <= 300:
            raise ValueError("--dpi 限制在 60 至 300")
        pages = page_spec(args.pages)
        config, _ = load_config(args.config)
        tool = resolve_tool("pdftoppm", config, args.pdftoppm)
        report["tool"] = tool
        if tool["status"] != "ok":
            add_diagnostic(report, "error", "RENDERER_UNAVAILABLE", tool["message"], hint=tool["suggestion"])
            return emit_report(report, args.report, args.json)
        dest.mkdir(parents=True, exist_ok=True)
        if pages is None:
            commands = [[tool["path"], "-f", "1", "-r", str(args.dpi), "-png", str(pdf), str(dest / "page")]]
        else:
            commands = [[tool["path"], "-f", str(page), "-l", str(page), "-singlefile", "-r", str(args.dpi),
                         "-png", str(pdf), str(dest / f"page-{page:04d}")] for page in pages]
        for command in commands:
            proc = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=180)
            if proc.returncode:
                raise RuntimeError("pdftoppm 渲染失败：" + (proc.stderr or proc.stdout)[-400:])
        images = sorted(dest.glob("page*.png"))
        if not images:
            raise RuntimeError("未生成图片；请确认页码未超过 PDF 总页数")
        report["rendered_images"] = [str(p) for p in images]
        report["count"] = len(images)
        if args.contact_sheet:
            sheet = dest / "contact-sheet.png"
            if render_contact_sheet(images, sheet):
                report["contact_sheet"] = str(sheet)
            else:
                add_diagnostic(report, "warning", "PILLOW_OPTIONAL", "未安装 Pillow；已生成逐页 PNG，但未生成总览图。可选安装：https://pillow.readthedocs.io/")
        add_diagnostic(report, "info", "VISUAL_REVIEW_REQUIRED", "已渲染页面，仍需 AI/用户逐页检查表格、代码、留白、标题、链接等")
    except (ValueError, OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        add_diagnostic(report, "error", "RENDER_FAILED", str(exc))
    return emit_report(report, args.report, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
