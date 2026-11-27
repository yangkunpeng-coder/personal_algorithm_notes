"""Guard the compact SKILL routing and protected workflow after refactoring."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SkillStructureTests(unittest.TestCase):
    def test_main_flow_has_all_thirteen_steps(self):
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        workflow = skill.split('## 3. 工作流程', 1)[1].split('## 4. 工具执行', 1)[0]
        steps = [int(s) for s in re.findall(r'^([1-9]|1[0-3])\. \*\*', workflow, re.M)]
        self.assertEqual(steps, list(range(1, 14)))
        self.assertIn('references/workflow-index.md', skill)

    def test_core_guardrails_are_present(self):
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        for phrase in (
            '只有用户明确要求写书', '用户确认书名', '3 个候选书名',
            '实验设置', '不写实验结果', '31 项', 'Agent', '智能体',
            'MISSING', '首次公开时间', 'Figure', 'Algorithm',
            'selected-core-materials.json', 'check_core_materials.py',
            'AutoCorrect', '--fix', 'Yang kunpeng', 'v1.0',
            '不使用 `\\subsection`', '不得自动安装',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_markdown_file_references_exist(self):
        for file in (ROOT/'SKILL.md', ROOT/'references'/'workflow-index.md'):
            s = file.read_text(encoding='utf-8')
            for target in re.findall(r'\]\(([^)]+)\)', s):
                if '://' in target or target.startswith('#'):
                    continue
                dest = (file.parent / target.split('#', 1)[0]).resolve()
                with self.subTest(file=file.name, target=target):
                    self.assertTrue(dest.is_file(), f'missing {target}')

    def test_index_links_primary_duties(self):
        index = (ROOT/'references'/'workflow-index.md').read_text('utf-8')
        for path in ('paper-argument-flow.md', 'visual-materials.md',
                     'math-writing.md', 'terminology-policy.md',
                     'chinese-sentence-logic.md', 'chinese-polishing.md',
                     'technical-review.md', 'tool-execution.md'):
            with self.subTest(path=path):
                self.assertIn(path, index)


if __name__ == '__main__':
    unittest.main()
