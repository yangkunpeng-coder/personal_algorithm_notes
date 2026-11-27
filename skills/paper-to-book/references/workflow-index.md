# 阶段—规范索引与规则职责

本文件帮助 Agent 按任务读取参考文件；`SKILL.md` 中的启动条件、七项全程约束、用户确认门槛和交付验收始终生效。**按需加载不等于跳过规范**：进入某阶段前读取对应“主要规范”，遇到特定内容再补读“专项规范／模板”。

## 执行阶段与入口

| 阶段及步骤 | 当前动作 | 主要规范（必读） | 按需使用的模板、脚本与专项规则 | 通过标准 |
|---|---|---|---|---|
| A：1—2 | 来源、版本、时间线、技术提取、论证链 | [source-analysis.md](source-analysis.md)、[paper-argument-flow.md](paper-argument-flow.md) | `inspect_sources.py`、[source-map.csv](../assets/templates/source-map.csv)、[math-style.md](math-style.md)、[visual-materials.md](visual-materials.md)、[术语偏好](../assets/terminology-preferences.md) | 事实可溯源，来源／版本清楚，核心素材完成筛选 |
| A：3 | 真实学习障碍 | [learning-integration.md](learning-integration.md) | [learning-notes.md](../assets/templates/learning-notes.md) | 未虚构历史困惑，已区分核实状态 |
| B：4 | 书名与大纲确认 | [book-outline.md](book-outline.md)、[relearning-design.md](relearning-design.md) | [single-paper-outline.md](../assets/templates/single-paper-outline.md)、[multi-paper-outline.md](../assets/templates/multi-paper-outline.md) | 展示 3 个书名／两级目录／每节大纲／实验布局，结束本轮等待用户独立确认 |
| B：5 | 建立工程与工作区 | [latex-compatibility.md](latex-compatibility.md)、[zip-organization.md](zip-organization.md) | `outline_approval.py`、`init_book.py`、[book-state.md](../assets/templates/book-state.md)、[terminology-glossary.md](../assets/templates/terminology-glossary.md)、[math-symbol-register.md](../assets/templates/math-symbol-register.md) | 用户确认记录与书稿配置哈希匹配；工程与工作区分离，模板和真实来源信息完整 |
| B：6 | 逐节载体、术语、符号计划 | [visual-first-composition.md](visual-first-composition.md)、[paper-argument-flow.md](paper-argument-flow.md) | [section-content-plan.md](../assets/templates/section-content-plan.md)、[selected-core-materials.json](../assets/templates/selected-core-materials.json)、[terminology-policy.md](terminology-policy.md) | 核心技术路径与选中素材明确，不设图算法数量配额 |
| C：7 | 逐章正文 | [paper-content.md](paper-content.md)、[writing-rules.md](writing-rules.md)、[visual-materials.md](visual-materials.md) | [math-writing.md](math-writing.md)、[technical-readability.md](technical-readability.md)、[terminology-policy.md](terminology-policy.md) | 核心 Figure／Algorithm 选中即落地，论证和符号解释完整 |
| C：8 | 数学、图、代码核实 | [math-style.md](math-style.md)、[math-writing.md](math-writing.md)、[visual-materials.md](visual-materials.md) | [formula-audit.md](formula-audit.md)、[math-symbol-register.md](../assets/templates/math-symbol-register.md) | 计算、版本、维度、来源和许可无实质错误 |
| D：9 | 逐章审校 | [technical-review.md](technical-review.md)、[formula-audit.md](formula-audit.md) | [technical-readability.md](technical-readability.md)、[chinese-sentence-logic.md](chinese-sentence-logic.md)、[chinese-polishing.md](chinese-polishing.md)、[chinese-typography.md](chinese-typography.md) | 技术→结构去重→可读性→句法→31 项润色→回归→格式，不混淆检查状态 |
| D：10 | 实验与附录 | [experiment-setup.md](experiment-setup.md)、[latex-compatibility.md](latex-compatibility.md) | 实验表格模板、`symbols.tex`、`math-appendix.tex` | 按已确认布局（多论文一章一篇默认逐篇章末，否则默认集中末章），且无结果分析；短表尽量同页连续 |
| D：11 | 全书跨章审校 | [technical-review.md](technical-review.md)、[paper-argument-flow.md](paper-argument-flow.md) | `check_core_materials.py`、[selected-core-materials.json](../assets/templates/selected-core-materials.json)、[terminology-policy.md](terminology-policy.md) | 选中核心素材、符号、译名、时间线与论证关系均可追踪 |
| E：12 | 编译、排版、交付 | [tool-execution.md](tool-execution.md)、[latex-compatibility.md](latex-compatibility.md)、[zip-organization.md](zip-organization.md) | `check_project.py`、`build_book.py`、`render_pdf.py`、`package_book.py`、`lint_chinese_prose.py` | 编译、PDF 逐页查看、AutoCorrect 状态、干净解压验收准确报告 |
| E：13 | 续写与修订 | [book-outline.md](book-outline.md)、[technical-review.md](technical-review.md) | [book-state.md](../assets/templates/book-state.md)、[formula-audit.md](formula-audit.md) | 用户确认边界与版本号递增规则正确执行 |

