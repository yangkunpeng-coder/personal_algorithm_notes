# 跨平台脚本、共享工具环境与执行规范

## 1. 适用范围与边界

- 同一套 `paper-to-book` 规范适用于本地 Codex、Claude Code、其他有终端权限的 Agent、网页版 AI、用户手动终端与自行开发的 Agent。平台仅决定能否执行脚本，不改变论文分析、用户确认、技术审校和交付要求。
- **本地有工具 ≠ 当前 AI 可访问该工具**。先判断运行进程是否能够访问相应文件系统和命令执行能力；网页版 AI 不能因为用户电脑已安装 XeLaTeX 就声称自己已调用。可在当前平台提供的沙箱运行，或生成本地可执行命令交用户运行。
- `scripts/` 仅包含标准 Python 脚本源码，不包含 Python 解释器、LaTeX 发行版、字体、PDF 渲染程序或平台 SDK；不安装、升级、卸载软件，不修改系统环境变量。
- 脚本承担可确定的工程操作：建工程、素材结构盘点、静态检查、调用编译器、渲染 PDF、独立编译验证和打包；**不能**替代数学论证、论文事实核对、真实链接验证、图片版权判断、中文技术润色及 PDF 实际视觉审阅。

## 2. 共享配置与软件路径优先级

共享工具配置位于 **Skill 目录之外**，其他 Skill 亦可使用。可以使用 `--tools-config /绝对路径/tools.json` 显式指定；省略时默认查找：

- Windows：`%APPDATA%/agent-tools/tools.json`
- macOS：`~/Library/Application Support/agent-tools/tools.json`
- Linux：`$XDG_CONFIG_HOME/agent-tools/tools.json`（未设置时为 `~/.config/agent-tools/tools.json`）

示例位于 `assets/templates/tools.example.json`，复制到上述位置后再改动，**不要**将包含个人真实绝对路径的配置文件打包进 Skill 或书籍 ZIP。

```json
{
  "python": "auto",
  "xelatex": "auto",
  "latexmk": "auto",
  "bibtex": "auto",
  "biber": "auto",
  "pdftoppm": "auto",
  "pdfinfo": "auto",
  "kpsewhich": "auto"
}
```

每个工具独立解析：**命令行显式路径 > 共享配置中的绝对路径 > `auto` 自动检测（Python 为当前解释器，其他工具查询当前执行环境 `PATH`）**。支持工具混合使用。明确指定的路径不存在、不为绝对路径或执行失败时直接报错，不能偷偷改用其他安装版本。输出报告保留实际使用的工具路径、来源、版本及状态。

**Python 的启动路径是前提**：如果 `python` 命令不可用，用户或 Agent 应使用已有解释器的完整路径启动 `scripts/*.py`；`tools.json` 的 `python` 项只能被启动后的脚本检测，不能自行启动 Python。

## 3. 检查与安装提醒

首次需要调用脚本时检查 Python；首次编译时检查 XeLaTeX、latexmk、所需 BibTeX/Biber、LaTeX 宏包和中文字体；需要渲染时再检查 Poppler `pdftoppm`。`bibtex`、`biber`、`pdfinfo`、`kpsewhich` 及 Pillow 是否必需，取决于当前任务，不因单个非必需工具缺失而中断所有工作。

检测结果分为：

1. **已找到且可以运行**：记录可执行文件路径、版本和检测方式。
2. **未检测到**：只说明当前执行环境没有发现，不能据此断言用户电脑未安装；同时提示“已安装可配置绝对路径或 PATH，未安装请安装”，并提供官方来源。
3. **用户明确配置错误**：报告具体无效路径及修改方式，禁止静默回退。
4. **已找到工具但宏包／字体或权限不满足**：指出具体缺失项，建议使用现有发行版的包管理器补齐，不要求重装整个环境。
5. **当前平台无法运行工具**：标记 `not_run`／“未执行”，而非“检测通过”或“用户未安装”。继续完成不依赖本地工具的工作，但不得宣称 PDF 已编译、渲染或通过验收。

官方安装入口（仅用于提醒；不替用户安装）：Python `https://www.python.org/downloads/`；TeX Live `https://www.tug.org/texlive/`；MiKTeX `https://miktex.org/`；Poppler `https://poppler.freedesktop.org/`；Biber `https://ctan.org/pkg/biber`。按 Windows、macOS、Linux 的实际系统指导安装或配置，安装后**重新执行检测**才标记可用。

环境检测示例：

```bash
python scripts/check_environment.py --mode full --check-packages --report env-report.json
python scripts/check_environment.py --mode compile --tools-config /path/tools.json --xelatex /path/to/xelatex
```

`writing` 模式只要求 Python；`compile` 需要 XeLaTeX+latexmk；`render` 需要 `pdftoppm`；`full` 两者都需要。可传入 `--project /path/to/book`，在编译模式下根据现有 `references.bib` 与 `book-config.tex` 初步判断当前项目需要 BibTeX 或 Biber；这个判断仍需与实际文献配置核实。宏包检测依赖可选 `kpsewhich`；编译测试和人工视觉检查是更进一步的验收。

