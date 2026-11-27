"""paper-to-book CLI shared helpers. Python 3.9+, standard library only.

No AI-platform APIs, auto-installation, or system configuration mutations.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional

TOOL_NAMES = ("python", "xelatex", "latexmk", "bibtex", "biber", "pdftoppm", "pdfinfo", "kpsewhich")
INSTALL_HELP = {
    "python": "Python: https://www.python.org/downloads/ （或由本地 Agent 选用已有解释器）",
    "xelatex": "LaTeX 发行版: https://www.tug.org/texlive/ 或 https://miktex.org/ （安装 XeLaTeX 和中文宏包）",
    "latexmk": "latexmk 随多数 LaTeX 发行版提供；请使用 TeX Live/MiKTeX 包管理器补齐并检查 PATH",
    "bibtex": "BibTeX 一般随 TeX Live/MiKTeX 安装；检查是否安装及是否在 PATH",
    "biber": "Biber: https://ctan.org/pkg/biber （仅 biblatex/biber 项目需要）",
    "pdftoppm": "Poppler PDF 工具: https://poppler.freedesktop.org/ （或配置已有的 pdftoppm 路径）",
    "pdfinfo": "pdfinfo 属于 Poppler 工具集: https://poppler.freedesktop.org/",
    "kpsewhich": "kpsewhich 通常随 TeX Live/MiKTeX 安装；用于诊断宏包，非强制要求",
}
VERSION_ARGS = {
    "python": ["--version"], "xelatex": ["--version"], "latexmk": ["-v"],
    "bibtex": ["--version"], "biber": ["--version"], "pdftoppm": ["-v"],
    "pdfinfo": ["-v"], "kpsewhich": ["--version"],
}


def default_config_path() -> Path:
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming")) / "agent-tools" / "tools.json"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "agent-tools" / "tools.json"
    return Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config")) / "agent-tools" / "tools.json"


def load_config(path: Optional[str]) -> tuple[dict, Optional[Path]]:
    config_path = Path(path).expanduser() if path else default_config_path()
    if not config_path.exists():
        if path:
            raise ValueError(f"指定的工具配置文件不存在：{config_path}")
        return {}, None
    try:
        data = json.loads(config_path.read_text(encoding="utf-8-sig"))
    except (UnicodeError, ValueError, OSError) as exc:
        raise ValueError(f"工具配置文件无效：{config_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("工具配置文件的顶层必须是 JSON 对象")
    tools = data.get("tools", data)
    if not isinstance(tools, dict):
        raise ValueError("配置中的 tools 必须是 JSON 对象")
    for name, value in tools.items():
        if name in TOOL_NAMES and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"{name} 的值必须是 auto 或可执行文件绝对路径")
    return tools, config_path


def _probe(executable: str, name: str) -> tuple[bool, str]:
    try:
        proc = subprocess.run([executable] + VERSION_ARGS[name], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, errors="replace", timeout=12)
        output = (proc.stdout + "\n" + proc.stderr).strip()
        line = next((x.strip() for x in output.splitlines() if x.strip()), "")
        return proc.returncode == 0, line[:240]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)


def resolve_tool(name: str, config: dict, override: Optional[str] = None) -> dict:
    """Explicit CLI > shared config > PATH. Invalid explicit settings never fall back."""
    if name not in TOOL_NAMES:
        raise ValueError(f"未知工具：{name}")
    selected = override if override is not None else config.get(name, "auto")
    source = "命令行配置" if override is not None else ("共享配置" if name in config else "自动检测")
    if not isinstance(selected, str) or not selected.strip():
        return _tool_error(name, source, "配置必须为 auto 或绝对路径")
    if selected.strip().lower() == "auto":
        source = "自动检测"
        candidate = shutil.which(name) if name != "python" else sys.executable
        if not candidate:
            return _tool_error(name, source, f"未在当前执行环境找到 {name}；不代表用户的另一台电脑没有安装")
    else:
        requested = Path(os.path.expandvars(selected)).expanduser()
        if not requested.is_absolute():
            return _tool_error(name, source, f"已配置路径不是绝对路径：{requested}")
        if not requested.is_file():
            return _tool_error(name, source, f"已配置路径不存在或不是文件：{requested}")
        candidate = str(requested)
    ok, version = _probe(str(candidate), name)
    if not ok:
        return _tool_error(name, source, f"可执行文件无法正常运行：{candidate}；{version}")
    return {"tool": name, "status": "ok", "path": str(Path(candidate).resolve()),
            "source": source, "version": version, "message": "检查通过", "suggestion": ""}


def _tool_error(name: str, source: str, message: str) -> dict:
    return {"tool": name, "status": "unavailable", "path": None, "source": source,
            "version": None, "message": message,
            "suggestion": "若已安装，请配置绝对路径或 PATH；若尚未安装，参见：" + INSTALL_HELP[name]}


def base_report(action: str, target: str = "") -> dict:
    return {"schema_version": 1, "action": action, "status": "ok", "target": str(target),
            "created_at": datetime.now(timezone.utc).isoformat(), "diagnostics": []}


def add_diagnostic(report: dict, severity: str, code: str, message: str,
                   file: Optional[str] = None, line: Optional[int] = None, hint: Optional[str] = None) -> None:
    item: Dict[str, Any] = {"severity": severity, "code": code, "message": message}
    if file is not None:
        item["file"] = file
    if line is not None:
        item["line"] = line
    if hint:
        item["hint"] = hint
    report["diagnostics"].append(item)
    if severity == "error":
        report["status"] = "error"
    elif severity == "warning" and report["status"] == "ok":
        report["status"] = "warning"


def emit_report(report: dict, output: Optional[str], json_stdout: bool = False) -> int:
    if output:
        p = Path(output).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        # A report path explicitly passed by the caller is a replaceable run artifact.
        p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if json_stdout:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[{report['action']}] {report['status'].upper()} {report.get('target', '')}")
        for diag in report.get("diagnostics", []):
            location = f" {diag.get('file', '')}:{diag.get('line', '')}" if diag.get("file") else ""
            print(f"  {diag['severity'].upper()} {diag['code']}{location}: {diag['message']}")
            if diag.get("hint"):
                print(f"    建议：{diag['hint']}")
        if output:
            print(f"报告：{output}")
    return 1 if report["status"] == "error" else 0


def tex_uncommented(line: str) -> str:
    """Strip TeX comments while keeping escaped \\%."""
    for i, c in enumerate(line):
        if c == "%":
            backslashes = 0
            j = i - 1
            while j >= 0 and line[j] == "\\":
                backslashes += 1
                j -= 1
            if backslashes % 2 == 0:
                return line[:i]
    return line


def read_tex(path: Path) -> str:
    return "\n".join(tex_uncommented(line) for line in path.read_text(encoding="utf-8-sig").splitlines())


def slugify(text: str) -> str:
    """Portable directory stem; caller may provide an explicit ASCII stem."""
    stem = re.sub(r"[^a-zA-Z0-9_]+", "_", text.strip().lower()).strip("_")
    if not stem:
        raise ValueError("无法由书名生成英文目录名，请提供 spec.slug（英文、数字、下划线）")
    return stem


def latex_text(text: str) -> str:
    """Escape text values, not mathematical expressions or LaTeX source."""
    escapes = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
               "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
               "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(escapes.get(c, c) for c in text)


def safe_version(value: str) -> str:
    if not re.fullmatch(r"v?\d+\.\d+", value):
        raise ValueError("版本格式必须为 1.0、1.1 或 v1.0 等")
    return value if value.startswith("v") else "v" + value


def tool_env_with_paths(*tool_results: dict) -> dict:
    env = os.environ.copy()
    dirs = []
    for result in tool_results:
        if result.get("status") == "ok":
            d = str(Path(result["path"]).parent)
            if d not in dirs:
                dirs.append(d)
    env["PATH"] = os.pathsep.join(dirs + [env.get("PATH", "")])
    return env


def bibliography_engine(project: Path) -> Optional[str]:
    """Best-effort static guess; latexmk ultimately decides required backend."""
    if not (project / "references.bib").is_file():
        return None
    cfg = project / "book-config.tex"
    text = cfg.read_text(encoding="utf-8-sig") if cfg.exists() else ""
    if "biblatex" in text:
        return "bibtex" if re.search(r"backend\s*=\s*bibtex\b", text, re.I) else "biber"
    return "bibtex"
