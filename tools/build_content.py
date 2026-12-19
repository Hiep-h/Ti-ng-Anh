#!/usr/bin/env python3
"""Dựng thư mục content/ (học liệu tĩnh, không cần AI) từ nguồn tự soạn trong content-src/."""
import json, re, hashlib, os, sys, ast
from pathlib import Path
from collections import Counter
from toeic_content import validate_set
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SRC = os.path.join(REPO, 'content-src'); OUT = os.path.join(REPO, 'content')
TODAY = '2026-12-19'
SRC = Path(SRC); OUT = Path(os.environ.get("CONTENT_OUT", OUT))
PROV = {"source_id": "ORIGINAL", "url": None, "retrieved_at": None, "rights": "original", "license": "Nội dung soạn mới cho dự án Hiep-h/Ti-ng-Anh; chủ repo quyết định giấy phép phát hành",
        "original_or_adapted": "original", "author": "Claude (Anthropic) theo yêu cầu của Hiệp", "reviewer": None, "status": "pilot", "checked_at": TODAY}
def prov(refs, **kw): p = dict(PROV, references=refs); p.update(kw); return p
def w(rel, obj):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':')); Path(p).write_text(s, encoding='utf-8'); return rel, s

html = open(os.path.join(REPO, 'index.html')).read()
gb = html[html.index('const GRAM={'):html.index('const gramFind')]
GRAM = {}
for lv, body in re.findall(r"\n ([A-C][12]):\[(.*?)\](?=,?\n)", gb):
    GRAM[lv] = re.findall(r"\['([a-z0-9-]+)','((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\]", body)
TOPICS = re.findall(r"'([^']+)'", re.search(r"topic:\[(.*?)\]", html).group(1))
files = {}
# Thông tin tóm tắt từng file ghi vào manifest để web liệt kê mà không phải tải cả file (loader tải lười)
META = {}

# Load original legacy lot, and discover additional JSON lots (no arbitrary Python execution).
def read_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def merge_prov(record, refs, **default):
    record["provenance"] = prov(refs, **default) | record.get("provenance", {})
    return record

def assert_unseen(value, seen, kind):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", value) or value in seen:
        raise ValueError(f"{kind}: duplicate/missing ID {value}")
    seen.add(value)

legacy = SRC / "vocab_b1_education.py"
tree = ast.parse(legacy.read_text(encoding="utf-8"))
old_rows = next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id=="C" for t in n.targets))
old_cards = []
for (wd, pos, lvl, ipa, vi, df, ex, exvi, col, fam, rel) in old_rows:
    cid = f"{re.sub(r'[^a-z]+', '-', wd.lower()).strip('-')}.{pos}.1"
    old_cards.append({"id": cid, "w": wd, "pos": pos, "lvl": lvl, "ipa": ipa, "accent": "BrE", "vi": vi, "def": df,
        "ex": ex, "ex_vi": exvi, "col": col, "fam": fam, "rel": [{"w": a, "type": b, "vi": c} for a,b,c in rel]})
decks = [merge_prov({"id":"b1-education-01", "version":2, "lvl":"B1", "cat":"topic",
     "topic":"Education & learning", "cards":old_cards}, ["CAM-VIU","OXF","EVP","MAC-B1"],
     level_note="50 B1, 2 B2 theo nhãn ước tính; chưa xác minh EVP", reviewer=None)]
for p in sorted(SRC.glob("vocab_*.json")):
    decks.append(merge_prov(read_json(p), ["CAM-VIU","OXF","EVP","MAC-B1"],
                            author="Đốm (ChatGPT)", level_note="CEFR ước tính, chưa hiệu chuẩn"))
deck_ids, card_seen = set(), set()
cards = []
files["vocab"] = []
for d in decks:
    assert_unseen(d["id"], deck_ids, "deck")
    for c in d["cards"]:
        assert_unseen(c["id"], card_seen, "card")
        cards.append(c)
    files["vocab"].append(w(f"vocab/{d['id']}.json", d))
    META[f"vocab/{d['id']}.json"] = {"id": d["id"], "version": d.get("version", 1), "lvl": d["lvl"], "cat": d.get("cat", "topic"), "topic": d["topic"],
        "n": sum(1 for c in d["cards"] if not c.get("retired")), "status": (d.get("provenance") or {}).get("status")}

