#!/usr/bin/env python3
"""coverage_report.py — مصفوفة تغطية المحتوى: درس × مستوى × نوع سؤال.

    python3 tools/coverage_report.py                 تقرير التغطية الكامل
    python3 tools/coverage_report.py --lesson 2      درس واحد بتفصيل المستويات والأنواع
    python3 tools/coverage_report.py --section basics
    python3 tools/coverage_report.py --all           إظهار الدروس الفارغة أيضًا
    python3 tools/coverage_report.py --strict        فشل عند وجود نواقص أو تكرار
    python3 tools/coverage_report.py --json          نتيجة للآلات

يقرأ فقط ولا يكتب. يقيس:
- القطع والأسئلة لكل درس ومستوى مقابل المخطط (١٠ قطع لكل مستوى، وعدد أسئلة المستوى).
- مصفوفة أنواع الأسئلة الستة لكل درس، مع الأنواع المطلوبة في المستويين ٦ و٧.
- النقص: مستويات غير مكتملة، دروس جاهزة بلا بنك، أنواع غائبة، عدد أسئلة غير مطابق.
- التكرار: نصوص قطع مكررة بين الدروس، وأسئلة بنفس الصياغة داخل الدرس نفسه.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lib as C  # noqa: E402


# ---------------------------------------------------------------------------
# جمع البيانات
# ---------------------------------------------------------------------------


def ordered_types(counter: Counter) -> dict:
    return {question_type: int(counter.get(question_type, 0)) for question_type in C.QUESTION_TYPES}


def build_rows(lessons: list, bundles: dict) -> list[dict]:
    rows: list[dict] = []
    for lesson in lessons:
        if not isinstance(lesson, dict) or not isinstance(lesson.get("id"), int):
            continue
        lesson_id = lesson["id"]
        levels: dict[int, dict] = {}
        types_total: Counter = Counter()
        total_passages = 0
        total_questions = 0
        for level in C.LEVELS:
            passages = (bundles.get(lesson_id) or {}).get(level) or []
            type_counts: Counter = Counter()
            questions = 0
            mismatched = 0
            missing_per_passage: list[dict] = []
            required = C.LEVEL_REQUIRED_TYPES.get(level, ())
            expected = C.LEVEL_SPECS[level]["questions"]
            for passage in passages:
                if not isinstance(passage, dict):
                    continue
                items = [
                    question
                    for question in passage.get("questions") or []
                    if isinstance(question, dict)
                ]
                questions += len(items)
                if len(items) != expected:
                    mismatched += 1
                passage_types = {
                    question.get("type")
                    for question in items
                    if question.get("type") in C.QUESTION_TYPES
                }
                missing = [item for item in required if item not in passage_types]
                if missing:
                    missing_per_passage.append(
                        {"id": passage.get("id"), "missing": missing}
                    )
                for question in items:
                    question_type = question.get("type")
                    if question_type in C.QUESTION_TYPES:
                        type_counts[question_type] += 1
                        types_total[question_type] += 1
            levels[level] = {
                "passages": len(passages),
                "questions": questions,
                "types": ordered_types(type_counts),
                "mismatched": mismatched,
                "expectedQuestions": expected,
                "passageMissingTypes": missing_per_passage,
            }
            total_passages += len(passages)
            total_questions += questions

        rows.append(
            {
                "id": lesson_id,
                "title": lesson.get("title") if isinstance(lesson.get("title"), str) else "",
                "section": lesson.get("section"),
                "ready": lesson.get("ready") is True,
                "levels": levels,
                "types": ordered_types(types_total),
                "passages": total_passages,
                "questions": total_questions,
            }
        )
    return rows


def find_gaps(rows: list[dict]) -> dict:
    gaps = {
        "incompleteLevels": [],
        "missingTypes": [],
        "focusGaps": [],
        "questionMismatch": [],
        "readyWithoutBank": [],
        "unreadyWithContent": [],
    }
    for row in rows:
        if not row["ready"]:
            if row["passages"]:
                gaps["unreadyWithContent"].append(
                    {
                        "lesson": row["id"],
                        "passages": row["passages"],
                        "questions": row["questions"],
                    }
                )
            continue
        if not row["passages"]:
            gaps["readyWithoutBank"].append({"lesson": row["id"]})
            continue
        for level in C.LEVELS:
            info = row["levels"][level]
            if info["passages"] < C.PASSAGES_PER_LEVEL:
                gaps["incompleteLevels"].append(
                    {
                        "lesson": row["id"],
                        "level": level,
                        "passages": info["passages"],
                        "expected": C.PASSAGES_PER_LEVEL,
                    }
                )
            if not info["passages"]:
                continue
            for item in info["passageMissingTypes"]:
                gaps["missingTypes"].append(
                    {
                        "lesson": row["id"],
                        "level": level,
                        "passage": item["id"],
                        "types": item["missing"],
                    }
                )
            focus = C.LEVEL_SPECS[level]["focus"]
            if not any(info["types"].get(question_type, 0) for question_type in focus):
                gaps["focusGaps"].append(
                    {"lesson": row["id"], "level": level, "focus": list(focus)}
                )
            if info["mismatched"]:
                gaps["questionMismatch"].append(
                    {
                        "lesson": row["id"],
                        "level": level,
                        "passages": info["mismatched"],
                        "expected": info["expectedQuestions"],
                    }
                )
    return gaps


def question_signature(question: dict) -> tuple:
    """بصمة السؤال: الصياغة والخيارات والإجابة والنوع بعد تجريد التشكيل."""
    options = tuple(
        C.normalized_text(option)
        for option in question.get("options") or []
        if isinstance(option, str)
    )
    answer = question.get("answer")
    answer_key = str(answer).strip() if not isinstance(answer, str) else C.normalized_text(answer)
    return (
        C.normalized_text(question.get("prompt") or ""),
        options,
        answer_key,
        question.get("type"),
    )


def find_duplicates(bundles: dict) -> dict:
    texts: dict[str, list[dict]] = {}
    questions: dict[tuple, list[dict]] = {}
    for lesson_id in sorted(bundles):
        for level in sorted(bundles[lesson_id]):
            for passage in bundles[lesson_id][level] or []:
                if not isinstance(passage, dict):
                    continue
                text = C.normalized_text(passage.get("text") or "")
                if text:
                    texts.setdefault(text, []).append(
                        {
                            "lesson": lesson_id,
                            "level": level,
                            "id": passage.get("id"),
                            "text": C.snippet(passage.get("text") or ""),
                        }
                    )
                for question in passage.get("questions") or []:
                    if not isinstance(question, dict):
                        continue
                    signature = question_signature(question)
                    if not signature[0]:
                        continue
                    questions.setdefault((lesson_id,) + signature, []).append(
                        {
                            "lesson": lesson_id,
                            "level": level,
                            "passage": passage.get("id"),
                            "question": question.get("id"),
                            "prompt": C.snippet(question.get("prompt") or ""),
                        }
                    )
    duplicate_questions = [
        {"lesson": key[0], "items": group}
        for key, group in questions.items()
        if len(group) > 1
    ]
    duplicate_questions.sort(key=lambda item: (-len(item["items"]), item["lesson"]))
    return {
        "texts": [group for group in texts.values() if len(group) > 1],
        "questions": duplicate_questions,
    }


def summarize(rows: list[dict], gaps: dict, duplicates: dict) -> dict:
    ready = [row for row in rows if row["ready"]]
    types_total: Counter = Counter()
    difficulty = {key: 0 for key in C.EXAM_WEIGHTS}
    for row in rows:
        types_total.update(row["types"])
        for level in C.LEVELS:
            difficulty[C.difficulty_of_level(level)] += row["levels"][level]["questions"]
    return {
        "lessons": len(rows),
        "ready": len(ready),
        "pending": len(rows) - len(ready),
        "passages": sum(row["passages"] for row in rows),
        "questions": sum(row["questions"] for row in rows),
        "expectedPassages": len(ready) * len(C.LEVELS) * C.PASSAGES_PER_LEVEL,
        "expectedQuestions": len(ready)
        * C.PASSAGES_PER_LEVEL
        * sum(C.LEVEL_SPECS[level]["questions"] for level in C.LEVELS),
        "fullPassages": C.LESSON_COUNT * len(C.LEVELS) * C.PASSAGES_PER_LEVEL,
        "fullQuestions": C.LESSON_COUNT
        * C.PASSAGES_PER_LEVEL
        * sum(C.LEVEL_SPECS[level]["questions"] for level in C.LEVELS),
        "completeBanks": sum(
            1
            for row in ready
            if all(
                row["levels"][level]["passages"] >= C.PASSAGES_PER_LEVEL for level in C.LEVELS
            )
        ),
        "types": ordered_types(types_total),
        "difficulty": difficulty,
        "gaps": {key: len(value) for key, value in gaps.items()},
        "duplicates": {
            "texts": len(duplicates["texts"]),
            "questions": len(duplicates["questions"]),
            "extraQuestions": sum(
                len(group["items"]) - 1 for group in duplicates["questions"]
            ),
        },
    }


# ---------------------------------------------------------------------------
# العرض
# ---------------------------------------------------------------------------


def percent(got: int, expected: int) -> str:
    if not expected:
        return "—"
    return f"{C.ar(round(got * 100 / expected))}٪"


def shown_rows(rows: list[dict], include_all: bool) -> list[dict]:
    if include_all:
        return rows
    return [row for row in rows if row["ready"] or row["passages"]]


def print_summary(summary: dict) -> None:
    print("تقرير تغطية المحتوى — منصة النحو")
    print("=" * 46)
    print(
        f"الدروس: {C.ar(summary['lessons'])} · جاهزة: {C.ar(summary['ready'])} · "
        f"قيد الإعداد: {C.ar(summary['pending'])} · بنك مكتمل: "
        f"{C.ar(summary['completeBanks'])}/{C.ar(summary['ready'])}"
    )
    print(
        f"القطع: {C.ar(summary['passages'])} / {C.ar(summary['fullPassages'])} "
        f"({percent(summary['passages'], summary['fullPassages'])}) · "
        f"الأسئلة: {C.ar(summary['questions'])} / {C.ar(summary['fullQuestions'])} "
        f"({percent(summary['questions'], summary['fullQuestions'])})"
    )
    print(
        f"المتوقع للدروس الجاهزة: {C.ar(summary['expectedPassages'])} قطعة و"
        f"{C.ar(summary['expectedQuestions'])} سؤالًا · "
        f"الموجود {C.ar(summary['passages'])} قطعة "
        f"({percent(summary['passages'], summary['expectedPassages'])})"
    )
    difficulty = summary["difficulty"]
    print(
        "الصعوبة: "
        + " · ".join(
            f"{C.EXAM_DIFFICULTY_LABELS[key]} {C.ar(difficulty[key])}"
            for key in C.EXAM_WEIGHTS
        )
    )
    print(
        "الأنواع: "
        + " · ".join(
            f"{question_type} {C.ar(summary['types'][question_type])}"
            for question_type in C.QUESTION_TYPES
        )
    )
    print()


def print_sections(rows: list[dict]) -> None:
    print("التغطية حسب الأقسام")
    print("-" * 46)
    for section in C.SECTIONS:
        section_rows = [
            row for row in rows if section["from"] <= row["id"] <= section["to"]
        ]
        ready = sum(1 for row in section_rows if row["ready"])
        passages = sum(row["passages"] for row in section_rows)
        questions = sum(row["questions"] for row in section_rows)
        expected = ready * len(C.LEVELS) * C.PASSAGES_PER_LEVEL
        print(
            f"• {section['name']} ({section['id']}): "
            f"{C.ar(len(section_rows))} درسًا · جاهزة {C.ar(ready)} · "
            f"{C.ar(passages)} قطعة ({percent(passages, expected)} من الجاهز) · "
            f"{C.ar(questions)} سؤالًا"
        )
    print()


def print_level_matrix(rows: list[dict]) -> None:
    print("مصفوفة الدروس والمستويات — قطع/أسئلة")
    print("-" * 46)
    header = "الدرس  ج  " + "  ".join(f"م{level}" for level in C.LEVELS)
    print(header)
    for row in rows:
        cells = []
        for level in C.LEVELS:
            info = row["levels"][level]
            if not info["passages"]:
                cells.append("·")
            else:
                cells.append(f"{C.ar(info['passages'])}/{C.ar(info['questions'])}")
        ready_mark = "✓" if row["ready"] else "—"
        print(f"L{row['id']:02d}   {ready_mark}  " + "  ".join(cell.ljust(5) for cell in cells))
    print()


def print_type_matrix(rows: list[dict]) -> None:
    print("مصفوفة أنواع الأسئلة لكل درس (كل المستويات)")
    print("-" * 46)
    print("الدرس  " + " ".join(question_type.ljust(9) for question_type in C.QUESTION_TYPES))
    for row in rows:
        cells = [
            C.ar(row["types"][question_type]).ljust(9)
            for question_type in C.QUESTION_TYPES
        ]
        print(f"L{row['id']:02d}   " + " ".join(cells))
    print()


def print_level_types(row: dict) -> None:
    print(f"الدرس {C.ar(row['id'])} — {row['title']} ({row['section']})")
    print("-" * 46)
    print(
        "المستوى  القطع  الأسئلة  "
        + "  ".join(question_type for question_type in C.QUESTION_TYPES)
        + "  ملاحظة"
    )
    for level in C.LEVELS:
        info = row["levels"][level]
        cells = [
            C.ar(info["types"][question_type]).ljust(len(question_type) + 1)
            for question_type in C.QUESTION_TYPES
        ]
        notes = []
        if not info["passages"]:
            notes.append("فارغ")
        elif info["mismatched"]:
            notes.append(f"{C.ar(info['mismatched'])} قطعة بعدد أسئلة ≠ {C.ar(info['expectedQuestions'])}")
        print(
            f"م{C.ar(level)}       {C.ar(info['passages']).ljust(5)}  "
            f"{C.ar(info['questions']).ljust(7)}  "
            + "  ".join(cells)
            + ("  " + "، ".join(notes) if notes else "")
        )
    print()


def print_gaps(gaps: dict, duplicates: dict) -> None:
    incomplete = gaps["incompleteLevels"]
    if incomplete:
        print(f"مستويات غير مكتملة ({C.ar(len(incomplete))})")
        print("-" * 46)
        by_lesson: dict[int, list[dict]] = {}
        for item in incomplete:
            by_lesson.setdefault(item["lesson"], []).append(item)
        for lesson_id in sorted(by_lesson):
            details = "، ".join(
                f"م{item['level']} {C.ar(item['passages'])}/{C.ar(item['expected'])}"
                for item in by_lesson[lesson_id]
            )
            print(f"• L{lesson_id:02d}: {details}")
        print()

    if gaps["missingTypes"]:
        print("قطع في المستويين ٦ و٧ بلا أنواعها المطلوبة")
        print("-" * 46)
        for item in gaps["missingTypes"]:
            print(
                f"• L{item['lesson']:02d}/م{C.ar(item['level'])} "
                f"{item['passage']}: ينقص {'، '.join(item['types'])}"
            )
        print()

    if gaps["readyWithoutBank"]:
        print("دروس جاهزة بلا بنك قطع")
        print("-" * 46)
        print("• " + "، ".join(f"L{item['lesson']:02d}" for item in gaps["readyWithoutBank"]))
        print()

    if gaps["questionMismatch"]:
        print("قطع بعدد أسئلة غير مطابق للمستوى")
        print("-" * 46)
        for item in gaps["questionMismatch"]:
            print(
                f"• L{item['lesson']:02d}/م{C.ar(item['level'])}: "
                f"{C.ar(item['passages'])} قطعة بعدد أسئلة ≠ {C.ar(item['expected'])}"
            )
        print()

    if gaps["focusGaps"]:
        print("ملاحظة: مستويات بلا أي سؤال من أنواعها المقترحة (ليست مخالفة)")
        print("-" * 46)
        for item in gaps["focusGaps"]:
            print(
                f"• L{item['lesson']:02d}/م{C.ar(item['level'])}: "
                f"الأنواع المقترحة {'، '.join(item['focus'])}"
            )
        print()

    if gaps["unreadyWithContent"]:
        print("تنبيه: قطع لدرس غير جاهز (لا تدخل البناء)")
        print("-" * 46)
        for item in gaps["unreadyWithContent"]:
            print(
                f"• L{item['lesson']:02d}: {C.ar(item['passages'])} قطعة و"
                f"{C.ar(item['questions'])} سؤالًا"
            )
        print()

    if duplicates["texts"]:
        print(f"نصوص قطع مكررة ({C.ar(len(duplicates['texts']))})")
        print("-" * 46)
        for group in duplicates["texts"]:
            places = "، ".join(
                f"L{item['lesson']:02d}-L{item['level']}-{item['id']}" for item in group
            )
            print(f"• {places} — «{group[0]['text']}»")
        print()

    if duplicates["questions"]:
        extra = sum(len(group["items"]) - 1 for group in duplicates["questions"])
        print(
            "ملاحظة: أسئلة مطابقة داخل الدرس "
            f"({C.ar(len(duplicates['questions']))} مجموعة، {C.ar(extra)} تكرارًا)"
        )
        print("-" * 46)
        for group in duplicates["questions"][:8]:
            print(
                f"• L{group['lesson']:02d}: {C.ar(len(group['items']))} أسئلة "
                f"بنفس الصياغة والخيارات والإجابة — «{group['items'][0]['prompt']}»"
            )
        if len(duplicates["questions"]) > 8:
            print(f"• … و{C.ar(len(duplicates['questions']) - 8)} مجموعة أخرى (استخدم --json للكل)")
        print()


def blocking_count(summary: dict) -> int:
    gaps = summary["gaps"]
    return (
        gaps["incompleteLevels"]
        + gaps["missingTypes"]
        + gaps["readyWithoutBank"]
        + gaps["questionMismatch"]
        + summary["duplicates"]["texts"]
    )


def filter_rows(rows: list[dict], lesson_id: int | None, section_id: str | None) -> list[dict]:
    if lesson_id is not None:
        return [row for row in rows if row["id"] == lesson_id]
    if section_id is not None:
        section = C.SECTION_BY_ID[section_id]
        return [row for row in rows if section["from"] <= row["id"] <= section["to"]]
    return rows


def filter_payload(payload: dict, lesson_ids: set[int]) -> dict:
    """يقصر النواقص والتكرار على الدروس المعروضة."""
    gaps = payload["gaps"]
    for key in ("incompleteLevels", "missingTypes", "focusGaps", "questionMismatch"):
        gaps[key] = [item for item in gaps[key] if item["lesson"] in lesson_ids]
    gaps["readyWithoutBank"] = [
        item for item in gaps["readyWithoutBank"] if item["lesson"] in lesson_ids
    ]
    gaps["unreadyWithContent"] = [
        item for item in gaps["unreadyWithContent"] if item["lesson"] in lesson_ids
    ]
    duplicates = payload["duplicates"]
    duplicates["texts"] = [
        group for group in duplicates["texts"] if any(item["lesson"] in lesson_ids for item in group)
    ]
    duplicates["questions"] = [
        group for group in duplicates["questions"] if group["lesson"] in lesson_ids
    ]
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="coverage_report.py",
        description="تقرير تغطية المحتوى: درس × مستوى × نوع سؤال، مع النقص والتكرار.",
    )
    parser.add_argument("--lesson", type=int, help="درس واحد (١–٥٣) بتفصيل المستويات والأنواع")
    parser.add_argument("--section", help="قسم واحد بمعرّفه: basics، marfuat…")
    parser.add_argument("--all", action="store_true", help="إظهار الدروس الفارغة غير الجاهزة")
    parser.add_argument("--types-by-level", action="store_true", help="تفصيل الأنواع لكل مستوى")
    parser.add_argument("--strict", action="store_true", help="فشل عند وجود أي نقص أو تكرار")
    parser.add_argument("--json", action="store_true", help="إخراج النتيجة بصيغة JSON")
    args = parser.parse_args(argv)

    if args.lesson is not None and not 1 <= args.lesson <= C.LESSON_COUNT:
        parser.error(f"--lesson يجب أن يكون بين ١ و{C.LESSON_COUNT}")
    if args.section is not None and args.section not in C.SECTION_BY_ID:
        parser.error(
            "--section غير معروف. المسموح: " + "، ".join(C.SECTION_BY_ID)
        )

    lessons = C.load_lessons(C.Report())
    bundles = C.load_passage_bundles()
    rows = build_rows(lessons, bundles)
    gaps = find_gaps(rows)
    duplicates = find_duplicates(bundles)
    summary = summarize(rows, gaps, duplicates)

    visible = filter_rows(rows, args.lesson, args.section)
    visible_ids = {row["id"] for row in visible}
    payload = {"summary": summary, "lessons": visible, "gaps": gaps, "duplicates": duplicates}
    payload = filter_payload(payload, visible_ids)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if not (args.strict and blocking_count(summary)) else 1

    print_summary(summary)
    if args.lesson is None and args.section is None:
        print_sections(rows)

    rows_to_show = shown_rows(visible, args.all)
    if not rows_to_show:
        print("لا دروس مطابقة للمرشّح.")
    else:
        print_level_matrix(rows_to_show)
        print_type_matrix(rows_to_show)
        if args.types_by_level or args.lesson is not None:
            for row in rows_to_show:
                print_level_types(row)

    print_gaps(payload["gaps"], payload["duplicates"])

    blocking = blocking_count(summary)
    if blocking:
        print(
            f"النتيجة: {C.ar(blocking)} مخالفة تغطية"
            + (" — تفشل مع --strict." if args.strict else " (استخدم --strict لاعتبارها أخطاء).")
        )
        return 1 if args.strict else 0

    notes = len(payload["gaps"]["focusGaps"]) + len(payload["duplicates"]["questions"])
    if notes:
        print(
            f"النتيجة: لا نواقص ولا نصوص مكررة ✔ — مع {C.ar(notes)} ملاحظة معلوماتية "
            "أعلاه، وليست أخطاء."
        )
        return 0

    print("النتيجة: التغطية مكتملة بلا نواقص ولا تكرار ✔")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
