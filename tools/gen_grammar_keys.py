#!/usr/bin/env python3
"""Sinh seed SQL cho bảng vle_grammar_keys (migration 010) từ content/grammar/*.json.

Chỉ lấy bài máy chấm được: mcq, error, type, order không tự soát.
Bỏ rewrite, trans và order có grading self_check_if_variant (người học tự đối chiếu).
Đáp án bài ngữ pháp vốn công khai trong content/; bảng khoá chỉ để máy chủ tự chấm lịch ôn.

Dùng: python3 tools/gen_grammar_keys.py > /tmp/grammar_keys.sql
      python3 tools/gen_grammar_keys.py --check   (in số lượng, không in SQL)
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'content', 'grammar', '*.json'))):
        L = json.load(open(f, encoding='utf-8'))
        ver = int(L['version'])
        for e in L.get('exercises', []):
            t, g = e.get('type'), e.get('grading')
            if not e.get('id') or g:
                continue
            if t in ('mcq', 'error'):
                ans = int(e['answer'])
            elif t in ('type', 'order'):
                ans = [str(a) for a in ([e['answer']] if isinstance(e['answer'], str) else e['answer']) if str(a).strip()]
                if not ans:
                    continue
            else:
                continue
            out.append((e['id'], ver, L['id'], t, ans))
    return out


def q(s):
    return "'" + s.replace("'", "''") + "'"


def main():
    R = rows()
    if '--check' in sys.argv:
        from collections import Counter
        print(len(R), dict(Counter(r[3] for r in R)))
        return
    print('-- Sinh tự động bởi tools/gen_grammar_keys.py. Chạy lại an toàn (cập nhật theo khoá chính).')
    for i in range(0, len(R), 200):
        chunk = R[i:i + 200]
        vals = ',\n'.join(f"({q(r[0])},{r[1]},{q(r[2])},{q(r[3])},{q(json.dumps(r[4], ensure_ascii=False, separators=(',', ':')))}::jsonb)" for r in chunk)
        print('insert into public.vle_grammar_keys (exercise_id, lesson_version, lesson_id, kind, answer) values\n' + vals +
              '\non conflict (exercise_id, lesson_version) do update set lesson_id = excluded.lesson_id, kind = excluded.kind, answer = excluded.answer;')


if __name__ == '__main__':
    main()
