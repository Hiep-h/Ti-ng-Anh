#!/usr/bin/env python3
"""Dựng thư mục content/ (học liệu tĩnh, không cần AI) từ nguồn tự soạn trong content-src/."""
import json, re, hashlib, os, sys, datetime
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SRC = os.path.join(REPO, 'content-src'); OUT = os.path.join(REPO, 'content')
TODAY = '2026-12-19'
PROV = {"source_id": "ORIGINAL", "url": None, "retrieved_at": None, "rights": "original", "license": "Nội dung soạn mới cho dự án Hiep-h/Ti-ng-Anh; chủ repo quyết định giấy phép phát hành",
        "original_or_adapted": "original", "author": "Claude (Anthropic) theo yêu cầu của Hiệp", "reviewer": None, "status": "pilot", "checked_at": TODAY}
def prov(refs, **kw): p = dict(PROV, references=refs); p.update(kw); return p
def w(rel, obj):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':')); open(p, 'w').write(s); return rel, s

html = open(os.path.join(REPO, 'index.html')).read()
gb = html[html.index('const GRAM={'):html.index('const gramFind')]
GRAM = {}
for lv, body in re.findall(r"\n ([A-C][12]):\[(.*?)\](?=,?\n)", gb):
    GRAM[lv] = re.findall(r"\['([a-z0-9-]+)','((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\]", body)
TOPICS = re.findall(r"'([^']+)'", re.search(r"topic:\[(.*?)\]", html).group(1))
files = {}

# 1. Vocabulary
ns = {}; exec(open(os.path.join(SRC, 'vocab_b1_education.py')).read(), ns)
cards, seen = [], set()
for (wd, pos, lvl, ipa, vi, df, ex, exvi, col, fam, rel) in ns['C']:
    cid = f"{re.sub(r'[^a-z]+', '-', wd.lower()).strip('-')}.{pos}.1"
    assert cid not in seen, cid; seen.add(cid)
    cards.append({"id": cid, "w": wd, "pos": pos, "lvl": lvl, "ipa": ipa, "accent": "BrE", "vi": vi, "def": df, "ex": ex, "ex_vi": exvi,
                  "col": col, "fam": fam, "rel": [{"w": a, "type": b, "vi": c} for a, b, c in rel]})
deck = {"id": "b1-education-01", "version": 1, "lvl": "B1", "cat": "topic", "topic": "Education & learning", "cards": cards,
        "provenance": prov(["CAM-VIU", "OXF", "EVP", "MAC-B1"], level_note="Cấp độ ước tính theo nghĩa, chưa đối chiếu English Vocabulary Profile")}
assert deck['topic'] in TOPICS
files['vocab'] = [w('vocab/b1-education-01.json', deck)]

# 2. Grammar lessons (+ 3. exercises nằm trong lesson theo format gram_<id> của web)
g = json.load(open(os.path.join(SRC, 'gram_b1_ppps.json')))
g.update({"id": "b1-ppps", "version": 1, "level": "B1", "provenance": prov(["CAM-EGIU2", "EGP", "MAC-B1", "BC-G"])})
for i, e in enumerate(g['exercises']): e['id'] = f"b1-ppps-{i+1:02d}"
files['grammar'] = [w('grammar/b1-ppps.json', g)]

# 4. Model answers
m = json.load(open(os.path.join(SRC, 'model_lo1.json')))
for k, v in m.items(): v['provenance'] = prov(["ULIS", "BC-W", "BC-S", "CAM-B1", "CAM-B2"])
files['model'] = [w('model/vle-lo1.json', {"id": "vle-lo1", "version": 1, "answers": m})]

# 5–6. Dictation, shadowing (audio: đọc bằng giọng máy của trình duyệt, chưa có file audio có quyền)
ds = json.load(open(os.path.join(SRC, 'dictation_shadow_lo1.json')))
for x in ds['dictation']: x.update(version=1, audio=None, tts=True, provenance=prov(["VOA", "BC-L"]))
for x in ds['shadowing']: x.update(version=1, audio=None, tts=True, provenance=prov(["VOA", "BC-S"]))
files['dictation'] = [w('dictation/lo1.json', {"id": "dictation-lo1", "items": ds['dictation']})]
files['shadowing'] = [w('shadowing/lo1.json', {"id": "shadowing-lo1", "items": ds['shadowing']})]

