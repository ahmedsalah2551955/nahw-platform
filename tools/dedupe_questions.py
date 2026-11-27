#!/usr/bin/env python3
"""dedupe_questions.py — يستبدل القطع التي فيها سؤال مطابق تمامًا (النص+الاختيارات+الإجابة)
لسؤال في قطعة سابقة من نفس الدرس، بقطعة جديدة من المولّد بنفس المعرّف والمستوى.
    python3 tools/dedupe_questions.py --lessons 1-30
لا يمسّ القطع غير المكررة."""
import argparse, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_content as G
import content_lib as C

def sig(q):
    a = q["options"][q["answer"]] if q.get("options") and isinstance(q["answer"], int) else q["answer"]
    return (q["type"], q["prompt"], frozenset(q.get("options") or []), str(a))

ap = argparse.ArgumentParser(); ap.add_argument("--lessons", default="1-30"); ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
lessons = sorted(G.parse_ranges(a.lessons))
existing = G.read_existing_texts()
replaced = failed = 0
for lesson in lessons:
    files = {lv: C.PASSAGES_DIR / f"L{lesson:02d}" / f"level{lv}.json" for lv in C.LEVELS}
    data = {lv: json.loads(f.read_text(encoding="utf-8")) for lv, f in files.items() if f.exists()}
    seen, bad = set(), []
    for lv in sorted(data):
        for idx, p in enumerate(data[lv]["passages"]):
            sigs = [sig(q) for q in p["questions"]]
            if any(s in seen for s in sigs):
                bad.append((lv, idx))
            else:
                seen.update(sigs)
    for lv, idx in bad:
        p = data[lv]["passages"][idx]
        rng = random.Random(910000 + lesson * 1000 + lv * 50 + idx)
        new = None
        for attempt in range(3000):
            try:
                sentences = G.assemble(lesson, lv, rng)
            except SystemExit:
                break
            if sentences is None:
                continue
            error = None
            if lv in (5, 7):
                error = G._error_passage(sentences, lesson, rng)
                if error is None:
                    continue
            text = G._sentence_text(sentences)
            key = C.normalized_text(text)
            if key in existing:
                continue
            qs = G.build_questions(lesson, lv, sentences, error, rng)
            if len(qs) != G.QUESTION_COUNTS[lv]:
                continue
            if any(n not in {q["type"] for q in qs} for n in C.LEVEL_REQUIRED_TYPES.get(lv, ())):
                continue
            sg = [sig(q) for q in qs]
            if len(set(sg)) != len(sg) or any(s in seen for s in sg):
                continue
            for i, q in enumerate(qs, 1):
                q["id"] = f"q{i}"
            existing.add(key); seen.update(sg)
            new = dict(p); new["text"] = text; new["questions"] = qs
            break
        if new is None:
            failed += 1; print("FAILED", lesson, lv, p["id"]); continue
        data[lv]["passages"][idx] = new; replaced += 1
    if not a.dry_run and bad:
        for lv, f in files.items():
            if lv in data:
                f.write_text(json.dumps(data[lv], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"L{lesson:02d}: replaced {len([b for b in bad])}")
print("replaced", replaced, "failed", failed)
