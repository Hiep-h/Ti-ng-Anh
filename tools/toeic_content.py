"""Schema v1 for original TOEIC-style public practice (not official or scored).
No external dependency. This validates structure and evidence, not linguistic quality.
"""
import re

def validate_set(s):
    errors = []
    def need(condition, message):
        if not condition:
            errors.append(message)
    def nonempty(x):
        return isinstance(x, str) and bool(x.strip())
    if not isinstance(s, dict):
        return ["set must be an object"]
    sid = s.get("id", "")
    part = s.get("part")
    need(type(part) is int and part in (2,3,4,5,6,7), "part must be 2–7")
    need(isinstance(sid,str) and bool(re.fullmatch(r"toeic-p[2-7]-[a-z0-9-]+",sid)) and
         sid.startswith(f"toeic-p{part}-"), "invalid set ID or part")
    need(type(s.get("version")) is int and s["version"] >= 1, "version must be a positive integer")
    need(s.get("split") == "practice", "only practice may be public")
    need(s.get("level") in ("B1","B2"), "level must be B1 or B2 (estimated)")
    need(nonempty(s.get("title")), "missing title")
    need(s.get("skill") == ("listening" if part in (2,3,4) else "reading"), "skill/part mismatch")
    need(s.get("audio_mode") == ("tts" if part in (2,3,4) else None), "audio_mode/part mismatch")
    qs = s.get("items")
    if not isinstance(qs, list) or not qs:
        return errors + ["missing items"]
    limits = {2:(1,20),3:(3,3),4:(3,3),5:(1,30),6:(4,4),7:(2,5)}
    if type(part) is int and part in limits:
        lo, hi = limits[part]; need(lo <= len(qs) <= hi, "question count does not fit practice part")
    sources = s.get("sources", [])
    if not isinstance(sources,list):
        return errors + ["sources must be list"]
    if part in (2,5):
        need(not sources, "unexpected shared source")
    elif part in (3,4,6,7):
        need(bool(sources), "shared source missing")
        if part in (3,4,6):
            need(len(sources)==1, "one shared source required")
        if part==7:
            need(1 <= len(sources) <= 3, "Part 7 requires 1–3 documents")
    content = {}
    for src in sources:
        if not isinstance(src,dict):
            errors.append("invalid source"); continue
        docid = src.get("id")
        if not nonempty(docid) or docid in content:
            errors.append("missing/duplicate source ID"); continue
        need(nonempty(src.get("title")), "source title missing")
        if part in (3,4):
            turns = src.get("turns")
            if not isinstance(turns,list) or not turns:
                errors.append("missing TTS turns"); continue
            body=[]
            for t in turns:
                if not isinstance(t,dict) or not nonempty(t.get("speaker")) or not nonempty(t.get("text")):
                    errors.append("invalid turn"); continue
                body.append(t["text"])
            n = len(" ".join(body).split())
            need(40<=n<=180, "TTS script word count outside 40–180")
            if part==3:
                need(len({t["speaker"] for t in turns if isinstance(t,dict) and nonempty(t.get("speaker"))})>=2, "conversation needs two speakers")
            if part==4:
                need(len({t["speaker"] for t in turns if isinstance(t,dict) and nonempty(t.get("speaker"))})==1, "talk needs one speaker")
            content[docid] = " ".join(body)
        else:
            body=src.get("text")
            if not nonempty(body):
                errors.append("missing document text"); continue
            need(len(body.split()) <= 350, "document exceeds 350 words")
            content[docid]=body
    blanks = re.findall(r"\[(\d+)\]", " ".join(content.values())) if part==6 else []
    if part==6:
        need(sorted(blanks)==["1","2","3","4"], "Part 6 needs exactly four unique numbered blanks")
    ids=set(); prompts=set(); slots=set()
    for q in qs:
        if not isinstance(q,dict):
            errors.append("invalid item"); continue
        qid=q.get("id")
        need(nonempty(qid) and qid.startswith(str(sid)+"-") and qid not in ids, "missing/duplicate item ID")
        if nonempty(qid): ids.add(qid)
        prompt=q.get("q")
        need(nonempty(prompt) and prompt not in prompts, "missing/duplicate prompt")
        if nonempty(prompt): prompts.add(prompt)
        opts=q.get("options")
        valid_opts = isinstance(opts,list) and len(opts)==(3 if part==2 else 4) and all(nonempty(o) for o in opts)
        need(valid_opts and len({o.strip().casefold() for o in opts})==len(opts), "option count or duplication")
        ans=q.get("answer")
        need(type(ans) is int and valid_opts and 0<=ans<len(opts), "answer index invalid")
        need(nonempty(q.get("explain_vi")), "missing explanation")
        need(nonempty(q.get("tag")), "missing skill tag")
        if part==5 and nonempty(prompt):
            need(prompt.count("_____")==1, "Part 5 needs one blank")
        if part==6:
            slot=q.get("blank")
            need(type(slot) is int and 1<=slot<=4 and slot not in slots, "invalid or duplicate blank")
            if type(slot) is int: slots.add(slot)
        if part in (3,4,6,7):
            ev=q.get("evidence")
            if not isinstance(ev,list) or not ev:
                errors.append("evidence missing"); continue
            for e in ev:
                need(isinstance(e,dict) and nonempty(e.get("quote")) and
                     nonempty(e.get("source_id")) and e.get("source_id") in content and e["quote"] in content[e["source_id"]], "evidence not found verbatim")
    return errors
