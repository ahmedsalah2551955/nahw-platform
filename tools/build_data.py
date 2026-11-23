#!/usr/bin/env python3
"""build_data.py — توليد ملفات data/*.js من محتوى content/.

    python3 tools/build_data.py                 فحص ثم بناء
    python3 tools/build_data.py --check         التحقق أن data/ مطابقة للمحتوى
    python3 tools/build_data.py --strict        اعتبار التحذيرات أخطاءً
    python3 tools/build_data.py --require-passages

البناء يرفض أي محتوى ناقص. الملفات المولدة:
    data/lessons.js        قائمة الدروس ومحتواها وإحصاءاتها
    data/L01.js…L53.js     قطع كل درس جاهز
    data/exams.js          قوالب الاختبارات الثمانية
    data/build-info.json   بصمة المحتوى ووقت البناء والإحصاءات
    data/precache.json     قائمة ما يخزّنه عامل الخدمة مسبقًا
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lib as C  # noqa: E402

LESSON_FIELDS = ("id", "title", "section", "ready", "explanation", "ruleTable", "examples", "tip")
HEADER = "/* ملف مولّد آليًا بواسطة tools/build_data.py — لا تعدّله يدويًا. */\n"


def build_outputs(
    lessons: list,
    bundles: dict,
    content_hash: str,
    exams: dict | None = None,
) -> dict[Path, str]:
    """يبني محتوى كل ملفات data/ في الذاكرة دون كتابة."""
    counts = C.lesson_counts(bundles)
    ready_ids = [
        lesson["id"]
        for lesson in lessons
        if isinstance(lesson, dict) and lesson.get("ready") is True
    ]

    data_lessons = []
    for lesson in lessons:
        if not isinstance(lesson, dict):
            continue
        item = {key: lesson[key] for key in LESSON_FIELDS if key in lesson}
        info = counts.get(item.get("id"), {})
        item["counts"] = {
            "passages": info.get("passages", 0),
            "questions": info.get("questions", 0),
            "levels": info.get("levels", []),
            "byLevel": info.get("byLevel", {}),
        }
        data_lessons.append(item)

    generated_at = C.content_timestamp()
    files: list[str] = ["data/lessons.js"]
    outputs: dict[Path, str] = {}
    outputs[C.DATA_DIR / "lessons.js"] = (
        HEADER
        + "window.NahwData = window.NahwData || {};\n"
        + "window.NahwData.lessons = "
        + C.js_value(data_lessons)
        + ";\n"
        + "window.NahwData.levels = "
        + C.js_value(C.level_meta())
        + ";\n"
        + "window.NahwData.mastery = "
        + C.js_value(C.MASTERY_RULE)
        + ";\n"
        + "window.NahwData.build = "
        + C.js_value({"contentHash": content_hash, "builtAt": generated_at})
        + ";\n"
    )

    lesson_bundles = {}
    for lesson_id in sorted(ready_ids):
        levels = bundles.get(lesson_id)
        if not levels:
            continue
        bundle = {
            "lesson": lesson_id,
            "levels": {
                str(level): levels[level] for level in sorted(levels) if levels[level]
            },
        }
        bundle["counts"] = counts.get(
            lesson_id, {"passages": 0, "questions": 0, "levels": [], "byLevel": {}}
        )
        code = f"{lesson_id:02d}"
        filename = f"data/L{code}.js"
        files.append(filename)
        lesson_bundles[lesson_id] = bundle
        outputs[C.DATA_DIR / f"L{code}.js"] = (
            HEADER
            + "window.NahwData = window.NahwData || {};\n"
            + "window.NahwData.passages = window.NahwData.passages || {};\n"
            + f'window.NahwData.passages["{code}"] = '
            + C.js_value(bundle)
            + ";\n"
        )

    total_passages = sum(bundle["counts"].get("passages", 0) for bundle in lesson_bundles.values())
    total_questions = sum(bundle["counts"].get("questions", 0) for bundle in lesson_bundles.values())

    templates = exams.get("templates", []) if isinstance(exams, dict) else []
    files.append("data/exams.js")
    outputs[C.DATA_DIR / "exams.js"] = (
        HEADER
        + "window.NahwData = window.NahwData || {};\n"
        + "window.NahwData.exams = "
        + C.js_value(
            {
                "schema": C.SCHEMA_EXAMS,
                "kinds": C.exam_kinds_meta(),
                "templates": templates,
            }
        )
        + ";\n"
    )

    info = {
        "schema": C.SCHEMA_BUILD,
        "contentHash": content_hash,
        "builtAt": generated_at,
        "levels": len(C.LEVELS),
        "passagesPerLevel": C.PASSAGES_PER_LEVEL,
        "lessons": len(data_lessons),
        "readyLessons": ready_ids,
        "passages": total_passages,
        "questions": total_questions,
        "exams": len(templates),
        "examKinds": sorted(
            {template.get("kind") for template in templates if isinstance(template, dict)}
        ),
        "files": files,
    }
    outputs[C.DATA_DIR / "build-info.json"] = json.dumps(
        info, ensure_ascii=False, indent=2
    ) + "\n"
    outputs[C.DATA_DIR / "precache.json"] = (
        json.dumps(
            {
                "schema": C.SCHEMA_PRECACHE,
                "generated": generated_at,
                "files": ["./" + path for path in files],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )
    return outputs


def write_files(outputs: dict[Path, str]) -> tuple[list[Path], list[Path]]:
    """يكتب ما تغيّر فقط، ويعيد (المكتوب، غير المتغير)."""
    C.DATA_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    unchanged: list[Path] = []
    for path, text in outputs.items():
        if path.exists() and path.read_text(encoding="utf-8") == text:
            unchanged.append(path)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(text, encoding="utf-8")
        temporary.replace(path)
        written.append(path)
    return written, unchanged


def clean_stale(expected: set[Path]) -> list[Path]:
    """يحذف ملفات الدروس المولدة التي لم تعد ضمن البناء."""
    removed: list[Path] = []
    if not C.DATA_DIR.exists():
        return removed
    for path in sorted(C.DATA_DIR.glob("L[0-9][0-9].js")):
        if path not in expected:
            path.unlink()
            removed.append(path)
    return removed


def find_stale(outputs: dict[Path, str]) -> list[Path]:
    """الملفات التي لا تطابق البناء الحالي (لـ --check)."""
    stale: list[Path] = []
    for path, text in outputs.items():
        if not path.exists():
            stale.append(path)
            continue
        try:
            if path.read_text(encoding="utf-8") != text:
                stale.append(path)
        except OSError:
            stale.append(path)
    if C.DATA_DIR.exists():
        for path in sorted(C.DATA_DIR.glob("L[0-9][0-9].js")):
            if path not in outputs:
                stale.append(path)
    return stale


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="build_data.py",
        description="فحص المحتوى ثم توليد data/*.js لتشغيل المنصة دون خادم.",
    )
    parser.add_argument("--check", action="store_true", help="التحقق فقط دون كتابة")
    parser.add_argument("--strict", action="store_true", help="اعتبار التحذيرات أخطاءً")
    parser.add_argument(
        "--require-passages",
        action="store_true",
        help="اعتبار نقص بنك القطع (١٠ لكل مستوى من ١ إلى ٧) خطأً",
    )
    parser.add_argument(
        "--require-exams",
        action="store_true",
        help="اعتبار غياب قالب لأي نوع من الأنواع الثمانية خطأً",
    )
    parser.add_argument("--quiet", action="store_true", help="إخفاء التحذيرات والملاحظات")
    args = parser.parse_args(argv)

    report, summary = C.validate_content(
        strict=args.strict,
        require_passages=args.require_passages,
        require_exams=args.require_exams,
    )
    print(C.format_report(report, summary, verbose=not args.quiet))

    if not report.ok:
        print("\nتوقف البناء: أصلح الأخطاء أعلاه ثم أعد المحاولة.")
        return 1

    lessons = C.load_lessons(C.Report())
    bundles = C.load_passage_bundles()
    exams = C.load_exams(C.Report())
    content_hash = C.content_hash()
    outputs = build_outputs(lessons, bundles, content_hash, exams)

    if args.check:
        stale = find_stale(outputs)
        if stale:
            print("\ndata/ غير مطابقة للمحتوى. أعد البناء بالأمر: python3 tools/build_data.py")
            for path in stale:
                print(f"• {C.rel(path)}")
            return 1
        print("\ndata/ مطابقة للمحتوى ✔")
        return 0

    written, unchanged = write_files(outputs)
    removed = clean_stale(set(outputs))
    print("\nنتيجة البناء")
    print("=" * 46)
    print(
        f"الدروس المولدة: {C.ar(len(lessons))} · "
        f"الجاهزة: {C.ar(summary['lessons_ready'])}"
    )
    print(
        f"القطع: {C.ar(summary['passages_total'])} · "
        f"الأسئلة: {C.ar(summary['questions_total'])} · "
        f"قوالب الاختبارات: {C.ar(summary.get('exams_total', 0))}"
    )
    print(f"بصمة المحتوى: {content_hash[:12]}")
    print(f"ملفات مكتوبة: {C.ar(len(written))} · دون تغيير: {C.ar(len(unchanged))}")
    if written:
        for path in written:
            print(f"• {C.rel(path)}")
    if removed:
        print(f"ملفات قديمة حُذفت: {C.ar(len(removed))}")
        for path in removed:
            print(f"• {C.rel(path)}")
    print("\nتم البناء بنجاح ✔ افتح index.html أو شغّل python3 serve.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
