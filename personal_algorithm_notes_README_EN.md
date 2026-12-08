<div align="center">

# Personal Algorithm Notes

**Personal Technical Notes on Robotics and Artificial Intelligence**

Robotics · Generative Models · Reinforcement Learning · VLA · LLM · Agents

[简体中文](./README.md) | **English**

[Algorithm Notes](#algorithm--technical-notes) · [Paper Notes](#paper-reading-notes) · [Company Roadmaps](#company-technology-roadmaps) · [AI Skills](#ai-skills)

</div>

| Algorithm & Technical Notes | Paper Reading Notes | Company Roadmaps | AI Skills |
| :---: | :---: | :---: | :---: |
| **6** | **17** | **2** | **3** |

<sub>Counts reflect note files and skills in their respective directories, not the number of distinct papers. A note appearing in multiple directories is counted in each.</sub>

## About

This repository is a growing personal technical knowledge base for algorithm study, paper reading, mathematical derivations, and technical practice in robotics and artificial intelligence. Its main areas include generative modeling, reinforcement learning, robot learning, vision-language-action (VLA) models, large language models, and agent systems.

My study materials include public courses from MIT and Stanford, academic papers, technical books, and related code. I study core methods through coursework, handwritten mathematical derivations, code execution and analysis, and technical discussion. I then use AI to help organize the material and personally review and revise the resulting notes.

In addition to algorithm and paper notes, the repository includes studies of robotics companies' technology roadmaps and AI skills for paper study, technical book writing, and report generation.

## Algorithm & Technical Notes

Organized around foundational theory, mathematical principles, and technical methods. Select a note to open its PDF.

| Research Area | Study Notes |
| --- | --- |
| **Generative Modeling** | [Score Matching](./score%20matching.pdf) · [Flow Matching](./flow%20matching.pdf) · [MeanFlow](./meanflow_matching.pdf) |
| **Reinforcement Learning** | [Policy-Based RL](./policy%20based%20RL.pdf) |
| **Large Language Models** | [LLM](./LLM%20learn.pdf) |
| **Agent Systems** | [Self-Evolving Agents](./self_evolving_agents.pdf) |

## Paper Reading Notes

The [paper reading collection](./read_robot_paper/) is grouped by research area to support topic-based study and review. Categories are for navigation; some studies span multiple areas.

| Research Area | Paper Reading Notes |
| --- | --- |
| **Robot Imitation Learning** | [ACT](./read_robot_paper/ACT.pdf) · [MimicPlay](./read_robot_paper/MimicPlay.pdf) |
| **VLA & Robot Foundation Models** | [GR00T N1](./read_robot_paper/GR00T_N1.pdf) · [OpenVLA / OpenVLA-OFT](./read_robot_paper/OpenVLA_OpenVLA-OFT.pdf) · [GuidedVLA](./read_robot_paper/GuidedVLA.pdf) · [π Model Series](./read_robot_paper/pi_series_0_0.5_0.6star_0.7.pdf) |
| **Reinforcement Learning for Robot Policies** | [DPPO](./read_robot_paper/DPPO.pdf) · [SimpleVLA-RL](./read_robot_paper/SimpleVLA-RL.pdf) · [RLinf-VLA](./read_robot_paper/RLinf-VLA.pdf) · [π-RL](./read_robot_paper/pi_RL.pdf) |
| **World Models & Generative Policies** | [Cosmos Policy](./read_robot_paper/cosmos_policy.pdf) · [DreamZero](./read_robot_paper/dream_zero.pdf) · [OpenWAM: Modular Pretraining](./read_robot_paper/openwam_modular_pretraining.pdf) |
| **Tactile Perception & Robotic Manipulation** | [Tactile-VLA](./read_robot_paper/Tactile-VLA.pdf) · [Touch Guide](./read_robot_paper/touch_guide.pdf) |
| **Agent Memory** | [Agent Memory Papers](./read_robot_paper/agent_memory_papers.pdf) |
| **Other Learning Methods & Loss Functions** | [Dispersive Loss](./read_robot_paper/dispersive_loss.pdf) |

## Company Technology Roadmaps

Technical notes organized around companies and model families, complementing individual paper studies.

| Company | Technical Notes |
| --- | --- |
| [Figure AI](./company_technical_roadmap/Figure%20AI/) | [Helix](./company_technical_roadmap/Figure%20AI/figure_ai_helix.pdf) |
| [Physical Intelligence](./company_technical_roadmap/Physical%20Intelligence/) | [π Model Series: π₀ / π₀.₅ / π₀.₆* / π₀.₇](./company_technical_roadmap/Physical%20Intelligence/pi_series_pi0-pi0.5-pi0.6star-pi0.7.pdf) |

## AI Skills

Reusable workflows developed for learning and technical writing. Markdown instructions, LaTeX templates, and accompanying tools support knowledge organization, review, and document production.

| Skill | Purpose | Resources |
| --- | --- | --- |
| **Paper to Book** | Organize one or more related papers into a Chinese-language LaTeX technical study book, with source verification, formula audits, technical review, Chinese editing, compilation, and delivery. | [Directory](./skills/paper-to-book/) · [Instructions](./skills/paper-to-book/SKILL.md) |
| **Report to LaTeX** | Convert Markdown technical reports into standalone LaTeX projects while preserving formulas, figures, tables, and sources, with optional PDF or Word export. | [Directory](./skills/report-to-latex/) · [Instructions](./skills/report-to-latex/SKILL.md) |
| **Book Skill** | General-purpose electronic book writing, study material organization, and revision of existing LaTeX manuscripts. | [Directory](./skills/book_skill/) · [Instructions](./skills/book_skill/SKILL.md) |

Paper to Book includes a more extensive technical study book workflow, supporting templates, Python scripts, and tests. See each skill's instructions for its workflow, environment requirements, and delivery constraints.

## Repository Structure

```text
personal_algorithm_notes/
├── *.pdf                       # Algorithm and technical study notes
├── read_robot_paper/            # Paper reading notes
├── company_technical_roadmap/   # Company technology studies
│   ├── Figure AI/
│   └── Physical Intelligence/
├── skills/                     # AI-assisted learning and writing
│   ├── book_skill/
│   ├── paper-to-book/
│   └── report-to-latex/
├── README.md
└── personal_algorithm_notes_README_EN.md
```

## Learning Approach & Notes

The emphasis is on understanding core algorithms, mathematical principles, and technical implementations rather than merely collecting materials. These notes document my learning process and support long-term review, reducing the time spent revisiting sources, concepts, and derivations.

The notes reflect personal interpretations and AI-assisted organization and may contain omissions or errors. For specific formulas, experimental results, and implementation details, refer to the original papers, courses, books, and official code. This repository is not official documentation from the universities, research institutions, or companies mentioned.
