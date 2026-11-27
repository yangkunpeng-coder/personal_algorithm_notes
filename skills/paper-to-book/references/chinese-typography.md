# 中文科技书籍排版与标点形式规范

本规范参考用户提供的 `document-style-guide`、`zh-tech-writing` 及中文标点规范的常见原则，覆盖可机械检查的中文排版；不替代 [句法与标点语义审校](chinese-sentence-logic.md) 或 [技术可读性规范](technical-readability.md)。**AutoCorrect 只给出候选排版问题，不自动代表更改可安全应用于 LaTeX。**

## 文字层规则（先理解上下文）

- 中文句子通常使用全角逗号、句号、分号、冒号、括号、引号；英文整句可用英文半角标点。数学、命令、代码、URL 与文件名必须保留其语法符号。
- 中文与英文名词、常用数字之间的半角空格风格尽量统一；科学单位、百分比、数值范围、化学式和 LaTeX 数学模式按实际规范与原式处理，不用一条字符串替换规则覆盖。
- 中文引号优先“……”及内层‘……’，但论文正式名称、英文原文、代码内容和 LaTeX 宏参数中的引号按对应语法处理。
- 标点选择由语义决定。分号、冒号、破折号不一律禁用；不得只因为机器警告就改变分句并列关系。
- 数字、公式、数学下标、单位与科学记数法的排版先遵循 [数学样式规范](math-style.md)、[LaTeX 兼容规范](latex-compatibility.md) 与书籍既有约定。
- 中英文混排、空格、全半角等较确定的格式问题可进入自动检查；**句法完整、可读性、论文事实与数学符号定义由模型／人工检查**。

## AutoCorrect 在 LaTeX 工程中的使用边界

1. 将用户自行下载的官方可执行文件按 [工具放置说明](../vendor/autocorrect/README.md) 放入 Skill 固定目录，脚本不自动下载、不查找系统 PATH，不含二进制文件。
2. 逐章和全书交付前运行 `python scripts/lint_chinese_prose.py --target /path/to/book --report /path/to/book-notes/autocorrect-report.json`。脚本直接将 `.tex` 作为 LaTeX 交给 AutoCorrect，调用 `--lint --format json`，**从不执行 `--fix`**。
3. 报告应注明工具可用状态、当前操作系统、实际执行文件、工具版本、检查文件和原始诊断。不因工具缺失或无法访问用户本地文件而假称已经通过。
4. 默认由 AutoCorrect 自带配置负责形式检查。项目可根据需要自愿从 `assets/templates/autocorrectrc.example` 复制 `.autocorrectrc` 到书稿工程根目录；选择使用配置时在报告中注明，不自动注入或覆盖项目配置。
5. 阅读诊断后，只对有依据的中文自然语言提出修改建议；禁止自动全文修改 `.tex`。特别保护公式与数学环境、自定义命令、引用、交叉引用、算法、代码和原始图片说明中的技术字段。
6. 应用经核实的局部修改后，重新检查术语表、公式首次定义、引用键及 LaTeX 编译／PDF 视觉结果。仅 AutoCorrect 返回零问题不代表整章语言审校通过。

**注意**：二进制的版本、平台兼容性与本次环境中的实际运行结果均应单独记录；只检测工具路径或用模拟可执行程序跑单元测试，不等于已经验证用户机器上真实的 AutoCorrect。

## AutoCorrect v2.16.3 报告解析与状态验收

- 已在 Linux x64 实际验证 AutoCorrect **2.16.3** 的 `--lint --format json` 输出：`{"count":0,"messages":[]}` 代表无排版诊断；有问题时 `count` 大于零，`messages[]` 的 `lines[]` 包含行号、原文、建议文本和严重级别。**退出码为 `0` 仍可能有问题**，不能只检查退出码。
- `scripts/lint_chinese_prose.py` 会校验 `count`、`messages[].lines[]` 和 `messages[].error`，将结果分为 `ok`（无诊断）、`issues`（发现排版诊断）、`error`（版本不符、报告异常、检查失败等）与 `unavailable`（二进制缺失、不支持的平台等）。原始诊断依然保存在 JSON 报告中，不得将检查程序异常误标为干净。
- 当前明确验证版本为 **2.16.3**。如果用户手动换入其他版本，需先重新核对真实 JSON／退出码／LaTeX 样例并更新测试，不能静默把未验证版本当作 `ok`。
- `version_status` 分为 `verified`、`mismatch`、`unknown`、`not_checked`；报告还提供 `verified_version` 和 `summary`。自动检查发现的候选修改仍需要技术与语义复核，不直接应用到 `.tex`。
- Linux x64 可对真实程序执行可选端到端测试（见 [工具说明](../vendor/autocorrect/README.md)）。Windows x64 应在实际 Windows 环境执行相同测试；跨平台模拟测试不等于 Windows 真机通过。
