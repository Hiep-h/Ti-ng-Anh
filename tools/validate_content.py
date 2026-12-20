#!/usr/bin/env python3
"""Kiểm định học liệu tĩnh trong content/ trước khi phát hành.
Chạy: python3 tools/validate_content.py   → in lỗi (FAIL) và cảnh báo (WARN); thoát mã 1 nếu có lỗi.
Chỉ kiểm cấu trúc, tính nhất quán, đáp án và nguồn gốc; KHÔNG thay thế việc người duyệt đọc lại nội dung."""
import json, hashlib, os, re, sys, unicodedata
from toeic_content import validate_set
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); C = os.environ.get('CONTENT_OUT', os.path.join(ROOT, 'content'))
fails, warns = [], []
def F(m): fails.append(m)
def W(m): warns.append(m)
def load(rel): return json.load(open(os.path.join(C, rel)))
LEVELS = {'A1', 'A2', 'B1', 'B2', 'C1', 'C2'}
REL_TYPES = {'đồng nghĩa', 'trái nghĩa', 'cùng họ', 'liên quan'}
PROV_KEYS = {'source_id', 'rights', 'license', 'original_or_adapted', 'status', 'checked_at', 'references'}
STATUS = {'draft', 'reviewed', 'pilot', 'published', 'retired'}
norm = lambda s: re.sub(r"[^a-z0-9' ]+", ' ', s.lower().replace('’', "'")).split()
def norm_words(s):
    ascii_text = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return ' '.join(re.findall(r'[a-z0-9]+', ascii_text))

def chk_prov(p, where):
    if not isinstance(p, dict): return F(f'{where}: thiếu provenance')
    miss = PROV_KEYS - set(p)
    if miss: F(f'{where}: provenance thiếu {sorted(miss)}')
    if p.get('status') not in STATUS: F(f'{where}: status không hợp lệ {p.get("status")}')
    if p.get('rights') not in ('original', 'licensed', 'public-domain', 'open-license'): F(f'{where}: rights chưa rõ')

man = load('manifest.json')
html = open(os.path.join(ROOT, 'index.html')).read()
gram_ids = set(re.findall(r"\['([a-z][0-9]-[a-z0-9-]+)','", html[html.index('const GRAM={'):html.index('const gramFind')]))
topics = set(re.findall(r"'([^']+)'", re.search(r"topic:\[(.*?)\]", html).group(1)))
with open(os.path.join(ROOT, 'content-src', 'practice_model_registry.json'), encoding='utf-8') as f:
    model_registry = json.load(f)['prompts']

# manifest: hash và đường dẫn
paths = set()
expected_counts = dict(vocab_cards=0, grammar_lessons=0, grammar_exercises=0, model_prompts=0,
    model_answers=0, dictation=0, shadowing=0, dictionary_forms=0, curriculum_units=0, toeic_sets=0, toeic_questions=0)
for bank, lst in man['banks'].items():
    for f in lst:
        rel = f['path']
        if not re.fullmatch(r'[a-z]+/[a-z0-9-]+\.json', rel):
            F(f'manifest: đường dẫn không hợp lệ {rel}'); continue
        if rel in paths: F(f'manifest: đường dẫn trùng {rel}')
        paths.add(rel)
        p = os.path.join(C, f['path'])
        if not os.path.exists(p): F(f'manifest: thiếu file {f["path"]}'); continue
        b = open(p, 'rb').read()
        if len(b) != f.get('bytes'): F(f'manifest: số byte sai {f["path"]}')
        if hashlib.sha256(b).hexdigest() != f['sha256']: F(f'manifest: hash sai {f["path"]}')

if fails:
    for m in fails: print('FAIL', m)
    sys.exit(1)
if man.get('content_revision') and man['content_revision'] != hashlib.sha256(json.dumps(man['banks'], sort_keys=True).encode()).hexdigest():
    F('manifest: content_revision sai')
