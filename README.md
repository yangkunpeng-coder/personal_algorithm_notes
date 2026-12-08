<div align="center">

# Personal Algorithm Notes

**机器人与人工智能 · 个人技术学习笔记**

Robotics · Generative Models · Reinforcement Learning · VLA · LLM · Agents

**简体中文** | [English](./personal_algorithm_notes_README_EN.md)

[算法笔记](#算法与技术笔记) · [论文笔记](#论文阅读笔记) · [企业技术路线](#企业技术路线) · [AI Skills](#ai-skills)

</div>

| 算法与技术笔记 | 论文阅读笔记 | 企业技术路线 | AI Skills |
| :---: | :---: | :---: | :---: |
| **6** | **17** | **2** | **3** |

<sub>数量按当前各目录中的笔记文件与 Skill 统计，不代表独立论文篇数；跨目录收录的同一笔记按各目录分别计数。</sub>

## 关于本仓库

本仓库是一个持续积累的个人技术知识库，记录机器人与人工智能领域的算法学习、论文阅读、数学推导和技术实践。主要关注生成式建模、强化学习、机器人学习、视觉语言动作模型（VLA）、大语言模型与智能体系统。

学习资料包括 MIT、斯坦福大学的公开课程，以及学术论文、专业书籍和相关代码。通过课程学习、手写公式推导、代码运行与分析、技术讨论等方式理解核心方法，并借助 AI 辅助梳理，经个人审核和修订后形成学习笔记。

除算法与论文笔记外，仓库也收录机器人企业的技术路线研究，以及辅助论文学习、技术书籍编写和报告生成的 AI Skills。

## 算法与技术笔记

围绕基础理论、数学原理与技术方法组织。点击笔记名称即可阅读 PDF。

| 研究方向 | 学习笔记 |
| --- | --- |
| **生成式建模** · Generative Modeling | [Score Matching](./score%20matching.pdf) · [Flow Matching](./flow%20matching.pdf) · [MeanFlow](./meanflow_matching.pdf) |
| **强化学习** · Reinforcement Learning | [Policy-Based RL](./policy%20based%20RL.pdf) |
| **大语言模型** · Large Language Models | [LLM](./LLM%20learn.pdf) |
| **智能体系统** · Agent Systems | [Self-Evolving Agents](./self_evolving_agents.pdf) |

## 论文阅读笔记

按研究方向组织 [论文阅读目录](./read_robot_paper/)，便于查阅相关方法和进行专题复习。分类用于阅读导航，部分研究涉及多个方向。

| 研究方向 | 论文阅读笔记 |
| --- | --- |
| **机器人模仿学习** | [ACT](./read_robot_paper/ACT.pdf) · [MimicPlay](./read_robot_paper/MimicPlay.pdf) |
| **VLA 与机器人基础模型** | [GR00T N1](./read_robot_paper/GR00T_N1.pdf) · [OpenVLA / OpenVLA-OFT](./read_robot_paper/OpenVLA_OpenVLA-OFT.pdf) · [GuidedVLA](./read_robot_paper/GuidedVLA.pdf) · [π 系列模型](./read_robot_paper/pi_series_0_0.5_0.6star_0.7.pdf) |
| **机器人策略强化学习** | [DPPO](./read_robot_paper/DPPO.pdf) · [SimpleVLA-RL](./read_robot_paper/SimpleVLA-RL.pdf) · [RLinf-VLA](./read_robot_paper/RLinf-VLA.pdf) · [π-RL](./read_robot_paper/pi_RL.pdf) |
| **世界模型与生成式策略** | [Cosmos Policy](./read_robot_paper/cosmos_policy.pdf) · [DreamZero](./read_robot_paper/dream_zero.pdf) · [OpenWAM: Modular Pretraining](./read_robot_paper/openwam_modular_pretraining.pdf) |
| **触觉感知与机器人操作** | [Tactile-VLA](./read_robot_paper/Tactile-VLA.pdf) · [Touch Guide](./read_robot_paper/touch_guide.pdf) |
| **智能体记忆** | [Agent Memory Papers](./read_robot_paper/agent_memory_papers.pdf) |
| **其他学习方法与损失函数** | [Dispersive Loss](./read_robot_paper/dispersive_loss.pdf) |

## 企业技术路线

从企业及系列模型的角度组织技术研究笔记，与单篇论文阅读形成互补。

| 企业 | 技术研究笔记 |
| --- | --- |
| [Figure AI](./company_technical_roadmap/Figure%20AI/) | [Helix 技术研究](./company_technical_roadmap/Figure%20AI/figure_ai_helix.pdf) |
| [Physical Intelligence](./company_technical_roadmap/Physical%20Intelligence/) | [π 系列模型：π₀ / π₀.₅ / π₀.₆* / π₀.₇](./company_technical_roadmap/Physical%20Intelligence/pi_series_pi0-pi0.5-pi0.6star-pi0.7.pdf) |

## AI Skills

学习与技术写作过程中沉淀的可复用工作流程。通过 Markdown 指令、LaTeX 模板及相应工具，辅助技术知识的整理、审校与文档生成。

| Skill | 主要用途 | 入口 |
| --- | --- | --- |
| **Paper to Book** | 将单篇或多篇关联论文整理成中文 LaTeX 技术学习书，包含来源核实、公式审计、技术审校、中文润色、编译及交付流程。 | [目录](./skills/paper-to-book/) · [使用说明](./skills/paper-to-book/SKILL.md) |
| **Report to LaTeX** | 将 Markdown 技术报告转换为独立 LaTeX 工程，保留公式、图表和来源信息，按需输出 PDF 或 Word。 | [目录](./skills/report-to-latex/) · [使用说明](./skills/report-to-latex/SKILL.md) |
| **Book Skill** | 通用电子书编写、学习资料整理与已有 LaTeX 书稿修订。 | [目录](./skills/book_skill/) · [使用说明](./skills/book_skill/SKILL.md) |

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
