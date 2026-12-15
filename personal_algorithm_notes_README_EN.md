<div align="center">

# Personal Algorithm Notes

**Personal Technical Notes on Robotics and Artificial Intelligence**

Robotics · Generative Models · Reinforcement Learning · LiDAR · 3D Perception · VLA · LLM · Agents

[简体中文](./README.md) | **English**

[Algorithm Notes](#algorithm--technical-notes) · [Paper Notes](#paper-reading-notes) · [Company Roadmaps](#company-technology-roadmaps) · [AI Skills](#ai-skills)

</div>

<p align="center">
  <img src="assets/readme-tables/en-01.svg" alt="Repository Overview" />
</p>

<details>
<summary>View source table (copyable)</summary>

<table align="center">
  <tbody>
    <tr>
      <td align="center" width="25%"><h2>7</h2><strong>Algorithm &amp; Technical Notes</strong></td>
      <td align="center" width="25%"><h2>18</h2><strong>Paper Reading Notes</strong></td>
      <td align="center" width="25%"><h2>2</h2><strong>Company Roadmaps</strong></td>
      <td align="center" width="25%"><h2>3</h2><strong>AI Skills</strong></td>
    </tr>
  </tbody>
</table>

</details>

<sub>Counts reflect note files and skills in their respective directories. A topic appearing in multiple directories is counted in each; the figures do not represent distinct paper counts.</sub>

## About

This repository is a growing personal knowledge base for algorithm study, paper reading, mathematical derivations, and technical practice in robotics and artificial intelligence. Its contents are organized into four collections:

- **Algorithm &amp; Technical Notes** — foundational concepts, core algorithms, and system-level methods.
- **Paper Reading Notes** — research papers organized by topic, with notes on methods, technical ideas, and personal understanding.
- **Company Technology Roadmaps** — technical studies of robotics companies and representative model families.
- **AI Skills** — reusable workflows for paper study, technical book writing, and report generation.

Study materials include public courses from MIT and Stanford, academic papers, technical books, and related code. Notes are developed through coursework, mathematical derivations, code analysis, and technical discussion, then personally reviewed and revised. AI is used to assist with organization, not to replace verification against original sources.

## Algorithm &amp; Technical Notes

Organized around foundational theory, mathematical principles, and technical methods. Select a title to open its PDF.

<p align="center">
  <img src="assets/readme-tables/en-02.svg" alt="Algorithm & Technical Notes" />
</p>

<details>
<summary>View source table (copyable)</summary>

<table>
  <thead>
    <tr><th align="left">Research Area</th><th align="left">Study Notes</th></tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="3" valign="middle"><strong>Generative Modeling</strong></td>
      <td><a href="./score%20matching.pdf">Score Matching</a></td>
    </tr>
    <tr><td><a href="./flow%20matching.pdf">Flow Matching</a></td></tr>
    <tr><td><a href="./meanflow_matching.pdf">MeanFlow</a></td></tr>
    <tr>
      <td valign="middle"><strong>Reinforcement Learning</strong></td>
      <td><a href="./policy%20based%20RL.pdf">Policy-Based RL</a></td>
    </tr>
    <tr>
      <td valign="middle"><strong>Large Language Models</strong></td>
      <td><a href="./LLM%20learn.pdf">LLM</a></td>
    </tr>
    <tr>
      <td valign="middle"><strong>Agent Systems</strong></td>
      <td><a href="./self_evolving_agents.pdf">Self-Evolving Agents</a></td>
    </tr>
    <tr>
      <td valign="middle"><strong>LiDAR &amp; 3D Perception</strong></td>
      <td>
        <a href="./LiDAR%20Principles%20And%203D%20Perception%20Algorithms.pdf">LiDAR Principles and 3D Perception Algorithms</a><br>
        <sub>153 pages · 14 chapters · From laser measurement, scanning, and spatial geometry to point-cloud processing, SLAM, and sensor fusion</sub>
      </td>
    </tr>
  </tbody>
</table>

</details>

### LiDAR Study Guide

This volume starts with the laser measurement pipeline and progresses toward 3D geometry, point-cloud perception, and multi-sensor systems. It is organized into four parts:

1. **LiDAR Physics and Measurement Fundamentals** — laser and optics fundamentals, ranging principles, return characteristics, signal processing, and measurement degradation.
2. **LiDAR Scanning and 3D Geometry** — scanning mechanisms, coordinate frames and spatial transformations, laser-beam modeling, and point-cloud generation.
3. **3D Point-Cloud Processing and Intelligent Perception** — geometric point-cloud processing, registration and 3D reconstruction, and deep learning for point clouds.
4. **LiDAR SLAM and Multi-Sensor Fusion** — state estimation, nonlinear optimization, LiDAR SLAM, spatiotemporal calibration, motion compensation, and sensor fusion.

The PDF also includes an appendix on ray–geometry intersection and a bibliography. Refer to the PDF's table of contents for the complete chapter and page listing.

## Paper Reading Notes

Browse the [paper reading collection](./read_robot_paper/), organized by research area for topic-based study and review. Categories are for navigation; some papers may span multiple areas.

<p align="center">
  <img src="assets/readme-tables/en-03.svg" alt="Paper Reading Notes" />
</p>

<details>
<summary>View source table (copyable)</summary>

<table>
  <thead>
    <tr><th align="left">Research Area</th><th align="left">Paper Reading Notes</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="2" valign="middle"><strong>Robot Imitation Learning</strong></td><td><a href="./read_robot_paper/ACT.pdf">ACT</a></td></tr>
    <tr><td><a href="./read_robot_paper/MimicPlay.pdf">MimicPlay</a></td></tr>
    <tr><td rowspan="4" valign="middle"><strong>VLA &amp; Robot Foundation Models</strong></td><td><a href="./read_robot_paper/GR00T_N1.pdf">GR00T N1</a></td></tr>
    <tr><td><a href="./read_robot_paper/OpenVLA_OpenVLA-OFT.pdf">OpenVLA / OpenVLA-OFT</a></td></tr>
    <tr><td><a href="./read_robot_paper/GuidedVLA.pdf">GuidedVLA</a></td></tr>
    <tr><td><a href="./read_robot_paper/pi_series_0_0.5_0.6star_0.7.pdf">π Model Series</a></td></tr>
    <tr><td rowspan="4" valign="middle"><strong>Reinforcement Learning for Robot Policies</strong></td><td><a href="./read_robot_paper/DPPO.pdf">DPPO</a></td></tr>
    <tr><td><a href="./read_robot_paper/SimpleVLA-RL.pdf">SimpleVLA-RL</a></td></tr>
    <tr><td><a href="./read_robot_paper/RLinf-VLA.pdf">RLinf-VLA</a></td></tr>
    <tr><td><a href="./read_robot_paper/pi_RL.pdf">π-RL</a></td></tr>
    <tr><td rowspan="3" valign="middle"><strong>World Models &amp; Generative Policies</strong></td><td><a href="./read_robot_paper/cosmos_policy.pdf">Cosmos Policy</a></td></tr>
    <tr><td><a href="./read_robot_paper/dream_zero.pdf">DreamZero</a></td></tr>
    <tr><td><a href="./read_robot_paper/openwam_modular_pretraining.pdf">OpenWAM: Modular Pretraining</a></td></tr>
    <tr><td rowspan="2" valign="middle"><strong>Tactile Perception &amp; Robotic Manipulation</strong></td><td><a href="./read_robot_paper/Tactile-VLA.pdf">Tactile-VLA</a></td></tr>
    <tr><td><a href="./read_robot_paper/touch_guide.pdf">Touch Guide</a></td></tr>
    <tr><td rowspan="2" valign="middle"><strong>Agent Systems</strong></td><td><a href="./read_robot_paper/agent_memory_papers.pdf">Agent Memory Papers</a></td></tr>
    <tr><td><a href="./read_robot_paper/robot_use_agent.pdf">Robot Use Agent</a></td></tr>
    <tr><td><strong>Other Learning Methods &amp; Loss Functions</strong></td><td><a href="./read_robot_paper/dispersive_loss.pdf">Dispersive Loss</a></td></tr>
  </tbody>
</table>

</details>

## Company Technology Roadmaps

Technical notes organized around companies and model families, complementing individual paper studies.

<p align="center">
  <img src="assets/readme-tables/en-04.svg" alt="Company Technology Roadmaps" />
</p>

<details>
<summary>View source table (copyable)</summary>

<table>
  <thead>
    <tr><th align="left">Company</th><th align="left">Technical Notes</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="./company_technical_roadmap/Figure%20AI/">Figure AI</a></td>
      <td><a href="./company_technical_roadmap/Figure%20AI/figure_ai_helix.pdf">Helix Technical Study</a></td>
    </tr>
    <tr>
      <td><a href="./company_technical_roadmap/Physical%20Intelligence/">Physical Intelligence</a></td>
      <td><a href="./company_technical_roadmap/Physical%20Intelligence/pi_series_pi0-pi0.5-pi0.6star-pi0.7.pdf">π Model Series: π₀ / π₀.₅ / π₀.₆* / π₀.₇</a></td>
    </tr>
  </tbody>
</table>

</details>

## AI Skills

Reusable workflows developed for learning and technical writing. Markdown instructions, LaTeX templates, and supporting tools help with knowledge organization, content review, and document production.

<p align="center">
  <img src="assets/readme-tables/en-05.svg" alt="AI Skills" />
</p>

<details>
<summary>View source table (copyable)</summary>

<table>
  <thead>
    <tr><th align="left">Skill</th><th align="left">Purpose</th><th align="left">Resources</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Paper to Book</strong></td>
      <td>Turn one or more related papers into a Chinese-language LaTeX technical study book, including source verification, formula audits, technical review, Chinese editing, compilation, and delivery.</td>
      <td><a href="./skills/paper-to-book/">Directory</a> · <a href="./skills/paper-to-book/SKILL.md">Instructions</a></td>
    </tr>
    <tr>
      <td><strong>Report to LaTeX</strong></td>
      <td>Convert Markdown technical reports into standalone LaTeX projects while preserving formulas, figures, tables, and sources, with optional PDF or Word export.</td>
      <td><a href="./skills/report-to-latex/">Directory</a> · <a href="./skills/report-to-latex/SKILL.md">Instructions</a></td>
    </tr>
    <tr>
      <td><strong>Book Skill</strong></td>
      <td>General-purpose electronic book writing, study material organization, and revision of existing LaTeX manuscripts.</td>
      <td><a href="./skills/book_skill/">Directory</a> · <a href="./skills/book_skill/SKILL.md">Instructions</a></td>
    </tr>
  </tbody>
</table>

</details>

Paper to Book also includes supporting templates, Python scripts, reference guidelines, and tests. See each skill's instructions for its workflow, environment requirements, and delivery constraints.

## Repository Structure

```text
personal_algorithm_notes/
├── LiDAR Principles And 3D Perception Algorithms.pdf
├── *.pdf                         # Other algorithm and technical study notes
├── read_robot_paper/              # Paper reading notes
│   ├── ACT.pdf
│   ├── ...
│   └── robot_use_agent.pdf
├── company_technical_roadmap/     # Company technology studies
│   ├── Figure AI/
│   └── Physical Intelligence/
├── assets/
│   └── readme-tables/             # SVG tables for both README languages
├── skills/                        # AI-assisted learning and technical writing
│   ├── book_skill/
│   ├── paper-to-book/
│   └── report-to-latex/
├── README.md
└── personal_algorithm_notes_README_EN.md
```

## Learning Approach &amp; Notes

The emphasis is on understanding core algorithms, mathematical principles, and technical implementations rather than merely collecting materials. These notes document my learning process and support long-term review, reducing the time spent revisiting sources, concepts, and derivations.

The notes reflect personal interpretations and AI-assisted organization and may contain omissions or errors. For specific formulas, experimental results, and implementation details, refer to the original papers, courses, books, and official code. This repository is not official documentation from the universities, research institutions, or companies mentioned.