card_ids = {}
card_deck = {}
keys, deck_ids, gram_seen, ids, model_seen, drill_seen = set(), set(), set(), set(), set(), set()
levels = {}
# 1. Vocabulary
for f in man['banks'].get('vocab', []):
    d = load(f['path']); chk_prov(d.get('provenance'), f['path'])
    if d.get('lvl') not in LEVELS: F(f'{f["path"]}: lvl')
    if d.get('topic') not in topics: W(f'{f["path"]}: topic "{d.get("topic")}" không có trong TOPICS của web')
    if d.get('id') in deck_ids: F(f'{f["path"]}: trùng deck ID')
    deck_ids.add(d.get('id'))
    exp = {'id': d.get('id'), 'version': d.get('version', 1), 'lvl': d.get('lvl'), 'cat': d.get('cat', 'topic'), 'topic': d.get('topic'),
           'n': sum(1 for c in d['cards'] if not c.get('retired')), 'status': (d.get('provenance') or {}).get('status')}
    for k, v in exp.items():
        if f.get(k) != v: F(f'manifest {f["path"]}: {k} tóm tắt sai ({f.get(k)!r} ≠ {v!r})')
    expected_counts['vocab_cards'] += len(d['cards'])
    meta = dict(id=d['id'], version=d.get('version',1), lvl=d['lvl'], cat=d.get('cat','topic'), topic=d['topic'],
                n=sum(not c.get('retired') for c in d['cards']), status=(d.get('provenance') or {}).get('status'))
    if any(f.get(k)!=v for k,v in meta.items()): F(f'{f["path"]}: vocab catalog metadata sai')
    for c in d['cards']:
        cid = c.get('id', '?'); where = f'{f["path"]}#{cid}'
        for k in ('id', 'w', 'pos', 'lvl', 'ipa', 'vi', 'def', 'ex', 'ex_vi'):
            if not c.get(k): F(f'{where}: thiếu {k}')
        if cid in card_ids: F(f'{where}: trùng id với {card_ids[cid]}')
        card_ids[cid] = f['path']
        card_deck[cid] = d['id']
        levels[c['lvl']] = levels.get(c['lvl'], 0) + 1
        key = (c['w'].lower(), c['pos'], c['def'].lower())
        if key in keys: F(f'{where}: trùng lemma+pos+nghĩa')
        keys.add(key)
        if c.get('lvl') not in LEVELS: F(f'{where}: lvl')
        if not isinstance(c.get('fam'), str): F(f'{where}: fam phải là chuỗi (có thể rỗng)')
        if c.get('pos') not in {'n','v','adj','adv','phr','phrase','prep','conj','pron','det','interj'}:
            F(f'{where}: pos không hợp lệ')
        if 'forms' in c:
            forms = c['forms']
            if not isinstance(forms, list) or any(not isinstance(a, str) or not a.strip() for a in forms) or len(forms) != len(set(forms)):
                F(f'{where}: forms cần danh sách chuỗi không trùng')
            elif not any(' ' + norm_words(a) + ' ' in ' ' + norm_words(c['ex']) + ' ' for a in [c['w']] + forms):
                F(f'{where}: ví dụ không chứa nguyên mục từ hoặc một dạng khai báo')
        if not re.fullmatch(r'/[^/\s][^/]*/', c.get('ipa', '')): F(f'{where}: IPA phải nằm giữa / /')
        if re.search(r'[A-Zgr](?=[^/]*/$)', c.get('ipa', '')[1:]) and 'ɡ' not in c['ipa'] and re.search(r'g', c['ipa']): W(f'{where}: IPA dùng chữ g thường thay vì ɡ')
        stem = norm(c['w'])[0][:max(3, len(norm(c['w'])[0]) - 3)]
        if not any(t.startswith(stem) for t in norm(c['ex'])): F(f'{where}: câu ví dụ không chứa từ "{c["w"]}"')
        if len(c['ex'].split()) > 25: W(f'{where}: ví dụ dài')
        if not 2 <= len(c.get('col', [])) <= 4: W(f'{where}: col nên 2–4 cụm')
        for r in c.get('rel', []):
            if r.get('type') not in REL_TYPES: F(f'{where}: rel.type "{r.get("type")}"')
        if not 1 <= len(c.get('rel', [])) <= 4: W(f'{where}: rel nên 1–4 mục')