# 7. Dictionary: chỉ mục từ dạng biến đổi → mục từ trong Vocabulary Bank (dùng chung id)
IRR = {"fail": [], "struggle": ["struggles", "struggled", "struggling"], "enrol": ["enrols", "enrolled", "enrolling", "enroll", "enrolls"],
       "submit": ["submits", "submitted", "submitting"], "memorise": ["memorises", "memorised", "memorising", "memorize", "memorized", "memorizing", "memorizes"],
       "revise": ["revises", "revised", "revising"], "graduate": ["graduates", "graduated", "graduating"], "achieve": ["achieves", "achieved", "achieving"],
       "encourage": ["encourages", "encouraged", "encouraging"], "concentrate": ["concentrates", "concentrated", "concentrating"],
       "attend": ["attends", "attended", "attending"], "take notes": ["took notes", "taking notes", "taken notes", "takes notes"]}
def forms(c):
    wd, pos = c['w'], c['pos']
    if wd in IRR and IRR[wd]: return IRR[wd]
    if pos == 'v': return [wd + 's', wd + 'ed', wd + 'ing']
    if pos == 'n' and ' ' not in wd and not wd.endswith(('s', 'ism', 'ledge', 'back', 'ance')) and wd not in ('research', 'progress', 'motivation', 'knowledge', 'revision'):
        return [wd[:-1] + 'ies' if re.search(r'[^aeiou]y$', wd) else wd + 's']
    return []
idx = {}
for c in cards:
    for f in [c['w'].lower()] + [x.lower() for x in forms(c)]:
        idx.setdefault(f, [])
        if c['id'] not in idx[f]: idx[f].append(c['id'])
files['dictionary'] = [w('dict/index.json', {"id": "dict-index", "version": 1, "entries": idx, "decks": {"b1-education-01": "vocab/b1-education-01.json"},
    "provenance": prov(["KAIKKI", "CMU"], note="Dạng từ sinh bằng quy tắc + bảng bất quy tắc nhỏ; IPA lấy từ Vocabulary Bank, chưa đối chiếu CMUdict")})]

# 8. Curriculum: 48 đơn vị A1–B2 theo ID ngữ pháp sẵn có
CANDO = {"A1": "Hiểu và dùng câu rất quen thuộc về bản thân, gia đình, nơi ở; trao đổi đơn giản khi người kia nói chậm.",
         "A2": "Trao đổi thông tin quen thuộc hằng ngày; kể ngắn về quá khứ, kế hoạch; viết tin nhắn đơn giản.",
         "B1": "Hiểu ý chính về chủ đề quen thuộc; xử lý tình huống khi đi lại; viết văn bản liên kết đơn giản; nêu và giải thích ý kiến.",
         "B2": "Hiểu văn bản phức tạp về chủ đề cụ thể và trừu tượng; giao tiếp trôi chảy; viết rõ ràng, chi tiết và lập luận có ưu nhược điểm."}
SK = ["reading", "listening", "writing", "speaking"]
units, prev = [], None
for lv in ["A1", "A2", "B1", "B2"]:
    for i, (gid, title, summ) in enumerate(GRAM[lv]):
        uid = f"cu-{lv.lower()}-{i+1:02d}"
        units.append({"id": uid, "level": lv, "order": len(units) + 1, "title": title.replace("\\'", "'"), "objective_vi": summ.replace("\\'", "'"),
                      "can_do_vi": CANDO[lv], "skill_focus": SK[i % 4], "vocab_topic": TOPICS[(i + {"A1": 0, "A2": 3, "B1": 6, "B2": 9}[lv]) % len(TOPICS)],
                      "grammar_id": gid, "dictation_level": lv, "shadowing_level": lv, "estimated_minutes": 60,
                      "prerequisites": [prev] if prev else [], "mastery": {"grammar_min_ratio": 0.8, "vocab_mastered_ratio": 0.7}})
        prev = uid
files['curriculum'] = [w('curriculum/a1-b2.json', {"id": "curriculum-a1-b2", "version": 1, "units": units,
    "provenance": prov(["CEFR", "EGP", "MAC-B1", "MAC-B2", "CAM-EGIU"], note="Thứ tự theo danh sách GRAM của web; can-do diễn đạt lại theo thang chung CEFR")})]

manifest = {"type": "content-manifest", "v": 1, "built_at": TODAY, "banks": {}}
for bank, lst in files.items():
    manifest['banks'][bank] = [{"path": rel, "sha256": hashlib.sha256(s.encode()).hexdigest(), "bytes": len(s.encode())} for rel, s in lst]
manifest['counts'] = {"vocab_cards": len(cards), "grammar_lessons": 1, "grammar_exercises": len(g['exercises']), "model_prompts": len(m),
                      "model_answers": sum(1 for v in m.values() for k in ('B1', 'B2') if v.get(k)), "dictation": len(ds['dictation']),
                      "shadowing": len(ds['shadowing']), "dictionary_forms": len(idx), "curriculum_units": len(units)}
json.dump(manifest, open(os.path.join(OUT, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(manifest['counts'], ensure_ascii=False))