grammar = []
gram_seen = set()
files["grammar"] = []
for p in sorted(SRC.glob("gram_*.json")):
    g = read_json(p)
    gid = g.get("id") or ("b1-ppps" if p.name == "gram_b1_ppps.json" else None)
    assert_unseen(gid, gram_seen, "grammar")
    g.update(id=gid, version=g.get("version", 2 if gid=="b1-ppps" else 1), level=g.get("level", gid[:2].upper()))
    merge_prov(g, ["CAM-EGIU2","EGP","MAC-B1","BC-G"],
               reviewer=None)
    for i,e in enumerate(g["exercises"]):
        e.setdefault("id", f"{gid}-{i+1:02d}")
    grammar.append(g); files["grammar"].append(w(f"grammar/{gid}.json", g))
    META[f"grammar/{gid}.json"] = {"id": gid, "version": g["version"], "level": g["level"], "n": len(g["exercises"]), "status": (g.get("provenance") or {}).get("status")}

model_registry = read_json(SRC / "practice_model_registry.json")["prompts"]
models = {}
files["model"] = []
for p in sorted(SRC.glob("model_*.json")):
    lot = read_json(p); lotid = p.stem.replace("model_","vle-",1).replace("_","-")
    for k,v in lot.items():
        if k in models: raise ValueError(f"duplicate model prompt {k}; replace old record, do not add second public entry")
        if type(v.get("prompt_version")) is not int: raise ValueError(f"model {k}: prompt_version must be int")
        if v.get("split") != "practice": raise ValueError("private mock/holdout cannot be emitted")
        snap = model_registry.get(k)
        if not snap or snap["split"] != "practice" or any(v.get(field) != expected for field, expected in snap.items()):
            raise ValueError(f"model {k}: prompt/version/split mismatch with public registry")
        fingerprint = hashlib.sha256(json.dumps(snap, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        if v.get("prompt_fingerprint") != fingerprint:
            raise ValueError(f"model {k}: prompt fingerprint mismatch")
        merge_prov(v, ["ULIS","BC-W","BC-S","CAM-B1","CAM-B2"])
        models[k] = v
    files["model"].append(w(f"model/{lotid}.json", {"id":lotid,"version":1,"answers":lot}))

drills = {"dictation": [], "shadowing": []}
drill_ids = set()
for kind in drills:
    files[kind] = []
for p in sorted(SRC.glob("dictation_shadow_*.json")):
    lot = read_json(p); lotid = p.stem.removeprefix("dictation_shadow_").replace("_","-")
    for kind in drills:
        for x in lot.get(kind, []):
            assert_unseen(x["id"], drill_ids, "drill")
            x.setdefault("version", 1); x.setdefault("audio",None); x.setdefault("tts",True)
            merge_prov(x, ["VOA","BC-L" if kind=="dictation" else "BC-S"])
        items = lot.get(kind, [])
        drills[kind].extend(items)
        if items: files[kind].append(w(f"{kind}/{lotid}.json", {"id":f"{kind}-{lotid}", "items":items}))

# 7. Dictionary: chỉ mục từ dạng biến đổi → mục từ trong Vocabulary Bank (dùng chung id)
IRR = {"fail": [], "struggle": ["struggles", "struggled", "struggling"], "enrol": ["enrols", "enrolled", "enrolling", "enroll", "enrolls"],
       "submit": ["submits", "submitted", "submitting"], "memorise": ["memorises", "memorised", "memorising", "memorize", "memorized", "memorizing", "memorizes"],
       "revise": ["revises", "revised", "revising"], "graduate": ["graduates", "graduated", "graduating"], "achieve": ["achieves", "achieved", "achieving"],
       "encourage": ["encourages", "encouraged", "encouraging"], "concentrate": ["concentrates", "concentrated", "concentrating"],
       "attend": ["attends", "attended", "attending"], "take notes": ["took notes", "taking notes", "taken notes", "takes notes"]}
def forms(c):
    # Explicit source forms take precedence. For legacy, avoid overgenerating doubtful forms.
    if "forms" in c: return c["forms"]
    wd, pos = c["w"], c["pos"]
    if wd in IRR and IRR[wd]: return IRR[wd]
    if wd == "campus": return ["campuses"]
    if pos == "v":
        third = wd[:-1]+"ies" if re.search(r"[^aeiou]y$", wd) else wd+("es" if wd.endswith(("s","sh","ch","x","z","o")) else "s")
        past = wd[:-1]+"ied" if re.search(r"[^aeiou]y$",wd) else wd+("d" if wd.endswith("e") else "ed")
        ing = wd[:-1]+"ing" if wd.endswith("e") and not wd.endswith("ee") else wd+"ing"
        return [third,past,ing]
    if pos == "n" and " " not in wd and not wd.endswith(("s","ism","ledge","back","ance")) and wd not in ("research","progress","motivation","knowledge","revision"):
        return [wd[:-1]+"ies" if re.search(r"[^aeiou]y$",wd) else wd+("es" if wd.endswith(("sh","ch","x","z")) else "s")]
    return []
idx = {}
for c in cards:
    for f in [c['w'].lower()] + [x.lower() for x in forms(c)]:
        idx.setdefault(f, [])
        if c['id'] not in idx[f]: idx[f].append(c['id'])
files['dictionary'] = [w('dict/index.json', {"id": "dict-index", "version": 1, "entries": idx, "decks": {d["id"]: f"vocab/{d['id']}.json" for d in decks},
    "card_decks": {c["id"]: d["id"] for d in decks for c in d["cards"]},
    "provenance": prov(["KAIKKI", "CMU"], note="Dạng từ mới khai báo trong nguồn; lô cũ dùng quy tắc + bảng bất quy tắc. IPA lấy từ Vocabulary Bank, chưa đối chiếu CMUdict")})]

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

# 9. TOEIC-inspired public practice, independent of VSTEP registry.
toeic = []
files["toeic"] = []
toeic_ids, toeic_questions = set(), set()
for path in sorted(SRC.glob("toeic_*.json")):
    for item in read_json(path)["sets"]:
        errors = validate_set(item)
        if errors: raise ValueError(f"TOEIC {item.get('id')}: {errors}")
        assert_unseen(item["id"], toeic_ids, "TOEIC set")
        for q in item["items"]:
            assert_unseen(q["id"], toeic_questions, "TOEIC question")
        merge_prov(item, ["ETS-TOEIC-FORMAT"], author="Đốm (ChatGPT)", reviewer=None,
                   note="Original practice; format reference only, no official items or score mapping.")
        toeic.append(item)
        files["toeic"].append(w(f"toeic/{item['id']}.json",item))

manifest = {"type": "content-manifest", "v": 1, "built_at": TODAY, "banks": {}}
for bank, lst in files.items():
    manifest['banks'][bank] = [dict({"path": rel, "sha256": hashlib.sha256(s.encode()).hexdigest(), "bytes": len(s.encode())}, **META.get(rel, {})) for rel, s in lst]
manifest["counts"] = {"vocab_cards":len(cards), "grammar_lessons":len(grammar),
    "grammar_exercises":sum(len(g["exercises"]) for g in grammar), "model_prompts":len(models),
    "model_answers":sum(1 for v in models.values() for k in ("B1","B2") if v.get(k)),
    "dictation":len(drills["dictation"]), "shadowing":len(drills["shadowing"]),
    "dictionary_forms":len(idx), "curriculum_units":len(units)}
manifest["counts"].update(toeic_sets=len(toeic), toeic_questions=sum(len(x["items"]) for x in toeic))
# Additive lightweight metadata: clients can filter the catalog before fetching a set.
for f, item in zip(manifest["banks"]["toeic"], toeic):
    f.update(id=item["id"], part=item["part"], level=item["level"], title=item["title"],
             count=len(item["items"]), split=item["split"], version=item["version"])
manifest["vocab_by_level"] = dict(sorted(Counter(c["lvl"] for c in cards).items()))
manifest["content_revision"] = hashlib.sha256(json.dumps(manifest["banks"], sort_keys=True).encode()).hexdigest()
# Keep v1 keys; revision is additive. Clean stale builder outputs, not unrelated assets.
allowed = {rel for bank in files.values() for rel,_ in bank}
for directory in ("vocab","grammar","model","dictation","shadowing","dict","curriculum","toeic"):
    for p in (OUT / directory).glob("*.json"):
        if p.relative_to(OUT).as_posix() not in allowed: p.unlink()
(OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(manifest["counts"],ensure_ascii=False))
