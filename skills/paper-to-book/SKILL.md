---
name: paper-to-book
description: 当用户明确要求将单篇或多篇关联论文整理成中文 LaTeX 技术学习书，或续写、修订已有书稿时使用。以可访问的论文 Source/PDF、官方代码和真实学习记录为依据，读薄非核心内容，讲透核心方法及必要数学推导；先提供书名、目录和大纲等待确认，再完成写作、审校、编译与交付。仅上传论文或提出技术问题时不启动写书。
---

# Paper to Book

**总目标：把论文读薄，把核心技术与真实理解难点讲透。** 书籍是供再次学习的**精炼、准确、连贯、易读的中文技术书**，不是扩写论文、通用教材、问答整理或逐句翻译。**压缩重复和非核心内容，不能压缩理解核心方法必需的数学、算法、符号解释和论证连接。** 详见 [内容取舍与复习设计](references/relearning-design.md)。

## 1. 何时启动

- **只有用户明确要求写书时，才开始书籍规划。** 单纯上传论文、代码、链接或讨论技术问题时，只做问答、核实及按需学习笔记；不得自动生成书名、目录、正文。
- **必须等待用户确认书名、目录和逐节大纲的强制暂停门槛：先在当前轮次完整展示 3 个候选书名、章／节目录、每节大纲和实验布局选项，然后结束本轮并等待用户在后续消息明确确认。未经确认不得初始化书稿、创建正式章节或开始正文；不得由 Agent 代填确认。** 已确认书稿续写或局部修订无需重新规划；改变已确认目录、多论文时间顺序或执行既有书稿的独立大范围公式修复，按相应规则先请用户确认。
- 只依据**当前确实可访问**的论文、代码、讨论及用户提供的历史记录。不能声称访问其他会话或本机文件；AI 讨论不构成论文事实的独立证据。未有真实学习记录时，不编造用户困惑。
- 兼容 ChatGPT、Claude Code、Codex 及其他支持 Markdown 指令的 Agent（包括 DSH）；使用普通 Markdown 和 Python 标准库，不依赖某一家平台的专属提示交互、工具名称、会话状态 API 或审批 UI。规划确认以用户真实的后续回复为准，脚本仅做结构与文件一致性校验，不能认证聊天消息发送者。在本地或网页端均遵循同一质量标准。脚本只在当前环境有文件与终端权限时运行；不得自动安装依赖或假称运行成功。[执行环境说明](references/tool-execution.md)

## 2. 全程生效的硬性约束

1. **事实与来源**：公式、算法、图、代码、实验条件、版本和引用须可核实。区分论文原文、官方实现与经过验证的补充推导；有冲突或不确定性就标明，绝不编造。数学语义正确性、来源可追溯性优先于字形统一。[来源分析](references/source-analysis.md) · [数学样式](references/math-style.md)
2. **最短充分的核心主线**：以真实技术依赖与原论文论证链组织内容，保留问题／约束、经核实的设计依据、计算过程、输出及后续依赖。一个机制只在一个主要位置讲透；不因去重删除必要的条件、推导、公式符号定义及技术连接。[论证链](references/paper-argument-flow.md) · [载体与去重](references/visual-first-composition.md)
3. **技术载体优先、选择性复用**：优先用**有实际解释价值**的原论文 Figure、关键公式、正式 Algorithm 和技术表格讲核心方法；选择后的核心 Figure／Algorithm 应实际入书、注明来源并在正文交叉引用。**不复制全部素材、不设数量配额，不强制每章有图或算法**；文字只补足载体不能自明的必要解释。官方代码仅在必要、可核实且许可允许时少量节选。[图表算法规范](references/visual-materials.md)
4. **数学符号可理解**：正文公式首次引入非显然变量、函数、分布、参数、上下标或索引时，须在附近定义或指向可定位的已有定义；必要时说明维度、范围、数学对象类型、条件和作用域。同一含义不必反复解释；符号表不得代替首次正文定义。逐式记录 `DEFINED/REFERENCED/STANDARD/MISSING/NEEDS_REVIEW`，核心公式有 `MISSING` 不得通过审校。[数学写作](references/math-writing.md) · [公式审计](references/formula-audit.md)
5. **术语与文体**：用户术语偏好、书籍术语表和语境判断协同生效。AI 语境中 `Agent` 默认译“智能体”，其他含义不得机械替换。正文以真实的模型、模块、数据及计算关系为中心；避免无依据地反复说“论文首先……”或制造“不是……而是……”的假对比。保留真实论文归属、数学否定和技术对照。[术语规范](references/terminology-policy.md) · [写作规则](references/writing-rules.md)
6. **固定书籍结构**：目录及正文标题最多**章、节两级**，不使用 `\subsection`。多篇论文的**主要方法章节**按可核实的首次公开时间升序排列；章内按真实技术依赖讲解，时间先后不等于继承。相邻、紧密相关的论文可合并，但不跨时间阶段造成倒序；日期不明标注后在大纲确认时处理。实验设置在**多篇论文且一篇论文一个主体章时默认置于各论文章末尾**（`per_paper`），也可由用户选择**统一放在最后一章**（`final_chapter`）；其他结构默认维持集中末章。布局必须与书名、目录和逐节大纲一同确认。只写数据、目的／方法、指标、基线，**不写实验结果与分析**；两种布局都不编造缺失实验。数学附录放正文后。[目录规范](references/book-outline.md) · [实验规范](references/experiment-setup.md)
7. **交付边界**：先技术审校，再结构级去重，再可读性与句法审校、完整的**31 项中文润色检查**，最后排版与语义回归；不得为了短句、标点或篇幅改变事实、符号、条件、引用和 LaTeX。未经用户确认不修改已确认目录。[技术审校](references/technical-review.md) · [中文润色](references/chinese-polishing.md)

