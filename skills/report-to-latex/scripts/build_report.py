"""用 latexmk 和 XeLaTeX 编译汇报，按需渲染 PDF 页面。"""

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

LOG_FINDINGS = re.compile(
    r"Overfull \\[hv]box|Missing character:|Undefined control sequence"
    r"|(?:Reference|Citation).*undefined|multiply defined|LaTeX Font Warning"
    r"|destination with the same identifier",
    re.I,
)


def executable(name: str) -> str:
    """找到 PATH 中的外部工具，给出可操作的错误提示。"""
    path = shutil.which(name)
    if path is None:
        raise ValueError(f"未找到 {name}，请将其加入 PATH")
    return path


def render_pdf(pdf: Path, destination: Path, dpi: int, renderer: str) -> int:
    """把 PDF 全部页面渲染为独立的 PNG。"""
    destination.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [renderer, "-r", str(dpi), "-png", str(pdf), str(destination / "page")],
        capture_output=True,
        timeout=180,
        check=False,
    )
    if result.returncode:
        reason = result.stderr.decode("utf-8", errors="replace").strip()
        raise ValueError(f"PDF 渲染失败：{reason}")
    page_count = sum(1 for _ in destination.glob("page-*.png"))
    if not page_count:
        raise ValueError("渲染器没有生成任何页面")
    return page_count


def publish_pdf(source: Path, destination: Path) -> None:
    """完成编译和所选渲染后，再替换目标 PDF。"""
    with tempfile.NamedTemporaryFile(
        prefix=".report-", suffix=".pdf", dir=destination.parent, delete=False
    ) as output:
        pending = Path(output.name)
    try:
        shutil.copyfile(source, pending)
        pending.replace(destination)
    finally:
        pending.unlink(missing_ok=True)


def build(
    project: Path, work_dir: Path, pdf_name: str, render_dir: Path | None, dpi: int
) -> Path:
    """编译工程，保留可定位问题的日志，返回交付 PDF。"""
    if not (project / "main.tex").is_file():
        raise ValueError(f"工程入口不存在：{project / 'main.tex'}")
    if Path(pdf_name).name != pdf_name or not pdf_name.lower().endswith(".pdf"):
        raise ValueError("--pdf-name 须为扩展名为 .pdf 的文件名")
    if render_dir and render_dir.exists() and any(render_dir.iterdir()):
        raise ValueError(f"渲染需要空目录：{render_dir}")
    latexmk = executable("latexmk")
    executable("xelatex")
    renderer = executable("pdftoppm") if render_dir else None

    work_dir.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="build-", dir=work_dir))
    build_log = run_dir / "compile.log"
    command = [
        latexmk,
        "-norc",
        "-xelatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-file-line-error",
        "-no-shell-escape",
        f"-outdir={run_dir.as_posix()}",
        "main.tex",
    ]
    with build_log.open("wb") as log:
        try:
            result = subprocess.run(
                command,
                cwd=project,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=300,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise ValueError(f"编译超时，请查看日志：{build_log}") from exc
    print("编译日志", build_log)
    pdf = run_dir / "main.pdf"
    if result.returncode or not pdf.is_file():
        tail = build_log.read_text(encoding="utf-8", errors="replace")[-3200:]
        raise ValueError(f"XeLaTeX 编译失败，日志末尾\n{tail}")
    with pdf.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError(f"编译产物不是有效的 PDF：{pdf}")

    log = (run_dir / "main.log").read_text(encoding="utf-8", errors="replace")
    for line in log.splitlines():
        if LOG_FINDINGS.search(line):
            print(line)
    if render_dir and renderer:
        page_count = render_pdf(pdf, render_dir, dpi, renderer)
        print(f"已渲染 {page_count} 页", render_dir)
    destination = project / pdf_name
    publish_pdf(pdf, destination)
    return destination


def main() -> int:
    """解析编译和渲染命令行参数。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--pdf-name", default="report.pdf")
    parser.add_argument("--render-dir", type=Path)
    parser.add_argument("--dpi", type=int, default=135)
    args = parser.parse_args()
    if not 60 <= args.dpi <= 300:
        parser.error("--dpi 应在 60 至 300 之间")
    try:
        pdf = build(
            args.project.expanduser().resolve(),
            args.work_dir.expanduser().resolve(),
            args.pdf_name,
            args.render_dir.expanduser().resolve() if args.render_dir else None,
            args.dpi,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"生成失败：{error}\n")
    print("已生成 PDF", pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
