---
name: report-to-latex
description: 将一份中文技术报告 Markdown 转成可独立编译的 LaTeX 工程，按需加出 XeLaTeX PDF 和 Pandoc Word。用于项目汇报、算法实现报告和实验报告，保留图表、公式、指标和作者归因，并支持中文审校与版面验证。
---

# Report to LaTeX

用 Markdown 承载内容，用模板控制版式，用脚本完成可复现的转换。此流程改编自 paper-to-book 的中文审校、数学审计、LaTeX 模板和编译渲染流程。

## 1. 核对输入与审校范围

确定源 Markdown、资料根目录、交付目录和用户已确认的版本。读取 [报告审校清单](references/report-review.md)，统计章节、图、表、公式和来源链接。

按用户授权做轻量润色。需要改字句时，在临时目录保存一份完整的审校副本，转换时用 `--reviewed` 传入，配图和资料仍以源 Markdown 的位置解析。涉及指标、算法含义或归因的疑点要对照原始记录，记录需要用户裁决的内容。

## 2. 生成工程并选择交付格式

入口接收一份 Markdown。先生成 LaTeX 工程，再执行选中的导出。按用户点名的交付格式传参，省略格式选项时只交付工程。

```text
python scripts/convert_report.py SOURCE.md --output-dir NEW_PROJECT --source-root REPOSITORY --audit WORK/conversion.json
```

| 参数 | 输出 |
| --- | --- |
| 省略格式选项 | LaTeX 工程 |
| `--word` | LaTeX 工程和 Word |
| `--pdf` | LaTeX 工程和 PDF |
| `--word --pdf` | LaTeX 工程、Word 和 PDF |

转换使用 Python 3.10+ 和 Pandoc（已用 3.10.2 验证）。Word 由 Pandoc 读取与 LaTeX 共用的审校内容，用 [Word 样式模板](assets/templates/reference.docx) 输出原生公式、表格和内嵌图片。PDF 编译使用含 ctex、Fandol 和 Libertinus 的 TeX Live 或兼容发行版，以及 XeLaTeX、latexmk。PDF 逐页预览使用 `--render-dir`。Word 遇到 PDF 配图时，用 Poppler 的 pdftoppm 渲染其首页。

脚本将源稿解析为 Pandoc 文档结构，保留公式与表格单元格，配对显式图注和表题，复制本地 PNG、JPEG 或 PDF 配图。正文的公开链接保持可点击，本地资料链接跳转到附后的相对路径索引。源稿可用开头的一级标题或 YAML 的 `title` 提供标题。版本可用开头的 `版本 vX.Y` 或 YAML 的 `version` 提供，作者和日期使用源稿提供的元数据。

需要无链接的提交版时，传入 `--no-links`。该选项作用于本次各格式，清理句末资料引用，把正文内承担语义的链接转成普通文字，并省去资料索引。核对转换清单中的 `output_link_count` 和交付文件的链接。

图注用紧随独立图片的 `*图 1　说明*`，表题用紧邻表格之前的 `**表 1　说明**`。输出使用 [入口模板](assets/templates/main.tex)、[报告样式](assets/templates/style.tex) 和 [数学宏](assets/templates/math_macros.tex)。校对时将版式调整写入样式，将报告专属调整写入生成的工程。

## 3. 核对选中的交付文件

核对 `main.tex`、正文、样式、配图和转换清单。清单中的 `artifacts` 记录已生成的文件，`export_errors` 记录选中格式的失败原因。附加导出失败时，已生成的工程和成功的导出可继续使用。

- PDF 检查最终编译日志，逐页检查公式、长表、图中文字和跨页。日志和渲染中间产物放在工作目录。修改 LaTeX 后，可单独重新编译。
- Word 检查原生公式、表格、图表编号、分页和中文字体。按 [报告审校清单](references/report-review.md) 与源稿核对。如修改了正文内容，从同一份审校稿重新生成各格式。

```text
python scripts/build_report.py NEW_PROJECT --work-dir WORK --render-dir WORK/pages
```

