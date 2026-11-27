# LaTeX 兼容配置与参考文献

1. 原始 `style.tex`、`math_macros.tex`、`cover.tex` 固定复制，不修改；新书只需填写 `main.tex` 的书籍信息和章节引用。
2. 默认算法使用 `algorithm` + `algpseudocode`。原论文使用不同算法环境时，先识别语法；可在书籍根目录新建可选 `book-config.tex`，重定义 `\BookAlgorithmSetup` 以加载兼容宏包，避免同时加载相互冲突的算法包。仅转换排版语法，不改变算法步骤。
3. 默认参考文献采用 BibTeX：核实文献元数据后创建 `references.bib`，正文用 `\cite{key}`；`main.tex` 会自动使用 `unsrt` 输出参考文献。不得编造条目或引用键。
4. 如果论文需要 `biblatex`/Biber，可在书籍的 `book-config.tex` 加载并设置 `biblatex`，重定义 `\BookBibliography` 为 `\printbibliography`；不要混用 BibTeX 和 Biber 配置。
5. 书籍特有的算法、绘图、文献宏包放在项目的 `book-config.tex`，并随源码 ZIP 交付；不得改动 Skill 原模板。若宏包必须更早加载或确有冲突，仅调整书籍副本 `main.tex`，验证后交付。
6. 分页：`main.tex` 的正文入口避免双面奇数页强制留白；**实验章短表使用 `experiment-table.tex` 的 `[H]` 定位（由 `style.tex` 加载 `float`）**，同页空间足够时连续放置多张完整表格，当前页放不下才移到下一页。禁止每个实验表前后强制 `\clearpage`／`\newpage`、逐实验 `\include` 或让普通短表浮动到单独浮动页；**单张表格本身超过一页**时改用 `experiment-longtable.tex` 自动分页并重复表头。短核心代码采用 `assets/templates/core-code.tex` 的 `minipage` + 非浮动 `lstlisting[style=corecode]`：当前页空间足够则紧随正文和前一个表格，空间不足才整体移至下一页；不再使用 `float=htbp`（容易被推到页底，造成表格与代码之间的大片空白）。代码超过一页时不得用 `minipage` 强塞，须按真实计算步骤筛选/拆分或允许合理分页。表格和 Listing 的标题一律在内容**上方且左对齐**；`table` 的 `\caption` 必须在 `tabularx` 前，`lstlisting` 使用 `captionpos=t`，长表 `longtable` 的 `\caption` 保持首行。不得强制缩小字体或制造过大空白。
7. 使用 `latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex` 完成多轮编译和必要的 BibTeX/Biber 调用。检查未定义引用、重复标签、缺少文献、算法宏包冲突，以及空白页、表格和代码分页；有问题时修复并重新编译。

需要同时使用 `algorithm2e` 和 `biblatex` 时，项目根目录的 `book-config.tex` 可写为：

```latex
\renewcommand{\BookAlgorithmSetup}{\usepackage[ruled,vlined]{algorithm2e}}
\usepackage[backend=biber,style=numeric,sorting=none]{biblatex}
\addbibresource{references.bib}
\renewcommand{\BookBibliography}{\printbibliography}
```

默认配置无需创建 `book-config.tex`。原论文使用的 `algorithmic` / `algpseudocode` / `algorithm2e` 命令不通用，引用前应确认所用环境和语法一致。

## 来源与可选模板预检

1. `main.tex` 中 `\BookPaperSources` 必须至少包含一条已取消注释的 `\PaperSource{原论文原标题}{真实 URL}`，否则模板会报告错误并停止编译；多篇论文应逐篇列出。模板无法自动判定 URL 的真实性，交付前必须人工核实标题、链接及数量。
2. 代码来源是可选项：仅在有实际官方仓库时填写 `\CodeSource`；无需为无官方代码的论文虚构来源。
3. `symbols.tex` 默认用 `xltabular` 的 `l + X` 列型：第一列按符号实际宽度自动收窄，第二列填满剩余宽度并正常换行，多页继续重复表头。`style.tex` 已加载 `xltabular`（执行环境需安装此宏包）；禁止机械使用 `p{0.31\textwidth}` 等过宽的符号固定列。符号直接写于 `\( ... \)` 中，例如 `\(x_t\)`、`\(\vect{x}\)`，不可把 `x_t` 放入 `\text{...}`。过长记号不能无限拉宽自然宽度列；应先简化表内形式、在含义列或正文写明完整表达，必要时单独改成可换行的受控宽度列并复核排版。不要保留空数学单元、`【填写...】` 或未说明含义的符号行。
4. 编译前确认书籍专用配置文件、图像路径、正式算法包、附录标签与正文 `\mathnote` 引用对应。编译成功也不能代替数学、来源及 PDF 页面验收。