若规则看似冲突，按**技术真实性／用户确认 → 核心逻辑及必要解释 → 表达可读性和术语一致 → 形式与篇幅优化**处理；低优先级优化不能破坏高优先级内容。以上是冲突处理次序，**不代表可跳过任何验收**。

## 3. 工作流程

> 先读此处的当前阶段，再按 [阶段—规范索引](references/workflow-index.md) 读取相关专项文件；不要每次机械加载全部参考材料。十三个动作仍按以下顺序完成，条件不满足时记录原因，不伪装为已执行。

### 阶段 A｜来源与学习材料（步骤 1—3）

1. **核实来源和版本**：优先论文 LaTeX Source，其次 PDF，再核对实际可访问的官方仓库及历史学习记录；保存原标题、真实 URL、代码版本／路径与材料缺口。多论文核实首次公开时间（有 arXiv 时优先最早公开的 v1）、正式发表日期与采用版本，建立升序时间线，**不把后发表当作必然继承**。[来源分析](references/source-analysis.md)
2. **提取技术与论证**：人工核实结构、输入输出、核心公式与符号、Figure、正式 Algorithm、训练／推理及实验设置；`scripts/inspect_sources.py` 仅辅助结构盘点。建立工作区 `source-map.csv`，记录来源定位、核实状态、**入书决策及理由**；按 [论证链](references/paper-argument-flow.md) 记录有来源的问题、设计依据、计算、结果和依赖。Figure／Algorithm **只筛选核心候选，不要求全量入书**。多篇逐项核实真实继承、修改、新增与移除。[技术映射模板](assets/templates/source-map.csv)
3. **整理真实理解难点**：仅从可访问的用户提问和讨论中提取真实困惑、经核实的澄清、最短理解依据及易混条件；区分已确认、验证推导、待核实和冲突，不移植聊天原话。[学习整合](references/learning-integration.md) · [笔记模板](assets/templates/learning-notes.md)

### 阶段 B｜确认目录与逐节规划（步骤 4—6）