# 2–3. Grammar + exercises
EX_TYPES = {'mcq', 'type', 'error', 'order', 'rewrite', 'trans'}
for f in man['banks'].get('grammar', []):
    g = load(f['path']); chk_prov(g.get('provenance'), f['path']); gid = g.get('id')
    if gid not in gram_ids: F(f'{f["path"]}: id {gid} không có trong GRAM')
    meta = dict(id=gid, version=g.get('version'), level=g.get('level'), n=len(g.get('exercises',[])), status=(g.get('provenance') or {}).get('status'))
    if any(f.get(k)!=v for k,v in meta.items()): F(f'{f["path"]}: grammar catalog metadata sai')
    for k in ('intro_vi', 'form', 'usage', 'notes_vi', 'mistakes', 'exercises'):
        if not g.get(k): F(f'{f["path"]}: thiếu {k}')
    if gid in gram_seen: F(f'{f["path"]}: trùng grammar ID')
    for k, v in {'id': gid, 'version': g.get('version'), 'level': g.get('level'), 'n': len(g.get('exercises') or []), 'status': (g.get('provenance') or {}).get('status')}.items():
        if f.get(k) != v: F(f'manifest {f["path"]}: {k} tóm tắt sai')
    if f['path'] != f'grammar/{gid}.json': F(f'{f["path"]}: tên file phải là grammar/<id>.json')
    gram_seen.add(gid)
    ex = g.get('exercises', []); qs = set()
    expected_counts['grammar_lessons'] += 1
    expected_counts['grammar_exercises'] += len(ex)
    if len(ex) < 30: W(f'{f["path"]}: mới có {len(ex)}/30 câu')
    for e in ex:
        where = f'{f["path"]}#{e.get("id")}'
        if not e.get('id') or e.get('id') in ids: F(f'{where}: trùng id')
        ids.add(e.get('id'))
        t = e.get('type')
        if t not in EX_TYPES: F(f'{where}: type'); continue
        if not e.get('explain_vi'): F(f'{where}: thiếu explain_vi')
        key = (t, e.get('q') or str(e.get('answer')))
        if key in qs: F(f'{where}: câu trùng')
        qs.add(key)
        if t == 'mcq':
            o = e.get('options', [])
            if len(o) != 4 or len(set(o)) != 4: F(f'{where}: cần 4 phương án khác nhau')
            if not isinstance(e.get('answer'), int) or not 0 <= e['answer'] <= 3: F(f'{where}: answer 0–3')
            if '_____' not in e['q']: F(f'{where}: thiếu chỗ trống _____')
        if t == 'type':
            if e['q'].count('_____') != 1: F(f'{where}: điền từ cần đúng 1 chỗ trống')
            if not isinstance(e.get('answer'), list) or not e['answer'] or any(not isinstance(a,str) or not a.strip() for a in e['answer']): F(f'{where}: cần danh sách đáp án không rỗng')
        if t == 'error':
            o = e.get('options', [])
            if len(o) != 4 or len(set(o)) != 4 or not all(isinstance(x,str) and x.strip() for x in o): F(f'{where}: cần 4 phần gạch chân khác nhau, không rỗng')
            for part in o:
                if part not in e['q']: F(f'{where}: phần "{part}" không có nguyên văn trong câu')
            if not isinstance(e.get('answer'), int) or not 0 <= e['answer'] < len(o) or not e.get('fix'): F(f'{where}: thiếu answer/fix')
        if t == 'order':
            a = e['answer'] if isinstance(e['answer'], str) else e['answer'][0]
            if not 3 <= len(a.split()) <= 18: F(f'{where}: câu sắp xếp 3–18 từ')
            if not e.get('vi'): W(f'{where}: thiếu nghĩa tiếng Việt')
        if t in ('rewrite', 'trans'):
            if not isinstance(e.get('answer'), list) or not e['answer'] or any(not isinstance(a,str) or not a.strip() for a in e['answer']): F(f'{where}: cần danh sách đáp án chấp nhận không rỗng')
    # đáp án MCQ trải đều
    pos = [e['answer'] for e in ex if e.get('type') == 'mcq']
    if pos and max(pos.count(i) for i in range(4)) > max(3, len(pos) * 0.6): W(f'{f["path"]}: đáp án MCQ dồn vào một vị trí {pos}')

