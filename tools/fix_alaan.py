#!/usr/bin/env python3
"""fix_alaan.py — يصحح أسئلة «الْآنَ»: كانت تسأل «بِمَ نُصبت» وإجابتها «الفتحة» بينما الشرح يقول إنه مبني على الفتح
في محل نصب. تُحوَّل إلى سؤال عن حكمه (مبني على الفتح في محل نصب)، ويُصحَّح شرح سؤال نوع الكلمة."""
import glob, json, random
SIGNQ = ("بِمَ نُصِبَتْ", "عَلَامَةَ نَصْبِ", "عَلَامَةُ نَصْبِ", "سَبَبُ نَصْبِ", "دَلَّ عَلَى نَصْبِ", "ظَهَرَتْ عَلَامَةُ نَصْبِ")
PROMPTS = ["«الْآنَ» ظَرْفُ زَمَانٍ. مَا حُكْمُهُ فِي الْجُمْلَةِ؟",
           "مَا الْحُكْمُ الصَّحِيحُ لِكَلِمَةِ «الْآنَ» هُنَا؟",
           "كَيْفَ نَصِفُ «الْآنَ» مِنْ حَيْثُ الْبِنَاءُ وَالْإِعْرَابُ؟",
           "اخْتَرِ الْعِبَارَةَ الصَّحِيحَةَ عَنْ «الْآنَ» فِي الْجُمْلَةِ."]
RIGHT = "مبني على الفتح في محل نصب"
WRONG = ["منصوب وعلامة نصبه الفتحة الظاهرة", "مجرور وعلامة جره الكسرة الظاهرة", "مرفوع وعلامة رفعه الضمة الظاهرة", "منصوب وعلامة نصبه الياء"]
EXPL = "«الْآنَ» مفعول فيه (ظرف زمان) مبني على الفتح في محل نصب، وليس منصوبًا بعلامة ظاهرة."
n = pos = 0
for f in sorted(glob.glob("content/passages/L*/level*.json")):
    d = json.load(open(f, encoding="utf-8")); ch = False
    for p in d["passages"]:
        for q in p["questions"]:
            if q["type"] == "mcq" and "«الْآنَ»" in q["prompt"] and any(k in q["prompt"] for k in SIGNQ):
                rng = random.Random(q["prompt"] + p["id"] + str(n))
                opts = [RIGHT] + rng.sample(WRONG, 2); rng.shuffle(opts)
                q["prompt"] = PROMPTS[n % len(PROMPTS)]; q["options"] = opts
                q["answer"] = opts.index(RIGHT); q["explain"] = EXPL; n += 1; ch = True
            elif q["type"] == "mcq" and q.get("explain", "").startswith("«الْآنَ» اسم؛"):
                q["explain"] = "«الْآنَ» اسم؛ لأنه ظرف زمان مبني يدخل عليه حرف الجر، مثل «مِنَ الْآنَ»."; pos += 1; ch = True
    if ch:
        open(f, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
print("rewritten", n, "pos-explain fixed", pos)