## 脚本化编译与环境诊断（可选执行方式）

跨平台运行、手动和自动软件路径、安装提醒、脚本 CLI 及降级边界见 [跨平台执行规范](tool-execution.md)。具备本地终端权限时，先按实际任务运行 `scripts/check_environment.py`，再使用 `scripts/check_project.py`（静态检查）、`scripts/build_book.py`（latexmk/XeLaTeX 编译）与 `scripts/render_pdf.py`（生成 PDF 逐页 PNG）。缺少工具时应提醒配置现有安装路径或由用户自行安装，**不得自动安装**，也不得用“编译成功”代替逐页视觉验收。脚本报告中的疑似问题由 AI 结合论文、LaTeX 和实际页面人工判断，不允许机械批量修复。


## 数学系统初始化与公式回归检查

1. 数学对象、数学字体、上下标和公式环境的细则见 [数学样式规范](math-style.md)；来源忠实性、数学语义和修复过程见 [公式专项审计](formula-audit.md)。现有 `style.tex` 和 `math_macros.tex` 不因个别书籍记号差异而修改；论文专用宏通过书籍的 `book-config.tex` 或章节本地定义处理。
2. 创建新工程、更新数学宏／宏包／字体配置、或遇到未定义数学命令时，在**工作区**先测试一页代表性的数学内容：变量、希腊字母、向量、矩阵、张量、标准数集、`\mathcal`、期望、求和、积分、`\dd`、上下标、`\norm`、`\inner`、`\trans`，以及编号公式、`\eqref`、中文行内数学。不要仅根据加载了宏包便宣称通过。
3. 编译后检查错误、未定义引用、重复标签、数学字体缺失和 `Overfull \hbox` 等日志，并渲染测试页面；确认数学粗斜体、上下标、基线、括号、公式编号及链接实际正常。当前样式的 `\allowdisplaybreaks[2]` 可能允许多行公式跨页，必须特别查看关键连续推导是否被不合理拆开；必要时仅在书籍副本局部调节分页。
4. 交付前按 [公式专项审计](formula-audit.md) 同时检查来源、语义、LaTeX、PDF 四层，不能将静态脚本或 XeLaTeX 的通过认定为数学内容正确；不能在无法检查 PDF 时将视觉验收标为完成。

## 可选快速复习入口的超链接检查

- 当书籍使用 `review-index.tex` 时，按 `main.tex` 在目录之后、正文之前加载，使用简短主题和 `\hyperref[真实标签]{目标说明}` 指向最有助于恢复理解的图、公式、Algorithm、表格或章节；没有多个有价值的入口时不要生成该文件。
- 优先与目录同页排版，不要人为插入 `\newpage` 或独立的空白页。只有剩余空间不足时才自然分页；不能为凑索引增加无意义内容。
- 静态检查确认交叉引用标签存在，至少完整执行两轮 XeLaTeX／latexmk 后在实际 PDF 中点击核验目标。`\hyperref` 标签检查只是机械验证，不能代替检查是否跳到了真正有助于重新学习的位置。

## 封面模板与作者标注验收

使用现有 `cover.tex` 模板生成封面，默认不重写布局。`main.tex` 中 `\BookAuthor` 从用户确认的 `author` 配置填入，模板必须显示“作者：\BookAuthor”。需自定义封面时由用户明确指定；无此要求时只能修改配置值，不能移除模板字段。执行 `scripts/check_project.py` 校验模板加载、作者宏非空与固定标注，并在 PDF 首页实际核对；静态检查不能替代视觉验收。