## 4. 统一命令行与执行阶段

所有脚本均使用 Python 标准库，支持 `--help`，具备文本诊断、`--json` 标准输出和 `--report` JSON 报告，返回退出码 `0`（无阻断错误）或 `1`（阻断错误）。报告的 `status` 可以为 `ok`、`warning`、`error`，另列 `diagnostics` 的 `severity`。`warning` 不表示通过审校；失败必须提示未完成的操作与修复建议。

**以下是已实现的接口**（将 `python` 换为实际 Python 启动命令；路径可以含中文和空格）：

```bash
# 在正式写书指令后进行：只盘点结构，不能自动判断核心技术
python scripts/inspect_sources.py --source /papers/source.zip --report source-inventory.json

# 仅用户确认书名、目录与大纲后。spec 示例见 assets/templates/book-spec.example.json
python scripts/init_book.py --spec /work/book-spec.json --output-dir /work/books --workspace /work/book-notes

# 按章及全书执行：静态检查只读，疑似问题需人工判断
python scripts/check_project.py --project /work/books/example_book_v1.0 --report checks.json

# 在有终端及相应工具权限的执行环境中编译
python scripts/build_book.py --project /work/books/example_book_v1.0 --tools-config /config/tools.json --report build.json

# 生成逐页 PNG；AI/用户必须查看实际图片
python scripts/render_pdf.py --pdf /work/books/example_book_v1.0/main.pdf --output-dir /work/renders --contact-sheet --report render.json

# 默认先做只读静态检查，再干净解压、独立编译；成功后输出同名 PDF+源码 ZIP
python scripts/package_book.py --project /work/books/example_book_v1.0 --output-dir /work/delivery --tools-config /config/tools.json --report package.json
```

- `init_book.py` **同时要求**包含三候选书名、逐节大纲的完整配置，以及 `--approval` 指向的独立用户确认记录。`outline_confirmed: true` 不足以获准建书。先通过 `outline_approval.py --record --user-reply`（用户真实的后续消息）生成记录、`--verify` 核对 SHA-256，再初始化。多篇一章一篇默认 `per_paper`，可选择 `final_chapter`，其他结构默认集中末章；布局与书名、目录、逐节大纲须一起确认。不会自行推断来源或改写论文。生成的章节只是空框架，不等于写作完成。工作记录目录在书籍工程之外。
- `inspect_sources.py` 支持 LaTeX 文件、目录和 ZIP，不执行 ZIP 内的代码，不自动从 PDF 恢复准确的公式和算法。结果需结合论文阅读，纳入 `source-map.csv`，不要把清单当作已核实的论断。
- `check_project.py` 只报告可确定的结构错误与可疑排版痕迹，不机械删除正文路径或改写数学公式；未覆盖的 LaTeX 动态路径、引用、数学语义继续交由实际编译和审校核对。
- `build_book.py` 使用 `latexmk -xelatex`，配置的工具目录只添加到该子进程的 `PATH`，不修改系统配置；编译日志保留在工作书籍目录。Biber/BibTeX 由文献配置及 latexmk 调用，缺少当前需要的引擎时必须明确处理。
- `render_pdf.py` 需要 Poppler 的 `pdftoppm`；总览图选项需要 **可选** Pillow，缺少时仍可生成逐页 PNG，报告总览未生成。不负责判定页面是否美观。
- `package_book.py` 禁止覆盖现有交付物，排除临时日志，拒绝符号链接与路径穿越；默认在临时目录干净解压编译，通过后交付同名 PDF 和 ZIP。`--skip-verify` 是显式降级选项，**只生成源码 ZIP**，必须标注未通过独立编译，不能冒充完成交付。
- 输出报告应放在独立工作目录；重跑时可更新**显式指定**的报告文件。书籍项目、源文件、已存在的交付物则禁止静默覆盖。工具缺失或脚本异常时，保留错误与未执行事项，必要时由用户在本地终端运行。

## 5. 跨平台的质量边界

- **本地 Codex/Claude Code**：在拥有权限时直接使用相同 Python CLI；不得假设用户已经授权全部文件访问和软件安装。
- **网页版 ChatGPT 等 AI**：可以读取用户提供的 Skill 与论文，在平台**实际可用的执行环境**运行脚本；不能调用无连接的用户本机环境。没有执行环境时提供已生成内容和精确的本地执行命令，并明确不能验证的环节。
- **自定义 Agent**：可通过 `subprocess` 启动脚本，读取标准 JSON 报告与退出码，不需要调用平台专属 API。Agent 负责决定步骤与理解报告，不能把未执行的步骤标记为成功。
- **人工终端**：遵循同一帮助信息与配置文件完成相同工程操作。
- 无论平台，规划阶段只展示书名、目录、逐节大纲与实验布局，**结束当前轮等待真正的下一条用户确认消息**；只有核对确认记录后才能调用建书脚本。ChatGPT、Claude Code、Codex、DSH 均使用平台中立的 Markdown、JSON 和标准 Python CLI；不得要求专有审批 UI，也不能用 Agent 自己生成的“确认”冒充用户授权。所有技术、数学、润色、来源、许可和逐页视觉要求保持一致。

