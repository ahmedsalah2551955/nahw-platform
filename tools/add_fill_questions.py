#!/usr/bin/env python3
"""add_fill_questions.py — يرفع عدد أسئلة «أكمل الفراغ» في الدروس القليلة منها (أقل من 30 من 260)
باستبدال قطع بلا أي سؤال إكمال بقطع جديدة (نفس المعرّف والمستوى) فيها إكمال، دون تكرار أسئلة.
    python3 tools/add_fill_questions.py --target 40"""
import argparse, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_content as G
import content_lib as C

def sig(q):
    a = q["options"][q["answer"]] if q.get("options") and isinstance(q["answer"], int) else q["answer"]
    return (q["type"], q["prompt"], frozenset(q.get("options") or []), str(a))
def nfill(p): return sum(q["type"] == "fill" for q in p["questions"])

ap = argparse.ArgumentParser(); ap.add_argument("--target", type=int, default=40); ap.add_argument("--below", type=int, default=30); ap.add_argument("--lessons", default="1-30")
a = ap.parse_args()
existing = G.read_existing_texts()
total = 0
for lesson in sorted(G.parse_ranges(a.lessons)):
    files = {lv: C.PASSAGES_DIR / f"L{lesson:02d}" / f"level{lv}.json" for lv in C.LEVELS}
    data = {lv: json.loads(f.read_text(encoding="utf-8")) for lv, f in files.items()}
    count = sum(nfill(p) for d in data.values() for p in d["passages"])
    if count >= a.below:
        continue
    G.ALT_LESSONS.add(lesson)
    seen = {sig(q) for d in data.values() for p in d["passages"] for q in p["questions"]}
    start = count
    order = [(lv, i) for lv in (4, 5, 6, 7, 3, 2) for i in range(len(data[lv]["passages"]))]
    for lv, idx in order:
        if count >= a.target:
            break
        p = data[lv]["passages"][idx]
        if nfill(p):
            continue
        rng = random.Random(920000 + lesson * 1000 + lv * 50 + idx)
        need = 2 if lv >= 5 else 1
        mine = {sig(q) for q in p["questions"]}
        new = None
        for attempt in range(300):
            try:
                sentences = G.assemble(lesson, lv, rng)
            except SystemExit:
                break
            if sentences is None: continue
            error = None
            if lv in (5, 7):
                error = G._error_passage(sentences, lesson, rng)
                if error is None: continue
            text = G._sentence_text(sentences)
            key = C.normalized_text(text)
            if key in existing: continue
            qs = G.build_questions(lesson, lv, sentences, error, rng)
            if len(qs) != G.QUESTION_COUNTS[lv]: continue
            if any(n not in {q["type"] for q in qs} for n in C.LEVEL_REQUIRED_TYPES.get(lv, ())): continue
            if sum(q["type"] == "fill" for q in qs) < need: continue
            sg = [sig(q) for q in qs]
            if len(set(sg)) != len(sg) or any(s in (seen - mine) for s in sg): continue
            for i, q in enumerate(qs, 1): q["id"] = f"q{i}"
            existing.add(key); seen = (seen - mine) | set(sg)
            new = dict(p); new["text"] = text; new["questions"] = qs
            break
        if new is None: continue
        data[lv]["passages"][idx] = new
        count += nfill(new)
    G.ALT_LESSONS.discard(lesson)
    for lv, f in files.items():
        f.write_text(json.dumps(data[lv], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    total += count - start
    print(f"L{lesson:02d}: fill {start} -> {count}")
print("added", total)