4. **提出并确认规划**：围绕最短连续核心技术主线提出**3 个候选书名、最多章／节两级的目录及每节简洁大纲**。不因“架构／训练／推理”标签机械拆章，不按论文数量或篇幅平均分章；多论文方法章按时间线安排，未知日期说明处理方式。只设必要的核心方法章节和真实实验设置；**多篇论文一章一篇默认 `per_paper`（各论文章末尾），用户可选择 `final_chapter`（统一末章），其他结构默认 `final_chapter`**。展示三个候选书名、完整目录和**每节简洁大纲**后，必须**停止本轮，等待用户在下一条消息明确确认书名／目录／逐节大纲／实验布局**；不因“继续完成任务”而越过等待。[目录规范](references/book-outline.md) · [单篇模板](assets/templates/single-paper-outline.md) · [多篇模板](assets/templates/multi-paper-outline.md)
5. **创建工程与工作区**：仅在用户明确确认后，先将确认的大纲写入配置（含 `title_candidates`、`chapter_outline`），再将真实用户回复摘录写入独立确认记录，通过 `scripts/outline_approval.py --verify` 核对规划哈希与实验布局；**只有检查通过才允许调用 `init_book.py --approval <确认记录.json>`**。`outline_confirmed: true` 自身绝不代表用户授权。用 [配置模板](assets/templates/book-spec.example.json) 及 `scripts/init_book.py` 创建**不覆盖现有工程**的 LaTeX 书籍；可按模板手工创建。书中填写真实书名、按已确认配置显示作者（默认沿用模板 **Yang kunpeng**，封面固定保留“作者：”）、所有实际使用论文的**原标题及 URL**、可用官方代码来源；公共模板含 `main.tex`、`cover.tex`、`style.tex`、`math_macros.tex`，特殊宏包从项目 `book-config.tex` 加载。独立工作区维护 [写作状态](assets/templates/book-state.md)、[术语表](assets/templates/terminology-glossary.md)、[符号记录](assets/templates/math-symbol-register.md)、来源映射及审计报告，不默认打包到书稿 ZIP。多论文记录时间线与章节映射；全局术语偏好不可被项目写作自动覆盖。[LaTeX 兼容](references/latex-compatibility.md) · [ZIP 目录](references/zip-organization.md)
6. **逐节选择技术载体**：写正文之前规划本节的前置定义／输入、要解决的计算问题、关键机制、输出与后续用途；选择真实有价值的 Figure、Equation、Algorithm、Table 和必要官方代码。记录选中核心 Figure／Algorithm 的原论文编号、技术作用、入书位置及出处，使用工作区 [轻量清单](assets/templates/selected-core-materials.json)；**零选中允许，但须已完成筛选**。预核术语、数学新符号的定义位置；内部计划不新增用户确认门槛。[逐节规划](assets/templates/section-content-plan.md) · [载体选择](references/visual-first-composition.md)

### 阶段 C｜核心方法写作（步骤 7—8）

7. **先载体、后最短充分文字**：先安排已核实的核心 Figure、公式、Algorithm、技术表格，再以原论文真实论证链补足动机、前提、计算和必要推导。不逐行翻译伪代码、不逐项复述图、不填充泛化背景；训练／推理细节就近纳入相关计算机制，官方代码只有确需解释且可核实时才少量引用。用真实技术对象作主语，明确因果、时间和条件，不伪造作者动机；准确应用全局／项目术语表；写作与润色前显式核对 AI 语境 `Agent → 智能体`，交付前运行只读候选扫描并人工复核，不能以项目术语表空白为由跳过全局规则。Figure／Algorithm 入书需来源、标签、可用文件及正文引用。重要公式解释新符号、数学对象、前提与作用域，已定义的不重复。[论文内容](references/paper-content.md) · [写作规范](references/writing-rules.md) · [数学写作](references/math-writing.md) · [可读性](references/technical-readability.md)
8. **核对数学、图和代码**：验证原论文公式／符号、数学对象、推导、训练／推理算法与官方实现版本差异。图、算法需清晰、忠实且满足许可；代码仅使用可核实的少量官方开源节选，标仓库／版本／路径与许可。短代码不浮动、放不下整体换页；**表格和 Listing 标题都在内容上方且左对齐**，长表可分页。不得凭字母习惯改变数学符号类型，也不自造核心代码。[数学样式](references/math-style.md) · [图与算法](references/visual-materials.md)

### 阶段 D｜逐章与全书审校（步骤 9—11）

9. **逐章按固定顺序审校**：①技术事实、来源、公式及符号定义（核心公式 `MISSING` 阻断）；②按复习目的做**结构级信息去重**，保留必要技术条件及论证连接；③[技术可读性](references/technical-readability.md)与[句法标点语义](references/chinese-sentence-logic.md)检查；④[中文润色](references/chinese-polishing.md)的**31 项**及**正文准入／内部过程隔离**检查：删去与方法无关的仓库动态、来源核验声明、读者指导及本书写作决策；⑤按术语表、公式符号定义及来源复核改写是否等义；⑥运行[AutoCorrect 只读排版检查](references/chinese-typography.md)、工程预检／XeLaTeX 编译和 PDF 页面检查。AutoCorrect 诊断**不自动修复 `.tex`**，且不能取代语义审校。已确认的新书逐章修复可核实问题，不必每个细节重复请求批准；既有书稿的大范围独立公式修复仍先报告。[技术审校](references/technical-review.md) · [公式专项审计](references/formula-audit.md)
10. **实验设置与可选附录**：根据已经确认的布局执行；多论文一章一篇默认 `per_paper`；若用户选择 `final_chapter`，则在正文末章集中编排“实验设置”，各实验独立成节；若确认 `per_paper`，则在各论文主体章末尾用实验设置小节组织对应实验，不再生成全书统一实验末章。两种模式均列出测试数据、验证目的及方法、指标和基线，**不写结果、性能比较、分析**，无可核实实验时省略对应小节；论文主体章仍按时间排序。短表用 `[H]`，**同一页尽量容纳多张完整表**，只有单表超过一页才使用跨页长表。必要但冗长的背景证明在正文之后的数学附录，正文以 `\mathnote{说明}{app:标签}` 正确链接；`symbols.tex` 的符号列自然紧凑、解释列宽度充分；`review-index.tex` 只在确有多个关键复习入口时放目录后、正文前，不重复目录和正文。[实验规范](references/experiment-setup.md) · [LaTeX 规范](references/latex-compatibility.md)
11. **全书交叉复核**：沿输入—核心计算—输出追踪论证连续性、训练／推理差异与跨章引用；核对**选中的**核心图、公式、Algorithm 是否落地，扫描并不意味着全部素材必须入书。可运行 `scripts/check_core_materials.py` 检查选中素材的文件、环境、标签与正文引用；脚本不能证明许可、数学意义或 PDF 清晰度。复核多篇时间顺序及真实关系、术语（重点定位 AI “代理”误译候选）、符号首次定义、学习难点、重复内容、正文纯化和31项润色；修复遗漏后重做相关技术审校，不擅改已确认大纲。[技术审校](references/technical-review.md) · [论证链](references/paper-argument-flow.md)

