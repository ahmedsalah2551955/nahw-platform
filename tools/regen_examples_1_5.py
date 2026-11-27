#!/usr/bin/env python3
"""يعيد توليد أمثلة الشرح للدروس 1-5 (كانت مكتوبة يدويًا) بأمثلة جديدة من المولّد،
بشرط أن تغطي الأمثلة الخمسة كل أدوار الإعراب التي كانت في الأمثلة القديمة (حتى تبقى متصلة بموضوع الدرس)،
بلا كلمات مكررة بين الأمثلة الخمسة، وبلا تكرار للأمثلة القديمة. لا يمسّ الشرح ولا الجدول ولا التذكير."""
import json, random, sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_content as G
import content_lib as C

data = json.loads(C.LESSONS_FILE.read_text(encoding="utf-8"))
old_all = {C.normalized_text(e["sentence"]) for l in data["lessons"] for e in l.get("examples", [])}
rng = random.Random(5151)
for lesson in data["lessons"]:
    lid = lesson["id"]
    if lid > 5:
        continue
    norm = lambda r: r.replace("ٍ", "")
    need = {norm(p["role"]) for e in lesson["examples"] for p in e["parsing"]}
    for strict in (True, False):
        pats = G.focus_patterns(lid)
        cands, seen = [], set()
        for _ in range(4000):
            b = G.instantiate(rng.choice(pats), rng)
            if not b: continue
            key = C.normalized_text(b["text"])
            if key in old_all or key in seen: continue
            toks = b["tokens"]
            bad = False
            for x, y in zip(toks, toks[1:]):
                if x["role"] == "مبتدأ" and y["role"] == "فعل مضارع":
                    fem = x["word"].rstrip("ًٌٍُ").endswith("ة")
                    if (fem and y["word"][0] == "ي") or (not fem and y["word"][0] == "ت"):
                        bad = True
            if any(t["role"] == "مبتدأ مؤخر" and t["word"].startswith("ال") for t in toks): bad = True
            if bad: continue
            if strict and any(norm(t["role"]) not in need for t in b["tokens"]): continue
            seen.add(key); cands.append(b)
        best, best_score = None, (-1, 0)
        for _ in range(4000):
            pick, words = [], set()
            for b in rng.sample(cands, len(cands)):
                ws = {t["word"] for t in b["tokens"]}
                if ws & words: continue
                pick.append(b); words |= ws
                if len(pick) == C.EXAMPLES_PER_LESSON: break
            if len(pick) < C.EXAMPLES_PER_LESSON: continue
            roles = {norm(t["role"]) for b in pick for t in b["tokens"]}
            score = (len(need & roles), -len(roles - need))
            if score > best_score:
                best, best_score = pick, score
            if len(need & roles) == len(need): break
        if best:
            break
    assert best, lid
    print(lid, "covered", best_score[0], "of", len(need), "old roles; missing:", sorted(need - {norm(t["role"]) for b in best for t in b["tokens"]}))
    lesson["examples"] = [{"sentence": b["text"], "parsing": [{"word": t["word"], "role": t["role"], "sign": t["sign"]} for t in b["tokens"]]} for b in best]
SPECIAL = {"مِنْ": "مِنَ", "عَنْ": "عَنِ"}
PAT = re.compile(r"(?<![\u0621-\u064A\u064B-\u0652])([\u0621-\u064A\u064B-\u0652]+ْ)(\s+)(?=ا[\u064B-\u0652]?ل)")
def fw(w): return SPECIAL.get(w, w[:-1] + "ِ")
def fixs(t): return PAT.sub(lambda m: fw(m.group(1)) + m.group(2), t)
for l in data["lessons"]:
    if l["id"] > 5: continue
    for e in l["examples"]:
        toks = e["sentence"].split()
        for a_, b_ in zip(toks, toks[1:]):
            if PAT.fullmatch(a_ + " ") is None and re.fullmatch(r"[\u0621-\u064A\u064B-\u0652]+ْ", a_) and re.match(r"ا[\u064B-\u0652]?ل", b_):
                for pr in e["parsing"]:
                    if pr["word"] == a_: pr["word"] = fw(a_)
        e["sentence"] = fixs(e["sentence"])
C.LESSONS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("ok")
