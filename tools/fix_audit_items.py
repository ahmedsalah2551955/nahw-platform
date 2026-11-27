#!/usr/bin/env python3
"""fix_audit_items.py — يستبدل القطع التي فيها (1) مبتدأ مؤنث مع فعل مضارع مذكر، أو (2) اسم بعد حرف جر بلا كسرة
خارج الكلمة الخاطئة المقصودة، بقطع جديدة بنفس المعرّف والمستوى، دون تكرار أسئلة."""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_content as G
import content_lib as C
D = "\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652"
W = re.compile(r"[\u0621-\u064A" + D + r"]+")
def strip(w): return re.sub("[" + D + "]", "", w)
def sig(q):
    a = q["options"][q["answer"]] if q.get("options") and isinstance(q["answer"], int) else q["answer"]
    return (q["type"], q["prompt"], frozenset(q.get("options") or []), str(a))
def bad(p):
    if p["level"] == 5 and p["lesson"] >= 31 and not any(q["type"] == "correct" for q in p["questions"]):
        return "lost-correction"
    wrongs = {q.get("wrong") for q in p["questions"] if q.get("wrong")}
    for sent in re.split(r"[.؟!]", p["text"]):
        ws = W.findall(sent)
        if len(ws) >= 2 and strip(ws[1])[:1] == "ي" and strip(ws[0]).startswith("ال") and strip(ws[0]).endswith("ة") and not strip(ws[0]).endswith("ات"):
            return "agreement"
        for a, b in zip(ws, ws[1:]):
            if a in ("فِي", "عَلَى", "إِلَى", "مِنَ", "مِنْ", "عَنْ", "عَنِ") and b not in wrongs:
                base = strip(b)
                if base.startswith("ال") and not re.search("[ىيا]$|ون$|ين$|ان$", base):
                    last = re.sub("[^" + D + "]", "", b[-2:]) if b[-1] in D else ""
                    if b[-1] in D and b[-1] not in "\u0650\u064D" and not re.search(r"(هُ|هَا|هِ)$", b):
                        return "preposition"
    return None
existing = G.read_existing_texts()
total = failed = 0
for lesson in range(1, 54):
    files = {lv: C.PASSAGES_DIR / f"L{lesson:02d}" / f"level{lv}.json" for lv in C.LEVELS}
    data = {lv: json.loads(f.read_text(encoding="utf-8")) for lv, f in files.items()}
    todo = [(lv, i) for lv in data for i, p in enumerate(data[lv]["passages"]) if bad(p)]
    if not todo: continue
    seen = {sig(q) for d in data.values() for p in d["passages"] for q in p["questions"]}
    for lv, idx in todo:
        p = data[lv]["passages"][idx]; mine = {sig(q) for q in p["questions"]}
        rng = random.Random(930000 + lesson * 1000 + lv * 50 + idx); new = None
        for _ in range(600):
            try: sentences = G.assemble(lesson, lv, rng)
            except SystemExit: break
            if sentences is None: continue
            error = None
            if lv in (5, 7):
                error = G._error_passage(sentences, lesson, rng)
                if error is None: continue
            text = G._sentence_text(sentences); key = C.normalized_text(text)
            if key in existing: continue
            qs = G.build_questions(lesson, lv, sentences, error, rng)
            if len(qs) != G.QUESTION_COUNTS[lv]: continue
            if any(n not in {q["type"] for q in qs} for n in C.LEVEL_REQUIRED_TYPES.get(lv, ())): continue
            sg = [sig(q) for q in qs]
            if len(set(sg)) != len(sg) or any(s in (seen - mine) for s in sg): continue
            cand = dict(p); cand["text"] = text; cand["questions"] = qs
            if bad(cand): continue
            if lv == 5 and error is not None and not any(q["type"] == "correct" for q in qs): continue
            if lv == 5 and lesson >= 31 and not any(q["type"] == "correct" for q in qs): continue
            for i, q in enumerate(qs, 1): q["id"] = f"q{i}"
            existing.add(key); seen = (seen - mine) | set(sg); new = cand; break
        if new is None: failed += 1; print("FAILED", p["id"]); continue
        print("fixed", p["id"], bad(p)); data[lv]["passages"][idx] = new; total += 1
    for lv, f in files.items():
        f.write_text(json.dumps(data[lv], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("replaced", total, "failed", failed)