### 阶段 E｜交付与续写（步骤 12—13）

12. **编译、逐页检查和交付**：实际环境允许时用 `scripts/check_project.py`、`scripts/build_book.py`、`scripts/render_pdf.py` 预检、XeLaTeX 编译并逐页查看图、公式、Algorithm、表格／Listing、引用、空白页和页面连续性。核对 `\BookPaperSources` 的真实原标题／链接、`\BookCodeSources`、占位符及正文遗留取证语气；表格与 Listing 标题上方左对齐，实验短表不得机械“一表一页”，不能用无意义文字填白。逐章及交付前运行 `scripts/lint_chinese_prose.py`：需读取 JSON 的 `status`，`ok` 才是排版未发现问题，`issues/error/unavailable` 不能当通过；仅验证版本为 AutoCorrect **2.16.3**，不含二进制也不自动下载。用 `scripts/package_book.py` 打包并尽量在干净解压环境独立编译，交付**同名 PDF 与完整源码 ZIP**；跳过任何必需步骤必须标明未验收。[工具执行](references/tool-execution.md) · [ZIP 规范](references/zip-organization.md)
13. **续写与修订**：先读取已有书稿、已确认大纲、工作状态、时间线、来源映射、项目术语表和符号首次定义；仅改必要部分，并核对跨章引用、图算法和编译。新增论文若影响已确认的时间顺序，先提交受影响目录供确认；独立大范围公式修复先只读审计并请用户确认修改范围。初版 `v1.0`，此后每次版本号递增 `0.1`（`v1.9 → v2.0`），保留历史版本。[修订及交付](references/workflow-index.md)

## 4. 工具执行与检查状态

- 可用 Python CLI：`inspect_sources.py`、`outline_approval.py`、`init_book.py`、`check_core_materials.py`、`check_terminology.py`、`check_prose_leakage.py`、`check_project.py`、`build_book.py`、`render_pdf.py`、`package_book.py` 和 `lint_chinese_prose.py`，均位于 `scripts/`；参数以各脚本 `--help` 为准。路径配置、缺失软件提示、降级和操作系统差异见 [工具执行规范](references/tool-execution.md)。不自动安装 Python、TeX、字体、宏包或其他共享软件。
- **AutoCorrect 是特例**：用户手动放置 Windows x64 / Linux x64 二进制到 `vendor/autocorrect/` 指定目录；脚本自动选择平台，直接对 `.tex` 执行只读检查，**不运行 `--fix`**。只有实际检查、版本验证和 JSON 解析均通过且无诊断才能标 `ok`；发现诊断为 `issues`，异常为 `error`，不可用为 `unavailable`。工具不可用时仍做其他审校，但不能声称排版自动验收通过。[中文排版](references/chinese-typography.md)
- 区分**技术审校、术语检查、公式符号覆盖、论证逻辑、中文可读性、AutoCorrect、编译和 PDF 视觉验收**。自动脚本仅报告可确定的结构问题；脚本成功或测试通过不等于书稿技术、版权和语言质量合格。缺少运行环境时提供可执行的本地命令并逐项说明 `NOT_RUN`，不要虚报。

## 5. 按需读取参考规范

从 [阶段—规范索引](references/workflow-index.md) 找到当前阶段必读文件和模板；后续再按问题读取专项细节。**不因按需加载而忽略上面的硬性约束和每阶段验收门槛。**