## 一条规则的主要维护位置

| 规则类别 | 主要维护位置 | 相关执行位置（引用，不要另立冲突标准） |
|---|---|---|
| 论文时间顺序及目录结构 | [book-outline.md](book-outline.md) | 来源分析、写作状态、全书审校 |
| 原论文论证与推导连贯性 | [paper-argument-flow.md](paper-argument-flow.md) | 逐节规划、技术可读性、技术审校 |
| 核心内容取舍与最短复习路径 | [relearning-design.md](relearning-design.md) | 载体规划、结构去重、复习审校 |
| Figure、Algorithm 与代码复用 | [visual-materials.md](visual-materials.md) | [visual-first-composition.md](visual-first-composition.md)、核心素材检查脚本 |
| 公式符号首次定义 | [math-writing.md](math-writing.md) | [formula-audit.md](formula-audit.md)、符号记录模板 |
| 数学对象和字形 | [math-style.md](math-style.md) | 数学审校、LaTeX 模板 |
| 专业词汇与中文译名 | [terminology-policy.md](terminology-policy.md) | 全局偏好与项目术语表、润色复核 |
| 技术书籍的正文叙述习惯 | [writing-rules.md](writing-rules.md) | 可读性和中文润色 |
| 读者理解与概念铺垫 | [technical-readability.md](technical-readability.md) | 逐节写作与逐章审校 |
| 分句关系与标点语义 | [chinese-sentence-logic.md](chinese-sentence-logic.md) | 中文润色阶段 |
| 31 项中文表达检查 | [chinese-polishing.md](chinese-polishing.md) | 技术审校后的语言阶段，31 项不删减 |
| 中英文排版及 AutoCorrect 格式提示 | [chinese-typography.md](chinese-typography.md) | [tool-execution.md](tool-execution.md)、`lint_chinese_prose.py` |
| 所有检查的最终状态 | [technical-review.md](technical-review.md) | [tool-execution.md](tool-execution.md)、book-state 工作记录 |

## 异常与冲突处理

1. 工具 `ok` 只说明相应程序按已验证方式运行并未发现它能识别的问题；不能代表公式语义、中文流畅度或版权验收通过。
2. `issues` 指有待处理诊断；`error` 指执行或报告异常；`unavailable` / `NOT_RUN` 指当前环境无法运行。不得混称“通过”。
3. 规则冲突时按 `SKILL.md` 的优先级处理；**每项不可省略的技术、流程和来源约束仍须检查**。
4. 对作者动机、技术因果、算法实现或符号含义没有证据时，标记待核实，不能靠改写制造“连贯性”。
5. 若要实质改变用户已确认的目录、术语明确偏好或已有大范围技术内容，依对应授权边界先请用户确认。


## 本版正文纯化与译名检查入口

- 阶段 B（建书）：`init_book.py` 使用已确认的 `experiment_layout` 和 `author`，将布局写入书籍 `book-layout.json`；项目术语表从生成起继承全局 G001/G002。
- 阶段 C（正文）：先做段落必要性筛选，内部证据与写作决策不得直接进入正文；AI Agent 指“智能体”，无须项目表预先激活。
- 阶段 D／E（审校）：可运行 `scripts/check_prose_leakage.py`、`scripts/check_terminology.py`，两者只出候选位置，必须由语义审校逐项确认。复查封面作者标注、实验布局与实际 PDF。
- 两个新脚本的 `warning` 不能自动视为技术错误，`ok` 也不能代表语义审校已经完成。

> **平台中立**：不使用平台专有的审批按钮、表单、对话回调或文件 API；结构验证使用普通 JSON + Python 标准库。用户确认必须来自真正的后续消息，记录文件不能独立证明用户身份。
