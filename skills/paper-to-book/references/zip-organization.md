# LaTeX 书籍 ZIP 目录规范

## 目录结构

```text
[book_name]_v[version]/
├── main.tex             # XeLaTeX 入口
├── style.tex            # 排版模板
├── math_macros.tex      # 数学宏模板
├── cover.tex            # 封面模板
├── review-index.tex     # 可选：短的可点击快速复习索引（正文前）
├── symbols.tex          # 可选：符号约定表
├── math-appendix.tex    # 可选：数学附录
├── references.bib       # 若有：参考文献
├── book-config.tex       # 可选：书籍专有宏包或文献配置
├── chapters/
│   ├── chapter01.tex
│   ├── chapter02.tex
│   └── ...
├── figures/             # 若有：图片
└── codes/               # 若有：核心代码
```

## 规则

1. 打包：ZIP 文件名与唯一顶层目录同名。
2. 命名：使用小写英文、数字和下划线；章节从 `chapter01.tex` 连续编号。
3. 版本：从 `v1.0` 开始，每次递增 `0.1`（`v1.9 → v2.0`）。
4. 模板：从 Skill 的 `assets/templates/` 复制 `main.tex`、`cover.tex`、`style.tex` 和 `math_macros.tex`；填写 `main.tex` 的书籍信息、原论文标题与链接、官方代码链接（若有）及章节引用；书籍特有依赖使用可选 `book-config.tex`，不修改 Skill 通用模板。
5. 资源：保留全部编译依赖、引用文献与有效路径；已有资源无需强制重命名。
6. 编码：新建文本文件使用 UTF-8。
7. 清理：排除日志、临时文件、缓存及无关副本。
8. 安全：禁止绝对路径、`..` 路径穿越、指向包外的符号链接和设备文件。
9. 验收：解压后可使用 XeLaTeX、必要的 BibTeX/Biber 等辅助工具编译，无重复标签或未定义引用，PDF 内容与排版正常；PDF 与 ZIP 同名（扩展名不同）。
10. 可选内容：仅在需要时从 `assets/templates/` 复制并填写 `review-index.tex`、`symbols.tex`、`math-appendix.tex`；复习入口放目录后、正文前，空间足够时与目录同页；符号表放正文前，数学附录放实验章节之后；两种跨页跳转均需可点击且目标有效，索引不重复摘要和正文。

## 写书工作区（不默认进入交付 ZIP）

书籍规划与持续写作时，另行保存如下工作文件，用于长篇、跨轮次和多论文的可追溯管理：

```text
book-workspace/
├── source-map.csv       # 核心素材证据、入书决策、重要学习难点与正文目标
├── learning-notes.md    # 真实理解难点、已核实结论、最短依据与复习落点
└── book-state.md        # 已确认的大纲、逐章进度、术语符号及检查状态
```

对应空白模板位于 `assets/templates/`。这些是编辑工作记录，不是书籍内容；不自动复制到 `[book_name]_v[version]/`，也不需要强制出现在最终 LaTeX 源码 ZIP。续写时保留并更新它们，不能以虚构状态代替实际完成的核验。

最终打包前对照 [技术审校规范](technical-review.md) 检查原论文完整链接、必要代码许可、全部图和引用依赖，清除书稿中的未填写占位符；解压到干净路径编译，不依赖包外工作区文件。

## 自动打包与验收（可选执行方式）

有终端与编译权限时可运行 `scripts/package_book.py`：检查工程、排除编译中间文件、拒绝路径穿越和符号链接，在独立临时目录干净解压并重新编译，成功后生成同名源码 ZIP 和 PDF。其工具路径来自共享配置或自动检测，详见 [跨平台执行规范](tool-execution.md)。`--skip-verify` 只在明确无法编译且用户接受源码交付时使用，仅输出 ZIP，并标明**未通过独立编译验收**；不可把这种降级称为完整 PDF+ZIP 交付。