## 6. Skill 内置 AutoCorrect（非共享依赖）

此项是对上述**共享 TeX/Python 环境约定的补充**，并不要求安装 AutoCorrect 到系统，也不修改已有工具路径优先级。AutoCorrect 特例：用户**手动**将 Windows x64 与 Linux x64 的程序分别放入 `vendor/autocorrect/windows-x64/autocorrect.exe` 和 `vendor/autocorrect/linux-x64/autocorrect`；脚本只按当前平台选择这两个固定路径，不从 PATH、共享 `tools.json` 或网络回退。Linux 需有可执行权限。

```bash
python scripts/lint_chinese_prose.py --target /path/to/book --report /path/to/workspace/autocorrect-report.json
python scripts/lint_chinese_prose.py --target /path/to/book/chapters/chapter01.tex --fail-on-issues
```

脚本支持 `--help`，输出 JSON，默认只报告；明确不使用 `--fix` 或自动改写 `.tex`。逐章与交付前执行，检查 `.tex` 的原生 LaTeX 解析，保护数学、宏、引用和代码；存在诊断时仍需人／Agent 判断。`0` 表示命令执行完成（默认发现诊断也可能为 0）、`1` 表示指定 `--fail-on-issues` 且发现问题、`1` 也表示缺工具／异常（以 JSON `status` 区分）；必须**同时查看 JSON `status`**。其他平台、不存在或无权限时标记 `unavailable`。放置说明见 [AutoCorrect 目录](../vendor/autocorrect/README.md)；可选排版配置见 [模板](../assets/templates/autocorrectrc.example)。


## 7. AutoCorrect v2.16.3 的退出码与 JSON 状态

本节补充第 6 节，不改变原有工具配置优先级与 `--fix` 禁令。运行 `python scripts/lint_chinese_prose.py --target /path/to/book --report /path/to/report.json` 时：

- 只有报告 `status: "ok"` 且 `version_status: "verified"` 才表示**排版形式检查已执行且未发现诊断**，不表示语义与技术审校合格。
- `status: "issues"` 表示确实发现候选排版问题：默认脚本退出码仍可能为 `0`；需读取 JSON，或在 CI/本地验收添加 `--fail-on-issues` 将有问题的检查视为失败。
- `status: "error"` 表示工具执行、报告结构、文件读取、版本兼容性或解析存在异常，**不允许**冒称完成检查。
- `status: "unavailable"` 表示当前环境没有可用的指定平台二进制；用户本机可能仍已放置程序，但当前执行环境未必能访问。
- `verified_version` 固定为当前完成真实验证的 `2.16.3`。如果 `tool_version` 与之不符，`version_status` 标为 `mismatch` 或 `unknown`，本次报告不作为已通过检查的证据。新版本应先补测再更新支持范围。
- `summary` 统计本次已检查文件数与各文件的 `ok`、`issues`、`error` 数量。每个文件保留原始 `diagnostics` 及 `issue_count`。检查报告必须与技术审校、中文可读性审校分开保留。

脚本默认不写入书稿、不会调用系统 PATH 内另一版本的 AutoCorrect、不会自动下载或覆盖用户已有二进制。


## 可选只读正文与术语候选扫描

以下工具不需要 AutoCorrect，也不改动书籍：

```bash
python scripts/check_terminology.py --project /path/to/book --report /path/to/term-report.json
python scripts/check_prose_leakage.py --project /path/to/book --report /path/to/prose-report.json
```

术语候选“代理”可能是合法 proxy 概念，正文候选也可能是准确的必要来源说明；必须结合论文语义与章节内容判断。工具只报告候选并保留原文，不能自动替换、自动删除或仅凭 `ok` 宣称全部语义验收通过。

## 6. 通用规划确认命令（所有平台相同）

> 只有在用户看到完整规划，并在**后续消息明确确认**之后执行。下列路径可换成当前环境实际路径；不要假定可访问用户本机磁盘。

```bash
python scripts/outline_approval.py --spec /work/book-spec.json --record /work/outline-approval.json --user-reply "【从用户后续确认消息准确摘录】"
python scripts/outline_approval.py --spec /work/book-spec.json --verify /work/outline-approval.json
python scripts/init_book.py --spec /work/book-spec.json --approval /work/outline-approval.json --output-dir /work/books --workspace /work/book-workspace
```

- 若用户未确认、未提供三候选书名、目录／逐节大纲缺失、实验布局有歧义，立即停在规划阶段；不得通过伪造 `user-reply` 绕过。
- 记录只校验文件的一致性，**不能认证聊天身份**。真实确认需由当前 Agent 检查对话。工具无终端权限时，停留在用户已确认的规划状态并明确指出尚未初始化。
