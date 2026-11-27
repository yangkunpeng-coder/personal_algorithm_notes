"""Cross-agent confirmation gate: no native UI, network or non-stdlib deps."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from init_book import validate_spec
from outline_approval import make_approval, verify_approval, effective_experiment_layout


def book_spec(layout=None):
    chapters = ['论文甲','论文乙'] if layout != 'final_chapter' else ['论文甲','论文乙','实验设置']
    spec = {
        'outline_confirmed': True,
        'title': '记忆系统技术', 'title_candidates':['记忆系统技术','智能体记忆','方法精读'],
        'slug':'memory_book','version':'1.0','chapters':chapters,
        'one_paper_per_chapter': True,
        'chapter_outline':[{'chapter':c, 'sections':[{'title':'核心过程','summary':'输入、核心计算、输出'}]} for c in chapters],
        'papers':[{'title':'PaperA','url':'https://example.org/a'}, {'title':'PaperB','url':'https://example.org/b'}]
    }
    if layout is not None:
        spec['experiment_layout']=layout
    return spec


class ApprovalGateTests(unittest.TestCase):
    def test_default_multi_one_per_chapter_is_per_paper(self):
        spec=book_spec()
        self.assertEqual(effective_experiment_layout(spec),'per_paper')
        validate_spec(spec)

    def test_explicit_concentrated_layout_still_supported(self):
        spec=book_spec('final_chapter')
        self.assertEqual(effective_experiment_layout(spec),'final_chapter')
        validate_spec(spec)

    def test_flag_alone_cannot_initialize_book(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);path=base/'plan.json'
            path.write_text(json.dumps(book_spec(),ensure_ascii=False),encoding='utf-8')
            result=subprocess.run([sys.executable, str(ROOT/'scripts/init_book.py'), '--spec',str(path),'--output-dir',str(base/'output'),'--json'],capture_output=True,text=True,encoding='utf-8')
            self.assertNotEqual(result.returncode,0)
            self.assertFalse((base/'output'/'memory_book_v1.0').exists())

    def test_missing_section_outlines_are_rejected(self):
        spec=book_spec(); spec['chapter_outline'][0]['sections'][0]['summary']=''
        with self.assertRaises(ValueError): validate_spec(spec)

    def test_approval_binds_title_outline_and_layout(self):
        spec=book_spec()
        record=make_approval(spec,'确认第二份目录，书名、逐节大纲与实验布局均确认')
        self.assertTrue(verify_approval(spec,record))
        for change in ('title','outline','layout'):
            copy=json.loads(json.dumps(spec,ensure_ascii=False))
            if change=='title': copy['title']='智能体记忆'
            if change=='outline': copy['chapter_outline'][0]['sections'][0]['summary']='不同的要点'
            if change=='layout': copy['experiment_layout']='final_chapter'
            with self.assertRaises(ValueError):verify_approval(copy,record)

    def test_cli_records_then_initializes_only_with_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); plan=base/'plan.json';approval=base/'approval.json'
            spec=book_spec();plan.write_text(json.dumps(spec,ensure_ascii=False),encoding='utf-8')
            record=subprocess.run([sys.executable,str(ROOT/'scripts/outline_approval.py'),'--spec',str(plan),'--record',str(approval),'--user-reply','确认所有书名目录大纲及每章末实验'],capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(record.returncode,0,record.stderr)
            verify=subprocess.run([sys.executable,str(ROOT/'scripts/outline_approval.py'),'--spec',str(plan),'--verify',str(approval)],capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(verify.returncode,0,verify.stderr)
            init=subprocess.run([sys.executable,str(ROOT/'scripts/init_book.py'),'--spec',str(plan),'--approval',str(approval),'--output-dir',str(base),'--json'],capture_output=True,text=True,encoding='utf-8')
            self.assertEqual(init.returncode,0,init.stdout+init.stderr)
            layout=json.loads((base/'memory_book_v1.0'/'book-layout.json').read_text(encoding='utf-8'))
            self.assertEqual(layout['experiment_layout'],'per_paper')
            self.assertEqual(layout['outline_approved_sha256'],record_json_hash(spec))


def record_json_hash(spec):
    from outline_approval import spec_sha256
    return spec_sha256(spec)


if __name__ == '__main__':unittest.main()
