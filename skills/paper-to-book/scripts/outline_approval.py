#!/usr/bin/env python3
"""Portable outline confirmation record. Python stdlib only; no host-specific APIs.

The record ties a *separate, actual user confirmation* to the exact approved
book specification. It guards against accidental omission or plan drift, but
cannot cryptographically authenticate a chat participant.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

SCOPE = 'title_toc_section_outlines_experiment_layout'
RECORD_SCHEMA = 1


def effective_experiment_layout(spec):
    layout = spec.get('experiment_layout')
    if layout is not None:
        return layout
    chapters = spec.get('chapters', [])
    papers = spec.get('papers', [])
    # Newly planned multi-paper, one-paper-per-chapter books default to per_paper.
    if (isinstance(chapters, list) and isinstance(papers, list)
            and len(papers) > 1 and len(chapters) == len(papers)
            and all(c != '实验设置' for c in chapters)):
        return 'per_paper'
    return 'final_chapter'


def spec_sha256(spec):
    payload = json.dumps(spec, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':'), allow_nan=False).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()


def make_approval(spec, user_reply):
    if not isinstance(user_reply, str) or not user_reply.strip():
        raise ValueError('缺少用户在规划展示之后的明确确认回复')
    return {
        'schema_version': RECORD_SCHEMA,
        'approval_scope': SCOPE,
        'approved_spec_sha256': spec_sha256(spec),
        'approved_title': spec['title'],
        'approved_experiment_layout': effective_experiment_layout(spec),
        'user_confirmation_excerpt': user_reply.strip(),
        'source': 'explicit_user_message',
    }


def verify_approval(spec, approval):
    if not isinstance(approval, dict):
        raise ValueError('确认记录必须是 JSON 对象')
    expected = {
        'schema_version': RECORD_SCHEMA,
        'approval_scope': SCOPE,
        'approved_spec_sha256': spec_sha256(spec),
        'approved_title': spec['title'],
        'approved_experiment_layout': effective_experiment_layout(spec),
        'source': 'explicit_user_message',
    }
    for key, value in expected.items():
        if approval.get(key) != value:
            raise ValueError(f'确认记录 {key} 不匹配；可能缺少确认、规划已变更或实验布局未确认')
    quote = approval.get('user_confirmation_excerpt')
    if not isinstance(quote, str) or len(quote.strip()) < 2:
        raise ValueError('确认记录缺少真实用户回复摘录')
    return True


def main():
    p = argparse.ArgumentParser(description='标准 Python 的书名、目录、逐节大纲确认记录辅助工具')
    p.add_argument('--spec', required=True, help='已向用户展示并最终确认的完整 book-spec JSON')
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--record', help='确认记录输出路径；仅在用户已明确回复确认后执行')
    group.add_argument('--verify', help='既有确认记录文件路径')
    p.add_argument('--user-reply', help='用户实际确认回复原文或准确摘录；不可由 Agent 编造')
    args = p.parse_args()
    try:
        spec = json.loads(Path(args.spec).read_text(encoding='utf-8-sig'))
        # Import lazily to share all validation with the initializer.
        from init_book import validate_spec
        validate_spec(spec)
        if args.record:
            if not args.user_reply:
                raise ValueError('生成确认记录必须提供 --user-reply')
            record = make_approval(spec, args.user_reply)
            path = Path(args.record)
            if path.exists():
                raise ValueError(f'记录已存在，禁止静默覆盖：{path}')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print(json.dumps({'status':'ok','record':str(path)}, ensure_ascii=False))
        else:
            record = json.loads(Path(args.verify).read_text(encoding='utf-8-sig'))
            verify_approval(spec, record)
            print(json.dumps({'status':'ok','message':'规划结构与确认记录匹配；用户真实性仍须结合聊天记录核对'},ensure_ascii=False))
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({'status':'error','message':str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
