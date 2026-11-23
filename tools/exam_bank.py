#!/usr/bin/env python3
"""exam_bank.py — توليد بنك قوالب الاختبارات الثمانية من بنك الأسئلة.

    python3 tools/exam_bank.py                     توليد content/exams/exams.json
    python3 tools/exam_bank.py --check             التحقق من مطابقته للمولّد
    python3 tools/exam_bank.py --dry-run           عرض الخطة دون كتابة
    python3 tools/exam_bank.py --strict            فشل إن لم يكفِ بنك الأسئلة
    python3 tools/exam_bank.py --json              نتيجة للآلات

القوالب مشتقة من plan v2.md (البندان ٦.٣ و٩) ومن أقسام `content/lessons.json`،
وتغطيتها تُقاس على بنك الأسئلة الحقيقي. الصعوبة مشتقة من مستوى القطعة كما في
`js/exam-engine.js`: المستويان ١–٢ سهل، ٣–٤ متوسط، ٥–٧ صعب، والوزن ٣٠/٤٠/٣٠.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lib as C  # noqa: E402

TOP_NOTE = (
    "قوالب الاختبارات الثمانية — مولّدة آليًا بواسطة tools/exam_bank.py من بنك الأسئلة. "
    "المعايير في plan v2.md البندان ٦.٣ و٩، وlessons الفارغة تعني اختيار الدروس وقت التشغيل."
)
SECTION_LEVELS = (3, 4, 5, 6, 7)
MIXED_DEFAULT_QUESTIONS = 10
FINAL_MAX_LESSONS = 20
KIND_ORDER = ("quick", "level", "lesson")
TAIL_ORDER = ("mixed", "final", "mistakes", "daily")

KIND_NOTES = {
    "quick": "خمسة أسئلة من درس واحد بلا مؤقت، لا تفتح مستوى ولا تُسجَّل في سجل النتائج.",
    "level": "عشرة أسئلة من مستوى واحد بعد إتمام تدريبه؛ النجاح ٧٠٪ يفتح المستوى التالي.",
    "lesson": "عشرون سؤالًا من مستويات الدرس السبعة بعد اجتياز ثلاثة مستويات؛ النجاح يمنح التاج.",
    "section": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪.",
    "mixed": "الطالب يختار الدروس والمستوى والعدد والمؤقت؛ النجاح ٦٠٪.",
    "final": "٤٠ سؤالًا في ٦٠ دقيقة من الدروس المتقنة بعد ٢٠ درسًا، مع شهادة داخلية.",
    "mistakes": "كل الأخطاء المحفوظة بلا مؤقت، ويُزال الخطأ عند الإصابة.",
    "daily": "سبعة أسئلة في خمس دقائق؛ النجاح ٥٠٪ مع نقاط وسلسلة يومية.",
}


# ---------------------------------------------------------------------------
# بناء القوالب
# ---------------------------------------------------------------------------


def kind_template(kind: str) -> dict:
    """قالب نوع واحد من الأنواع الثمانية بقيمه من مخطط الخطة."""
    spec = C.EXAM_KINDS[kind]
    if kind == "mixed":
        questions = MIXED_DEFAULT_QUESTIONS
    else:
        questions = min(spec["questions"]) if spec["questions"] else 0
    template = {
        "id": f"exam-{kind}",
        "kind": kind,
        "scope": spec["scope"],
        "title": spec["label"],
        "note": KIND_NOTES[kind],
        "lessons": [],
        "levels": list(C.LEVELS),
        "questions": questions,
        "minutes": min(spec["minutes"]),
        "passPercent": spec["passPercent"],
        "weights": dict(C.EXAM_DEFAULT_WEIGHTS),
        "feedback": False,
        "minPerLesson": 1 if kind == "mistakes" else C.EXAM_MIN_PER_LESSON,
    }
    if kind == "final":
        template["maxLessons"] = FINAL_MAX_LESSONS
    return template


def section_template(section: dict) -> dict:
    """قالب اختبار قسم: دروس القسم صريحة، ومستوياته من ٣ إلى ٧."""
    return {
        "id": f"exam-section-{section['id']}",
        "kind": "section",
        "scope": "lessons",
        "title": f"اختبار {section['name']}",
        "note": f"{KIND_NOTES['section']} القسم: {section['name']}.",
        "lessons": list(range(section["from"], section["to"] + 1)),
        "levels": list(SECTION_LEVELS),
        "questions": min(C.EXAM_KINDS["section"]["questions"]),
        "minutes": min(C.EXAM_KINDS["section"]["minutes"]),
        "passPercent": C.EXAM_KINDS["section"]["passPercent"],
        "weights": dict(C.EXAM_DEFAULT_WEIGHTS),
        "feedback": False,
        "minPerLesson": C.EXAM_MIN_PER_LESSON,
    }


def canonical_templates() -> list[dict]:
    """قوالب البنك بترتيب ثابت: الأنواع العامة، ثم الأقسام التسعة، ثم الباقي."""
    templates = [kind_template(kind) for kind in KIND_ORDER]
    templates.extend(section_template(section) for section in C.SECTIONS)
    templates.extend(kind_template(kind) for kind in TAIL_ORDER)
    return templates


# ---------------------------------------------------------------------------
# قياس بنك الأسئلة
# ---------------------------------------------------------------------------


def distribute(count: int, weights: dict) -> dict:
    """توزيع العدد على الصعوبات بالأوزان مع أكبر البواقي — مطابق لـexam-engine.js."""
    out = {difficulty: 0 for difficulty in C.EXAM_WEIGHTS}
    total = sum(weights.get(key, 0) for key in C.EXAM_WEIGHTS)
    if count <= 0 or total <= 0:
        return out

    used = 0
    remainders = []
    for index, difficulty in enumerate(C.EXAM_WEIGHTS):
        exact = (count * weights.get(difficulty, 0)) / total
        base = int(exact)
        out[difficulty] = base
        used += base
        remainders.append((difficulty, exact - base, index))
    remainders.sort(key=lambda item: (-item[1], item[2]))

    index = 0
    while used < count:
        out[remainders[index % len(remainders)][0]] += 1
        used += 1
        index += 1
    return out


def pool_stats(bundles: dict, lesson_ids: list[int], levels: list[int]) -> dict:
    """كل سؤال صالح في الدروس والمستويات المطلوبة، موزّعًا على الصعوبة والدرس."""
    stats = {
        "passages": 0,
        "questions": 0,
        "byDifficulty": {difficulty: 0 for difficulty in C.EXAM_WEIGHTS},
        "byLesson": {},
    }
    if not lesson_ids:
        return stats

    for lesson_id in lesson_ids:
        lesson_levels = bundles.get(lesson_id) or {}
        bucket = {"passages": 0, "questions": 0}
        for level in levels:
            for passage in lesson_levels.get(level) or []:
                if not isinstance(passage, dict):
                    continue
                questions = [
                    question
                    for question in passage.get("questions") or []
                    if isinstance(question, dict) and question.get("type") in C.QUESTION_TYPES
                ]
                if not questions:
                    continue
                bucket["passages"] += 1
                bucket["questions"] += len(questions)
                stats["passages"] += 1
                stats["questions"] += len(questions)
                stats["byDifficulty"][C.difficulty_of_level(level)] += len(questions)
        stats["byLesson"][lesson_id] = bucket
    return stats


def ready_lesson_ids(lessons: list) -> list[int]:
    return sorted(
        lesson["id"]
        for lesson in lessons
        if isinstance(lesson, dict)
        and isinstance(lesson.get("id"), int)
        and lesson.get("ready") is True
    )


def assess(template: dict, bundles: dict, ready_ids: list[int]) -> dict:
    """مدى قدرة بنك الأسئلة على تغطية قالب: العدد والتوازن والحد الأدنى لكل درس."""
    fixed = template.get("scope") == "lessons"
    lesson_ids = template["lessons"] if fixed else ready_ids
    levels = template["levels"]
    stats = pool_stats(bundles, lesson_ids, levels)
    questions = template["questions"]
    targets = distribute(questions, template["weights"])
    floor = template.get("minPerLesson", C.EXAM_MIN_PER_LESSON)

    below_floor = [
        lesson_id
        for lesson_id in lesson_ids
        if (stats["byLesson"].get(lesson_id) or {}).get("questions", 0) < floor
    ]
    single_lesson = template["kind"] in ("quick", "level", "lesson")
    if not fixed and single_lesson:
        available = min(
            (stats["byLesson"].get(lesson_id) or {}).get("questions", 0)
            for lesson_id in lesson_ids
        ) if lesson_ids else 0
        available_label = "أقل درس"
    else:
        available = stats["questions"]
        available_label = "في الدروس المتاحة"
    return {
        "id": template["id"],
        "kind": template["kind"],
        "title": template["title"],
        "scope": template["scope"],
        "fixed": fixed,
        "lessons": len(lesson_ids),
        "levels": list(levels),
        "questions": questions,
        "available": stats["questions"],
        "bindingAvailable": available,
        "availableLabel": available_label,
        "passages": stats["passages"],
        "byDifficulty": stats["byDifficulty"],
        "targets": targets,
        "shortfall": max(0, questions - available),
        "difficultyShortfall": {
            difficulty: max(0, targets[difficulty] - stats["byDifficulty"][difficulty])
            for difficulty in C.EXAM_WEIGHTS
        },
        "belowFloor": below_floor,
        "minPerLesson": floor,
        "feasible": available >= questions,
    }


# ---------------------------------------------------------------------------
# التوليد والكتابة
# ---------------------------------------------------------------------------


def existing_templates() -> list:
    if not C.EXAMS_FILE.exists():
        return []
    data, problem = C.read_json(C.EXAMS_FILE)
    if problem or not isinstance(data, dict):
        return []
    templates = data.get("templates")
    return templates if isinstance(templates, list) else []


def build_payload(templates: list[dict], keep_extra: bool = False) -> tuple[dict, list[dict]]:
    """يبني كائن exams.json؛ يعيد (الكائن، القوالب المحفوظة من خارج المولّد)."""
    canonical_ids = {template["id"] for template in templates}
    extras: list[dict] = []
    if keep_extra:
        for template in existing_templates():
            if not isinstance(template, dict):
                continue
            template_id = template.get("id")
            if isinstance(template_id, str) and template_id not in canonical_ids:
                extras.append(template)
                canonical_ids.add(template_id)
    payload = {
        "schema": C.SCHEMA_EXAMS,
        "version": 2,
        "note": TOP_NOTE,
        "templates": list(templates) + extras,
    }
    return payload, extras


def render(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def compare(existing_text: str, rendered: str) -> tuple[bool, list[str]]:
    """مقارنة نصية مع بيان القوالب المختلفة بالمعرّف."""
    if existing_text == rendered:
        return True, []
    try:
        current = json.loads(existing_text)
    except json.JSONDecodeError:
        return False, ["الملف الحالي ليس JSON صالحًا"]
    payload = json.loads(rendered)
    current_by_id = {
        item.get("id"): item
        for item in current.get("templates", [])
        if isinstance(item, dict)
    }
    expected_by_id = {
        item.get("id"): item
        for item in payload.get("templates", [])
        if isinstance(item, dict)
    }
    details: list[str] = []
    for template_id in expected_by_id:
        if template_id not in current_by_id:
            details.append(f"قالب ناقص: {template_id}")
        elif current_by_id[template_id] != expected_by_id[template_id]:
            details.append(f"قالب مختلف: {template_id}")
    for template_id in current_by_id:
        if template_id not in expected_by_id:
            details.append(f"قالب زائد: {template_id}")
    if not details:
        details.append("الفرق في التنسيق أو الترويسة فقط")
    return False, details


def kind_count(templates: list[dict]) -> str:
    kinds = sorted({template.get("kind") for template in templates if isinstance(template, dict)})
    return C.ar(len(kinds))


def print_assessments(assessments: list[dict], bundles: dict, lessons: list) -> None:
    ready_ids = ready_lesson_ids(lessons)
    global_stats = pool_stats(bundles, ready_ids, list(C.LEVELS))
    print("بنك قوالب الاختبارات")
    print("=" * 46)
    print(
        f"القوالب: {C.ar(len(assessments))} · الأنواع: {kind_count([{'kind': item['kind']} for item in assessments])} · "
        f"الأقسام: {C.ar(len(C.SECTIONS))}"
    )
    print(
        f"بنك الأسئلة: {C.ar(global_stats['questions'])} سؤالًا في "
        f"{C.ar(len(ready_ids))} دروس جاهزة · "
        f"سهل {C.ar(global_stats['byDifficulty']['easy'])} · "
        f"متوسط {C.ar(global_stats['byDifficulty']['medium'])} · "
        f"صعب {C.ar(global_stats['byDifficulty']['hard'])}"
    )
    print()

    for item in assessments:
        state = "كافٍ ✔" if item["feasible"] else f"ينقص {C.ar(item['shortfall'])} سؤالًا ✖"
        scope = "دروس ثابتة" if item["fixed"] else "وقت التشغيل"
        targets = " · ".join(
            f"{C.EXAM_DIFFICULTY_LABELS[difficulty]} {C.ar(item['targets'][difficulty])}"
            for difficulty in C.EXAM_WEIGHTS
        )
        print(
            f"• {item['id']} — {item['title']}: {C.ar(item['questions'])} سؤالًا، "
            f"{scope} ({C.ar(item['lessons'])} درسًا)، {item['availableLabel']} "
            f"{C.ar(item['bindingAvailable'])}، "
            f"الهدف {targets} — {state}"
        )
        if item["belowFloor"]:
            names = "، ".join(f"L{lesson_id:02d}" for lesson_id in item["belowFloor"])
            print(
                f"    حد أدنى {C.ar(item['minPerLesson'])} لكل درس غير متحقق في: {names}"
            )
        missing_difficulty = [
            difficulty
            for difficulty in C.EXAM_WEIGHTS
            if item["difficultyShortfall"][difficulty] > 0
        ]
        if missing_difficulty and item["available"]:
            details = " · ".join(
                f"{C.EXAM_DIFFICULTY_LABELS[difficulty]} "
                f"{C.ar(item['difficultyShortfall'][difficulty])}"
                for difficulty in missing_difficulty
            )
            print(f"    نقص في الصعوبة يُسدّ من بقية البنك: {details}")
    print()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="exam_bank.py",
        description="توليد قوالب الاختبارات الثمانية من بنك الأسئلة وفحص تغطيتها.",
    )
    parser.add_argument("--check", action="store_true", help="التحقق دون كتابة")
    parser.add_argument("--dry-run", action="store_true", help="عرض الخطة دون كتابة")
    parser.add_argument(
        "--strict", action="store_true", help="فشل إذا لم يكفِ بنك الأسئلة لقالب بدروس ثابتة"
    )
    parser.add_argument(
        "--keep-extra",
        action="store_true",
        help="الإبقاء على قوالب خارج المولّد (بمعرّفات غير معروفة) بدل حذفها",
    )
    parser.add_argument("--quiet", action="store_true", help="إخفاء تفصيل القوالب")
    parser.add_argument("--json", action="store_true", help="إخراج النتيجة بصيغة JSON")
    args = parser.parse_args(argv)

    lessons = C.load_lessons(C.Report())
    bundles = C.load_passage_bundles()
    ready_ids = ready_lesson_ids(lessons)
    templates = canonical_templates()
    payload, extras = build_payload(templates, keep_extra=args.keep_extra)
    assessments = [assess(template, bundles, ready_ids) for template in templates]
    rendered = render(payload)

    existing_text = C.EXAMS_FILE.read_text(encoding="utf-8") if C.EXAMS_FILE.exists() else ""
    matches, differences = compare(existing_text, rendered)
    ok = matches and not (
        args.strict
        and any(item["fixed"] and not item["feasible"] for item in assessments)
    )

    if args.json:
        result = {
            "ok": ok,
            "file": C.rel(C.EXAMS_FILE),
            "matches": matches,
            "differences": differences,
            "extras": [template.get("id") for template in extras],
            "templates": assessments,
            "readyLessons": ready_ids,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if ok else 1

    if not args.quiet:
        print_assessments(assessments, bundles, lessons)

    if extras:
        print(
            "قوالب خارج المولّد محفوظة: "
            + "، ".join(str(template.get("id")) for template in extras)
        )
    elif not args.keep_extra and existing_templates():
        known = {template["id"] for template in templates}
        dropped = [
            str(template.get("id"))
            for template in existing_templates()
            if isinstance(template, dict) and template.get("id") not in known
        ]
        if dropped:
            print("قوالب خارج المولّد ستُحذف: " + "، ".join(dropped))

    if args.check:
        if matches:
            print(f"{C.rel(C.EXAMS_FILE)} مطابق للمولّد ✔")
            return 0 if ok else 1
        print(f"{C.rel(C.EXAMS_FILE)} غير مطابق للمولّد:")
        for detail in differences:
            print(f"• {detail}")
        print("أعد التوليد بالأمر: python3 tools/exam_bank.py")
        return 1

    if args.strict:
        broken = [item for item in assessments if item["fixed"] and not item["feasible"]]
        if broken:
            print("\nتوقف التوليد: بنك الأسئلة لا يكفي القوالب الثابتة التالية:")
            for item in broken:
                print(
                    f"• {item['id']}: المطلوب {C.ar(item['questions'])}، "
                    f"المتاح {C.ar(item['available'])}"
                )
            return 1

    if args.dry_run:
        print(f"تجربة دون كتابة: {C.rel(C.EXAMS_FILE)} سيحمل {C.ar(len(payload['templates']))} قالبًا.")
        return 0

    C.EXAMS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if matches:
        print(f"{C.rel(C.EXAMS_FILE)} دون تغيير ✔")
        return 0
    temporary = C.EXAMS_FILE.with_name(C.EXAMS_FILE.name + ".tmp")
    temporary.write_text(rendered, encoding="utf-8")
    temporary.replace(C.EXAMS_FILE)
    print(
        f"كُتب {C.rel(C.EXAMS_FILE)}: {C.ar(len(payload['templates']))} قالبًا "
        f"تغطي {C.ar(len({item['kind'] for item in assessments}))} أنواع."
    )
    print("الخطوة التالية: python3 tools/build_data.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
