#!/usr/bin/env python3
"""يصحّح التقاء الساكنين قبل «ال» في كل نصوص القطع (تَحْضُرْ الطالب → تَحْضُرِ الطالب)."""
import glob, json, re, sys
SPECIAL = {"مِنْ": "مِنَ", "عَنْ": "عَنِ", "بَعْضُهُمْ": "بَعْضُهُمُ"}
AL = r"(?=ا[\u064B-\u0652]?ل)"
PAT = re.compile(r"(?<![\u0621-\u064A\u064B-\u0652])([\u0621-\u064A\u064B-\u0652]+ْ)(\s+)" + AL)
def fix_word(w):
    if w in SPECIAL: return SPECIAL[w]
    return w[:-1] + "ِ"
def fix(s):
    return PAT.sub(lambda m: fix_word(m.group(1)) + m.group(2), s)
BLANK = re.compile(r"([\u0621-\u064A\u064B-\u0652]+ْ)(\s+)(?=___)")
def fix_passage(p):
    text = p["text"]
    mapping = {}
    for w in re.findall(r"[\u0621-\u064A\u064B-\u0652]+", text):
        pass
    toks = text.split()
    for a, b in zip(toks, toks[1:]):
        if PAT.fullmatch(a + " ") is None and re.fullmatch(r"[\u0621-\u064A\u064B-\u0652]+ْ", a) and re.match(r"ا[\u064B-\u0652]?ل", b):
            mapping[a] = fix_word(a)
    def sub_words(s):
        for old, new in mapping.items():
            s = re.sub("(?<![\u0621-\u064A\u064B-\u0652])" + re.escape(old) + "(?![\u0621-\u064A\u064B-\u0652])", new, s)
        return s
    p["text"] = fix(text)
    for q in p.get("questions", []):
        if q.get("type") == "tap" and isinstance(q.get("answer"), str):
            q["answer"] = sub_words(q["answer"])
        if isinstance(q.get("wrong"), str):
            q["wrong"] = sub_words(q["wrong"])
        for k in ("prompt", "explain"):
            if isinstance(q.get(k), str):
                q[k] = re.sub("«([^»]+)»", lambda m: "«" + sub_words(m.group(1)) + "»", fix(q[k]))
        if q.get("type") == "fill" and isinstance(q.get("options"), list) and all(re.match(r"ا[\u064B-\u0652]?ل", o) for o in q["options"]):
            q["prompt"] = BLANK.sub(lambda m: fix_word(m.group(1)) + m.group(2), q["prompt"])
        if isinstance(q.get("options"), list):
            q["options"] = [fix(o) if isinstance(o, str) else o for o in q["options"]]
    return p
def walk(o):
    d = json.loads(json.dumps(o))
    d["passages"] = [fix_passage(p) for p in d["passages"]]
    return d
n = 0
for f in sorted(glob.glob("content/passages/L*/level*.json")):
    d = json.load(open(f)); e = walk(d)
    if e != d:
        n += 1
        json.dump(e, open(f, "w"), ensure_ascii=False, indent=1); open(f, "a").write("\n")
print("files changed:", n)
