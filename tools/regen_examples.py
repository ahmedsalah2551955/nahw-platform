#!/usr/bin/env python3
"""يعيد توليد أمثلة الشرح (examples) في content/lessons.json للدروس 6-53 فقط:
أنماط مختلفة في كل درس، بلا كلمات أو مداخل معجم مكررة بين الأمثلة الخمسة، وبلا تكرار للأمثلة القديمة.
لا يمسّ الشرح ولا الجدول ولا التذكير."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_content as G
import content_lib as C

data = json.loads(C.LESSONS_FILE.read_text(encoding="utf-8"))
old_all = {C.normalized_text(e["sentence"]) for l in data["lessons"] for e in l.get("examples", [])}
rng = random.Random(4242)
for lesson in data["lessons"]:
    lid = lesson["id"]
    if lid <= 5:
        continue
    pats = G.focus_patterns(lid)
    best = None
    for attempt in range(60):
        order = list(pats); rng.shuffle(order)
        ex, seen_pat, words, texts = [], set(), set(), set()
        for p in order * 6:
            if len(ex) == C.EXAMPLES_PER_LESSON: break
            if id(p) in seen_pat and len(seen_pat) < min(len(pats), 5): continue
            b = G.instantiate(p, rng)
            if not b: continue
            key = C.normalized_text(b["text"])
            ws = {t["word"] for t in b["tokens"]}
            if key in old_all or key in texts or (ws & words): continue
            ex.append({"sentence": b["text"], "parsing": [{"word": t["word"], "role": t["role"], "sign": t["sign"]} for t in b["tokens"]]})
            seen_pat.add(id(p)); words |= ws; texts.add(key)
        if len(ex) == C.EXAMPLES_PER_LESSON:
            best = ex; break
        if best is None or len(ex) > len(best): best = ex
    if best is None or len(best) < C.EXAMPLES_PER_LESSON:
        cands, texts = [], set()
        for _ in range(3000):
            b = G.instantiate(rng.choice(pats), rng)
            if not b: continue
            key = C.normalized_text(b["text"])
            if key in old_all or key in texts: continue
            texts.add(key); cands.append(b)
        best, used = [], set()
        while len(best) < 5 and cands:
            cands.sort(key=lambda b: len({t["word"] for t in b["tokens"]} & used))
            b = cands.pop(0)
            used |= {t["word"] for t in b["tokens"]}
            best.append({"sentence": b["text"], "parsing": [{"word": t["word"], "role": t["role"], "sign": t["sign"]} for t in b["tokens"]]})
        print("greedy", lid)
    assert len(best) == 5, lid
    lesson["examples"] = best
import re
SPECIAL = {"مِنْ": "مِنَ", "عَنْ": "عَنِ"}
PAT = re.compile(r"(?<![\u0621-\u064A\u064B-\u0652])([\u0621-\u064A\u064B-\u0652]+ْ)(\s+)(?=ا[\u064B-\u0652]?ل)")
def fw(w): return SPECIAL.get(w, w[:-1] + "ِ")
def fixs(t): return PAT.sub(lambda m: fw(m.group(1)) + m.group(2), t)
for l in data["lessons"]:
    if l["id"] <= 5: continue
    for e in l["examples"]:
        toks = e["sentence"].split()
        for a_, b_ in zip(toks, toks[1:]):
            if PAT.fullmatch(a_ + " ") is None and re.fullmatch(r"[\u0621-\u064A\u064B-\u0652]+ْ", a_) and re.match(r"ا[\u064B-\u0652]?ل", b_):
                for pr in e["parsing"]:
                    if pr["word"] == a_: pr["word"] = fw(a_)
        e["sentence"] = fixs(e["sentence"])
C.LESSONS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("ok")
