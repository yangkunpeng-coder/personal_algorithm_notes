<div align="center">

# Personal Algorithm Notes

**机器人与人工智能 · 个人技术学习笔记**

Robotics · Generative Models · Reinforcement Learning · VLA · LLM · Agents

**简体中文** | [English](./personal_algorithm_notes_README_EN.md)

[算法笔记](#算法与技术笔记) · [论文笔记](#论文阅读笔记) · [企业技术路线](#企业技术路线) · [AI Skills](#ai-skills)

</div>

<table align="center">
  <tbody>
    <tr>
      <td align="center" width="25%"><h2>6</h2><strong>算法与技术笔记</strong></td>
      <td align="center" width="25%"><h2>17</h2><strong>论文阅读笔记</strong></td>
      <td align="center" width="25%"><h2>2</h2><strong>企业技术路线</strong></td>
      <td align="center" width="25%"><h2>3</h2><strong>AI Skills</strong></td>
    </tr>
  </tbody>
</table>

<sub>数量按当前各目录中的笔记文件与 Skill 统计，不代表独立论文篇数；跨目录收录的同一笔记按各目录分别计数。</sub>

## 关于本仓库

本仓库是一个持续积累的个人技术知识库，记录机器人与人工智能领域的算法学习、论文阅读、数学推导和技术实践。主要关注生成式建模、强化学习、机器人学习、视觉语言动作模型（VLA）、大语言模型与智能体系统。

学习资料包括 MIT、斯坦福大学的公开课程，以及学术论文、专业书籍和相关代码。通过课程学习、手写公式推导、代码运行与分析、技术讨论等方式理解核心方法，并借助 AI 辅助梳理，经个人审核和修订后形成学习笔记。

除算法与论文笔记外，仓库也收录机器人企业的技术路线研究，以及辅助论文学习、技术书籍编写和报告生成的 AI Skills。

## 算法与技术笔记

围绕基础理论、数学原理与技术方法组织。点击笔记名称即可阅读 PDF。

<table>
  <thead>
    <tr><th align="left">研究方向</th><th align="left">学习笔记</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="3" valign="middle"><strong>生成式建模</strong><br><sub>Generative Modeling</sub></td><td><a href="./score%20matching.pdf">Score Matching</a></td></tr>
    <tr><td><a href="./flow%20matching.pdf">Flow Matching</a></td></tr>
    <tr><td><a href="./meanflow_matching.pdf">MeanFlow</a></td></tr>
    <tr><td align="left" valign="middle"><strong>强化学习</strong> · Reinforcement Learning</td><td align="left" valign="middle"><a href="./policy%20based%20RL.pdf">Policy-Based RL</a></td></tr>
    <tr><td align="left" valign="middle"><strong>大语言模型</strong> · Large Language Models</td><td align="left" valign="middle"><a href="./LLM%20learn.pdf">LLM</a></td></tr>
    <tr><td align="left" valign="middle"><strong>智能体系统</strong> · Agent Systems</td><td align="left" valign="middle"><a href="./self_evolving_agents.pdf">Self-Evolving Agents</a></td></tr>
  </tbody>
</table>

## 论文阅读笔记

按研究方向组织 [论文阅读目录](./read_robot_paper/)，便于查阅相关方法和进行专题复习。分类用于阅读导航，部分研究涉及多个方向。

<table>
  <thead>
    <tr><th align="left">研究方向</th><th align="left">论文阅读笔记</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="2" valign="middle"><strong>机器人模仿学习</strong></td><td><a href="./read_robot_paper/ACT.pdf">ACT</a></td></tr>
    <tr><td><a href="./read_robot_paper/MimicPlay.pdf">MimicPlay</a></td></tr>
    <tr><td rowspan="4" valign="middle"><strong>VLA 与机器人基础模型</strong></td><td><a href="./read_robot_paper/GR00T_N1.pdf">GR00T N1</a></td></tr>
    <tr><td><a href="./read_robot_paper/OpenVLA_OpenVLA-OFT.pdf">OpenVLA / OpenVLA-OFT</a></td></tr>
    <tr><td><a href="./read_robot_paper/GuidedVLA.pdf">GuidedVLA</a></td></tr>
    <tr><td><a href="./read_robot_paper/pi_series_0_0.5_0.6star_0.7.pdf">π 系列模型</a></td></tr>
    <tr><td rowspan="4" valign="middle"><strong>机器人策略强化学习</strong></td><td><a href="./read_robot_paper/DPPO.pdf">DPPO</a></td></tr>
    <tr><td><a href="./read_robot_paper/SimpleVLA-RL.pdf">SimpleVLA-RL</a></td></tr>
    <tr><td><a href="./read_robot_paper/RLinf-VLA.pdf">RLinf-VLA</a></td></tr>
    <tr><td><a href="./read_robot_paper/pi_RL.pdf">π-RL</a></td></tr>
    <tr><td rowspan="3" valign="middle"><strong>世界模型与生成式策略</strong></td><td><a href="./read_robot_paper/cosmos_policy.pdf">Cosmos Policy</a></td></tr>
    <tr><td><a href="./read_robot_paper/dream_zero.pdf">DreamZero</a></td></tr>
    <tr><td><a href="./read_robot_paper/openwam_modular_pretraining.pdf">OpenWAM: Modular Pretraining</a></td></tr>
    <tr><td rowspan="2" valign="middle"><strong>触觉感知与机器人操作</strong></td><td><a href="./read_robot_paper/Tactile-VLA.pdf">Tactile-VLA</a></td></tr>
    <tr><td><a href="./read_robot_paper/touch_guide.pdf">Touch Guide</a></td></tr>
    <tr><td align="left" valign="middle"><strong>智能体记忆</strong></td><td align="left" valign="middle"><a href="./read_robot_paper/agent_memory_papers.pdf">Agent Memory Papers</a></td></tr>
    <tr><td align="left" valign="middle"><strong>其他学习方法与损失函数</strong></td><td align="left" valign="middle"><a href="./read_robot_paper/dispersive_loss.pdf">Dispersive Loss</a></td></tr>
  </tbody>
</table>

## 企业技术路线

从企业及系列模型的角度组织技术研究笔记，与单篇论文阅读形成互补。

<table>
  <thead>
    <tr><th align="left">企业</th><th align="left">技术研究笔记</th></tr>
  </thead>
  <tbody>
    <tr><td align="left" valign="middle"><a href="./company_technical_roadmap/Figure%20AI/">Figure AI</a></td><td align="left" valign="middle"><a href="./company_technical_roadmap/Figure%20AI/figure_ai_helix.pdf">Helix 技术研究</a></td></tr>
    <tr><td align="left" valign="middle"><a href="./company_technical_roadmap/Physical%20Intelligence/">Physical Intelligence</a></td><td align="left" valign="middle"><a href="./company_technical_roadmap/Physical%20Intelligence/pi_series_pi0-pi0.5-pi0.6star-pi0.7.pdf">π 系列模型：π₀ / π₀.₅ / π₀.₆* / π₀.₇</a></td></tr>
  </tbody>
</table>

## AI Skills

学习与技术写作过程中沉淀的可复用工作流程。通过 Markdown 指令、LaTeX 模板及相应工具，辅助技术知识的整理、审校与文档生成。

<table>
  <thead>
    <tr><th align="left">Skill</th><th align="left">主要用途</th><th align="left">入口</th></tr>
  </thead>
  <tbody>
    <tr><td align="left" valign="middle"><strong>Paper to Book</strong></td><td align="left" valign="middle">将单篇或多篇关联论文整理成中文 LaTeX 技术学习书，包含来源核实、公式审计、技术审校、中文润色、编译及交付流程。</td><td align="left" valign="middle"><a href="./skills/paper-to-book/">目录</a><br><a href="./skills/paper-to-book/SKILL.md">使用说明</a></td></tr>
    <tr><td align="left" valign="middle"><strong>Report to LaTeX</strong></td><td align="left" valign="middle">将 Markdown 技术报告转换为独立 LaTeX 工程，保留公式、图表和来源信息，按需输出 PDF 或 Word。</td><td align="left" valign="middle"><a href="./skills/report-to-latex/">目录</a><br><a href="./skills/report-to-latex/SKILL.md">使用说明</a></td></tr>
    <tr><td align="left" valign="middle"><strong>Book Skill</strong></td><td align="left" valign="middle">通用电子书编写、学习资料整理与已有 LaTeX 书稿修订。</td><td align="left" valign="middle"><a href="./skills/book_skill/">目录</a><br><a href="./skills/book_skill/SKILL.md">使用说明</a></td></tr>
  </tbody>
</table>

其中 Paper to Book 提供了较完整的技术学习书编写规范，以及配套模板、Python 脚本和测试。具体工作流程、环境要求与交付约束见各 Skill 的说明。

## 仓库结构

```text
personal_algorithm_notes/
├── *.pdf                       # 算法与技术学习笔记
├── read_robot_paper/            # 论文阅读笔记
├── company_technical_roadmap/   # 企业技术路线研究
│   ├── Figure AI/
│   └── Physical Intelligence/
├── skills/                     # AI 辅助学习与技术写作
│   ├── book_skill/
│   ├── paper-to-book/
│   └── report-to-latex/
├── README.md
└── personal_algorithm_notes_README_EN.md
```

## 学习方法与说明

学习的重点是理解核心算法、数学原理和技术实现，而非简单汇总资料。笔记用于记录个人学习过程与长期复习，减少重复查阅、理解和推导的时间。

笔记包含个人理解及 AI 辅助整理内容，可能存在遗漏或错误；涉及具体公式、实验结果和实现细节时，请以原始论文、课程、书籍及官方代码为准。仓库不代表相关高校、研究机构或企业的官方文档。
