<div align="center">

# Personal Algorithm Notes

**机器人与人工智能 · 个人技术学习笔记**

Robotics · Generative Models · Reinforcement Learning · LiDAR · 3D Perception · VLA · LLM · Agents

**简体中文** | [English](./personal_algorithm_notes_README_EN.md)

[算法与技术笔记](#算法与技术笔记) · [论文阅读笔记](#论文阅读笔记) · [企业技术路线](#企业技术路线) · [AI Skills](#ai-skills)

</div>

<p align="center">
  <img src="assets/readme-tables/zh-01.svg" alt="笔记概览" />
</p>

<details>
<summary>查看原始表格（可复制）</summary>

<table align="center">
  <tbody>
    <tr>
      <td align="center" width="25%"><h2>7</h2><strong>算法与技术笔记</strong></td>
      <td align="center" width="25%"><h2>18</h2><strong>论文阅读笔记</strong></td>
      <td align="center" width="25%"><h2>2</h2><strong>企业技术路线</strong></td>
      <td align="center" width="25%"><h2>3</h2><strong>AI Skills</strong></td>
    </tr>
  </tbody>
</table>

</details>

<sub>数量按当前目录中的笔记文件与 Skill 统计；跨目录收录的同一主题笔记按所在目录分别计数，不代表独立论文篇数。</sub>

## 关于本仓库

这是一个持续积累的个人技术知识库，记录机器人与人工智能领域的算法学习、论文阅读、数学推导和技术实践。内容围绕四个部分组织：

- **算法与技术笔记**：从数学基础、核心算法到系统方法，整理可复习的专题资料。
- **论文阅读笔记**：按研究方向归纳论文方法、技术思路与个人理解。
- **企业技术路线**：跟踪机器人企业及代表性模型系列的技术发展。
- **AI Skills**：沉淀论文学习、技术书籍编写与报告生成的可复用工作流程。

学习资料包括 MIT、斯坦福大学的公开课程、学术论文、专业书籍及相关代码。笔记通过课程学习、公式推导、代码分析和技术讨论逐步整理，并经个人审核与修订。AI 用于辅助梳理，不替代原始资料核查。

## 算法与技术笔记

围绕基础理论、数学原理与技术方法组织。点击标题可阅读对应 PDF。

<p align="center">
  <img src="assets/readme-tables/zh-02.svg" alt="算法与技术笔记" />
</p>

<details>
<summary>查看原始表格（可复制）</summary>

<table>
  <thead>
    <tr><th align="left">研究方向</th><th align="left">学习笔记</th></tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="3" valign="middle"><strong>生成式建模</strong><br><sub>Generative Modeling</sub></td>
      <td><a href="./score%20matching.pdf">Score Matching</a></td>
    </tr>
    <tr><td><a href="./flow%20matching.pdf">Flow Matching</a></td></tr>
    <tr><td><a href="./meanflow_matching.pdf">MeanFlow</a></td></tr>
    <tr>
      <td valign="middle"><strong>强化学习</strong><br><sub>Reinforcement Learning</sub></td>
      <td><a href="./policy%20based%20RL.pdf">Policy-Based RL</a></td>
    </tr>
    <tr>
      <td valign="middle"><strong>大语言模型</strong><br><sub>Large Language Models</sub></td>
      <td><a href="./LLM%20learn.pdf">LLM</a></td>
    </tr>
    <tr>
      <td valign="middle"><strong>智能体系统</strong><br><sub>Agent Systems</sub></td>
      <td><a href="./self_evolving_agents.pdf">Self-Evolving Agents</a></td>
    </tr>
    <tr>
      <td valign="middle"><strong>激光雷达与三维感知</strong><br><sub>LiDAR &amp; 3D Perception</sub></td>
      <td>
        <a href="./LiDAR%20Principles%20And%203D%20Perception%20Algorithms.pdf">激光雷达原理与三维感知算法</a><br>
        <sub>153 页 · 14 章 · 从激光测量、扫描与空间几何，到点云处理、SLAM 和多传感器融合</sub>
      </td>
    </tr>
  </tbody>
</table>

</details>

### LiDAR 专题内容

这份专题资料以激光测量链路为起点，逐步延伸到三维几何、点云感知与多传感器系统。全书分为四篇：

1. **激光雷达物理与测量基础**：激光与光学基础、测距原理、回波特性、信号处理及测量退化。
2. **激光雷达扫描与三维几何**：扫描方式、坐标系与空间变换、激光束建模和点云生成。
3. **三维点云处理与智能感知算法**：点云几何处理、配准与三维重建、点云深度学习。
4. **激光雷达 SLAM 与多传感器融合**：状态估计、非线性优化、LiDAR SLAM、时空标定、运动补偿及多传感器融合。

另含射线与空间几何求交附录及参考文献。章节与页码以 PDF 内目录为准。

## 论文阅读笔记

[打开论文阅读目录](./read_robot_paper/)，按研究方向查阅专题资料。分类用于阅读导航；部分论文可能涉及多个研究方向。

<p align="center">
  <img src="assets/readme-tables/zh-03.svg" alt="论文阅读笔记" />
</p>

<details>
<summary>查看原始表格（可复制）</summary>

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
    <tr><td rowspan="2" valign="middle"><strong>智能体系统</strong></td><td><a href="./read_robot_paper/agent_memory_papers.pdf">Agent Memory Papers</a></td></tr>
    <tr><td><a href="./read_robot_paper/robot_use_agent.pdf">Robot Use Agent</a></td></tr>
    <tr><td><strong>其他学习方法与损失函数</strong></td><td><a href="./read_robot_paper/dispersive_loss.pdf">Dispersive Loss</a></td></tr>
  </tbody>
</table>

</details>

## 企业技术路线

从企业及系列模型的角度组织技术研究笔记，与单篇论文阅读形成互补。

<p align="center">
  <img src="assets/readme-tables/zh-04.svg" alt="企业技术路线" />
</p>

<details>
<summary>查看原始表格（可复制）</summary>

<table>
  <thead>
    <tr><th align="left">企业</th><th align="left">技术研究笔记</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="./company_technical_roadmap/Figure%20AI/">Figure AI</a></td>
      <td><a href="./company_technical_roadmap/Figure%20AI/figure_ai_helix.pdf">Helix 技术研究</a></td>
    </tr>
    <tr>
      <td><a href="./company_technical_roadmap/Physical%20Intelligence/">Physical Intelligence</a></td>
      <td><a href="./company_technical_roadmap/Physical%20Intelligence/pi_series_pi0-pi0.5-pi0.6star-pi0.7.pdf">π 系列模型：π₀ / π₀.₅ / π₀.₆* / π₀.₇</a></td>
    </tr>
  </tbody>
</table>

</details>

## AI Skills

学习与技术写作过程中沉淀的可复用工作流程。通过 Markdown 指令、LaTeX 模板及配套工具，辅助知识整理、内容审校与文档生成。

<p align="center">
  <img src="assets/readme-tables/zh-05.svg" alt="AI Skills" />
</p>

<details>
<summary>查看原始表格（可复制）</summary>

<table>
  <thead>
    <tr><th align="left">Skill</th><th align="left">主要用途</th><th align="left">入口</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Paper to Book</strong></td>
      <td>将单篇或多篇关联论文整理为中文 LaTeX 技术学习书，包含来源核实、公式审计、技术审校、中文润色、编译与交付。</td>
      <td><a href="./skills/paper-to-book/">目录</a> · <a href="./skills/paper-to-book/SKILL.md">使用说明</a></td>
    </tr>
    <tr>
      <td><strong>Report to LaTeX</strong></td>
      <td>将 Markdown 技术报告转换为独立 LaTeX 工程，保留公式、图表与来源信息，并按需输出 PDF 或 Word。</td>
      <td><a href="./skills/report-to-latex/">目录</a> · <a href="./skills/report-to-latex/SKILL.md">使用说明</a></td>
    </tr>
    <tr>
      <td><strong>Book Skill</strong></td>
      <td>通用电子书编写、学习资料整理与已有 LaTeX 书稿修订。</td>
      <td><a href="./skills/book_skill/">目录</a> · <a href="./skills/book_skill/SKILL.md">使用说明</a></td>
    </tr>
  </tbody>
</table>

</details>

Paper to Book 还包含配套模板、Python 脚本、参考规范与测试。具体工作流程、环境要求和交付约束请见各 Skill 的说明。

## 仓库结构

```text
personal_algorithm_notes/
├── LiDAR Principles And 3D Perception Algorithms.pdf
├── *.pdf                         # 其他算法与技术学习笔记
├── read_robot_paper/              # 论文阅读笔记
│   ├── ACT.pdf
│   ├── ...
│   └── robot_use_agent.pdf
├── company_technical_roadmap/     # 企业技术路线研究
│   ├── Figure AI/
│   └── Physical Intelligence/
├── assets/
│   └── readme-tables/             # 中英文 README 表格 SVG
├── skills/                        # AI 辅助学习与技术写作
│   ├── book_skill/
│   ├── paper-to-book/
│   └── report-to-latex/
├── README.md
└── personal_algorithm_notes_README_EN.md
```

## 学习方法与说明

学习重点是理解核心算法、数学原理和技术实现，而非简单汇总资料。笔记用于记录个人学习过程并支持长期复习，减少重复查阅、理解和推导的时间。

笔记包含个人理解及 AI 辅助整理内容，可能存在遗漏或错误。涉及具体公式、实验结果和实现细节时，请以原始论文、课程、书籍及官方代码为准。本仓库不代表相关高校、研究机构或企业的官方文档。