# 4. Model answers
for f in man['banks'].get('model', []):
    d = load(f['path'])
    for pid, v in d['answers'].items():
        if pid in model_seen: F(f'trùng model prompt {pid}')
        model_seen.add(pid)
        expected_counts['model_prompts'] += 1
        expected_counts['model_answers'] += sum(bool(v.get(lv)) for lv in ('B1', 'B2'))
        if v.get('split', 'practice') != 'practice': F(f'{pid}: không xuất model mock/holdout')
        where = f'{f["path"]}#{pid}'; chk_prov(v.get('provenance'), where)
        if type(v.get("prompt_version")) is not int: F(f"{where}: prompt_version phải là số nguyên")
        snap = model_registry.get(pid)
        if not snap or snap['split'] != 'practice' or any(v.get(k) != val for k, val in snap.items()):
            F(f'{where}: prompt/version/split không khớp registry practice')
        elif v.get('prompt_fingerprint') != hashlib.sha256(json.dumps(snap, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest():
            F(f'{where}: prompt fingerprint sai')
        for k in ('outline_vi', 'phrases', 'checklist_vi', 'B1', 'B2'):
            if not v.get(k): F(f'{where}: thiếu {k}')
        for lv in ('B1', 'B2'):
            n = len(re.findall(r"[A-Za-z’']+", v.get(lv, '')))
            mins = {'writing1': 120, 'writing2': 250}.get(f"{v['skill']}{v['part']}")
            if mins and n < mins: F(f'{where}.{lv}: {n} từ < {mins}')
            if mins and n > mins * 1.6: W(f'{where}.{lv}: {n} từ, dài so với yêu cầu')
        if v['skill'] == 'speaking' and v['part'] == 2:
            options = v.get('prompt_options', [])
            if len(options) != 3: F(f'{where}: Part 2 cần 3 lựa chọn')
            for lv in ('B1','B2'):
                if not all(o.lower() in v[lv].lower() for o in options):
                    W(f'{where}.{lv}: bài Part 2 chưa nhắc nguyên văn đủ 3 lựa chọn')
        if v['skill'] == 'speaking' and v['part'] == 1:
            for lv in ('B1','B2'):
                if len(re.findall(r'^\s*[123]\. ', v[lv], re.M)) != 6:
                    F(f'{where}.{lv}: Part 1 cần 6 câu trả lời đánh số')

# 5. Dictation
for f in man['banks'].get('dictation', []):
    for x in load(f['path'])['items']:
        expected_counts['dictation'] += 1
        if x['id'] in drill_seen: F(f'trùng drill ID {x["id"]}')
        drill_seen.add(x['id'])
        if not x.get('segments'): F(f'{x["id"]}: thiếu segments')
        where = f'{f["path"]}#{x["id"]}'; chk_prov(x.get('provenance'), where)
        if x.get('level') not in LEVELS: F(f'{where}: level')
        if x.get('topic') not in topics: W(f'{where}: topic ngoài TOPICS')
        for i, s in enumerate(x['segments']):
            n = len(s.split())
            lim = {'A1': 12, 'A2': 16, 'B1': 20, 'B2': 24}.get(x['level'], 24)
            if n > lim: F(f'{where}: đoạn {i+1} dài {n} từ > {lim}')
        for k, alts in (x.get('accept') or {}).items():
            if not k.isdigit() or int(k) >= len(x['segments']):
                F(f'{where}: accept key {k}'); continue
            for a in alts:
                if a == x['segments'][int(k)]: W(f'{where}: accept trùng câu gốc')
# 6. Shadowing
for f in man['banks'].get('shadowing', []):
    for x in load(f['path'])['items']:
        expected_counts['shadowing'] += 1
        if x['id'] in drill_seen: F(f'trùng drill ID {x["id"]}')
        drill_seen.add(x['id'])
        if not x.get('segments'): F(f'{x["id"]}: thiếu segments')
        where = f'{f["path"]}#{x["id"]}'; chk_prov(x.get('provenance'), where)
        if x['level'] not in LEVELS: F(f'{where}: level'); continue
        words = sum(len(s['text'].replace('|', ' ').split()) for s in x['segments'])
        secs = words / 2.3
        lo, hi = {'A1': (8, 60), 'A2': (10, 60), 'B1': (15, 90), 'B2': (15, 90)}.get(x['level'], (15, 90))
        if not lo <= secs <= hi: W(f'{where}: ước tính {secs:.0f}s ngoài khoảng {lo}–{hi}s')
        for s in x['segments']:
            for st in s.get('stress', []):
                if st.lower() not in s['text'].lower(): F(f'{where}: từ nhấn "{st}" không có trong câu')
# 7. Dictionary
for f in man['banks'].get('dictionary', []):
    d = load(f['path'])
    expected_counts['dictionary_forms'] += len(d['entries'])
    if set(d.get('decks', {})) != deck_ids: F('dictionary: danh sách deck chưa khớp')
    if d.get('card_deck') != card_deck: F('dictionary: card_deck không khớp mục từ/deck')
    if any(d['decks'].get(deck) != f'vocab/{deck}.json' for deck in deck_ids): F('dictionary: đường dẫn deck sai')
    covered = set()
    for form, ids in d['entries'].items():
        covered.update(ids)
        for i in ids:
            if i not in card_ids: F(f'{f["path"]}: "{form}" trỏ tới mục không tồn tại {i}')
    for cid in card_ids:
        if cid not in covered: F(f'{f["path"]}: mục {cid} chưa có trong từ điển')
# 8. Curriculum
for f in man['banks'].get('curriculum', []):
    d = load(f['path']); ids = [u['id'] for u in d['units']]
    expected_counts['curriculum_units'] += len(ids)
    if len(ids) != len(set(ids)): F(f'{f["path"]}: trùng id đơn vị')
    for u in d['units']:
        if u['grammar_id'] not in gram_ids: F(f'{f["path"]}#{u["id"]}: grammar_id không có trong GRAM')
        if u['vocab_topic'] not in topics: F(f'{f["path"]}#{u["id"]}: vocab_topic')
        for p in u['prerequisites']:
            if p not in ids or ids.index(p) >= ids.index(u['id']): F(f'{f["path"]}#{u["id"]}: tiên quyết sai {p}')

# 9. TOEIC: public practice only; exact source excerpts and catalog consistency.
toeic_seen, toeic_qids, toeic_prompts = set(), set(), set()
toeic_positions = {part: [0,0,0,0] for part in (3,4)}
for f in man['banks'].get('toeic', []):
    d = load(f['path'])
    where = f['path']
    errors = validate_set(d)
    for err in errors: F(f'{where}: {err}')
    if errors: continue
    chk_prov(d.get('provenance'), where)
    if d['id'] in toeic_seen: F(f'{where}: trùng TOEIC set')
    toeic_seen.add(d['id'])
    expected_counts['toeic_sets'] += 1
    expected_counts['toeic_questions'] += len(d['items'])
    if f['path'] != f"toeic/{d['id']}.json" or any(f.get(k)!=d[k] for k in ('id','part','level','title','split','version')) or f.get('count')!=len(d['items']):
        F(f'{where}: TOEIC catalog metadata sai')
    for q in d['items']:
        if d['part'] in toeic_positions: toeic_positions[d['part']][q['answer']] += 1
        if q['id'] in toeic_qids: F(f"{where}: trùng TOEIC question ID {q['id']}")
        toeic_qids.add(q['id'])
        if d['part'] in (2,5):
            prompt = norm_words(q['q'])
            if prompt in toeic_prompts: F(f"{where}: trùng TOEIC prompt {q['id']}")
            toeic_prompts.add(prompt)
# Each three-question mini set cannot cover four answer slots. Check the whole
# Part 3/4 bank to avoid systematically omitting one position.
for part, positions in toeic_positions.items():
    if sum(positions) >= 12 and (min(positions)==0 or max(positions)*2>sum(positions)):
        F(f'TOEIC Part {part}: phân bố đáp án thiếu hoặc lệch vị trí {positions}')
if man.get('counts') != expected_counts:
    F(f'manifest: counts không khớp {expected_counts}')
if man.get('vocab_by_level', levels) != levels: F('manifest: vocab_by_level không khớp')
for m in warns: print('WARN', m)
for m in fails: print('FAIL', m)
print(f'Kết quả: {len(fails)} lỗi, {len(warns)} cảnh báo. Số lượng: {json.dumps(man.get("counts"), ensure_ascii=False)}')
sys.exit(1 if fails else 0)
