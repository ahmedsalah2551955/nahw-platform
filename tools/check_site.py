#!/usr/bin/env python3
"""check_site.py — اختبارات تلقائية لما يراه الطالب فعلًا (ملفات data/*.js المولّدة).

    python3 tools/check_site.py            # يطبع المشاكل ويعيد 1 إن وُجد خطأ
    python3 tools/check_site.py --verbose  # يطبع التحذيرات كاملة

يفحص: وجود الملفات، سلامة كل سؤال (نص، اختيارات، الإجابة الصحيحة، الشرح)،
التكرار، أعداد الأسئلة لكل مستوى، واتفاق build-info.json وprecache.json مع الواقع.
لا يعدّل أي ملف، ولا يحتاج إنترنت.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
VERBOSE = "--verbose" in sys.argv
errors, warnings = [], []


def err(m): errors.append(m)
def warn(m): warnings.append(m)


def load_js(path):
    """يقرأ ملف data/*.js المولّد ويرجع الكائن بعد علامة = الأولى."""
    t = path.read_text(encoding="utf-8")
    m = re.search(r"^window\.NahwData\.[^=\n]+ = (?=[\[{]\s*$)", t, re.M)
    if not m:
        raise ValueError("لم أجد سطر التعيين")
    obj, _ = json.JSONDecoder().raw_decode(t[m.end():])
    return obj


def check_question(where, q, level):
    qid = q.get("id", "؟")
    w = f"{where} / {qid}"
    qt = q.get("type")
    if qt not in ("mcq", "tap", "fill", "transform", "parse", "correct"):
        err(f"{w}: نوع سؤال غير معروف ({qt})")
    if not str(q.get("prompt", "")).strip():
        err(f"{w}: السؤال بلا نص")
    if not str(q.get("explain", "")).strip():
        err(f"{w}: السؤال بلا شرح")
    if "answer" not in q:
        err(f"{w}: السؤال بلا إجابة")
        return
    opts = q.get("options")
    if qt in ("mcq", "fill", "transform", "parse", "correct"):
        if not isinstance(opts, list) or len(opts) < 2:
            err(f"{w}: اختيارات ناقصة")
            return
        if any(not str(o).strip() for o in opts):
            err(f"{w}: اختيار فارغ")
        if len(set(map(str, opts))) != len(opts):
            err(f"{w}: اختيارات مكررة")
        a = q["answer"]
        if not isinstance(a, int) or isinstance(a, bool) or not (0 <= a < len(opts)):
            err(f"{w}: رقم الإجابة الصحيحة ({a}) خارج الاختيارات")
    if qt == "tap" and not str(q["answer"]).strip():
        err(f"{w}: إجابة الضغط فارغة")


def main():
    lessons_file = DATA / "lessons.js"
    if not lessons_file.exists():
        err("data/lessons.js غير موجود")
        return
    lessons = load_js(lessons_file)
    ids = [l["id"] for l in lessons]
    if len(ids) != len(set(ids)):
        err("أرقام دروس مكررة في lessons.js")
    for l in lessons:
        if l.get("ready"):
            if not str(l.get("title", "")).strip():
                err(f"درس {l['id']}: بلا عنوان")
            if not l.get("explanation"):
                err(f"درس {l['id']}: بلا شرح")
    ready = [l["id"] for l in lessons if l.get("ready")]

    all_ids, total_q, total_p = {}, 0, 0
    for n in ready:
        f = DATA / f"L{n:02d}.js"
        if not f.exists():
            err(f"{f.name} غير موجود لدرس جاهز")
            continue
        try:
            d = load_js(f)
        except Exception as e:
            err(f"{f.name}: لا يمكن قراءته ({e})")
            continue
        if d.get("lesson") != n:
            err(f"{f.name}: رقم الدرس بداخله ({d.get('lesson')}) مختلف")
        for lv in map(str, range(1, 8)):
            ps = d.get("levels", {}).get(lv)
            if not ps:
                err(f"{f.name}: المستوى {lv} فارغ أو ناقص")
                continue
            if len(ps) != 10:
                warn(f"{f.name}: المستوى {lv} فيه {len(ps)} قطعة بدل 10")
            counts = set()
            for p in ps:
                total_p += 1
                pid = p.get("id", "؟")
                if pid in all_ids:
                    err(f"{pid}: رقم قطعة مكرر ({f.name} و{all_ids[pid]})")
                all_ids[pid] = f.name
                if not str(p.get("text", "")).strip():
                    err(f"{pid}: القطعة بلا نص")
                qs = p.get("questions") or []
                if not qs:
                    err(f"{pid}: القطعة بلا أسئلة")
                counts.add(len(qs))
                qids = [q.get("id") for q in qs]
                if len(qids) != len(set(qids)):
                    err(f"{pid}: أرقام أسئلة مكررة داخل القطعة")
                prompts = [q.get("prompt") for q in qs]
                if len(prompts) != len(set(prompts)):
                    warn(f"{pid}: نفس نص السؤال مكرر داخل القطعة")
                for q in qs:
                    total_q += 1
                    check_question(pid, q, lv)
            if len(counts) > 1:
                warn(f"{f.name}: المستوى {lv} عدد الأسئلة غير متساوٍ بين القطع {sorted(counts)}")
        # تكرار قطع بنفس النص داخل المستوى
        for lv, ps in d.get("levels", {}).items():
            texts = [p.get("text") for p in ps]
            if len(texts) != len(set(texts)):
                warn(f"{f.name}: المستوى {lv} فيه قطع بنص مكرر")

    # exams.js
    ex = DATA / "exams.js"
    if not ex.exists():
        err("data/exams.js غير موجود")
    else:
        try:
            e = load_js(ex)
            kinds = {k["kind"] for k in e.get("kinds", [])}
            for k in ("quick", "level", "lesson", "section", "mixed", "daily", "final", "mistakes"):
                if k not in kinds:
                    err(f"exams.js: نوع الاختبار '{k}' غير موجود")
        except Exception as ex_:
            err(f"exams.js: لا يمكن قراءته ({ex_})")

    # build-info و precache
    bi = DATA / "build-info.json"
    if bi.exists():
        b = json.loads(bi.read_text(encoding="utf-8"))
        if b.get("questions") != total_q:
            err(f"build-info: عدد الأسئلة {b.get('questions')} لا يطابق الفعلي {total_q} (أعد تشغيل build_data.py)")
        if b.get("passages") != total_p:
            err(f"build-info: عدد القطع {b.get('passages')} لا يطابق الفعلي {total_p} (أعد تشغيل build_data.py)")
        for rel in b.get("files", []):
            if not (ROOT / rel).exists():
                err(f"build-info: الملف {rel} غير موجود")
    else:
        err("data/build-info.json غير موجود")
    pc = DATA / "precache.json"
    if pc.exists():
        for rel in json.loads(pc.read_text(encoding="utf-8")).get("files", []):
            if not (ROOT / rel).exists():
                err(f"precache: الملف {rel} غير موجود")
    else:
        err("data/precache.json غير موجود")
    for need in ("index.html", "sw.js", "manifest.webmanifest"):
        if not (ROOT / need).exists():
            err(f"{need} غير موجود")

    print(f"فُحص: {len(ready)} درس · {total_p} قطعة · {total_q} سؤال")
    for m in errors:
        print("✘ خطأ:", m)
    shown = warnings if VERBOSE else warnings[:10]
    for m in shown:
        print("⚠ تحذير:", m)
    if len(warnings) > len(shown):
        print(f"⚠ و{len(warnings) - len(shown)} تحذيرات أخرى (استخدم --verbose)")
    if errors:
        print(f"\nالنتيجة: {len(errors)} خطأ ✘")
        return 1
    print("\nالنتيجة: كل الاختبارات نجحت ✔")
    return 0


if __name__ == "__main__":
    sys.exit(main())
