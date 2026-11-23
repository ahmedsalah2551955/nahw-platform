#!/usr/bin/env python3
"""add_passages.py — إضافة دفعة قطع من CSV أو JSON إلى content/passages.

    python3 tools/add_passages.py --csv tools/templates/passages.csv
    python3 tools/add_passages.py --json tools/templates/passages.json
    python3 tools/add_passages.py --csv batch1.csv --csv batch2.csv --dry-run

الأداة تُكمل دورة الإضافة كاملة بأمر واحد:
    ١. تقرأ الدفعة وتتحقق من صياغتها (درس، مستوى، نص، أسئلة، إجابة صحيحة).
    ٢. تعيّن معرّفات القطع تلقائيًا: L{الدرس:02d}-L{المستوى}-{التسلسل:04d}.
    ٣. تأخذ نسخة احتياطية من الملفات المتأثرة في tools/backups/<وقت>/.
    ٤. تكتب القطع في content/passages/Lnn/levelN.json.
    ٥. تشغّل فحص المحتوى؛ فإن فشل تتراجع تلقائيًا إلى النسخة الاحتياطية.
    ٦. تبني data/ بعد النجاح (يمكن تعطيله بـ --no-build).

الأعمدة في CSV (UTF-8 مع BOM ليعمل مع Excel):
    passage_key,lesson,level,text,source,q_type,q_prompt,options,correct_answer,explanation,q_word

- الصفوف المتتابعة بنفس passage_key تُجمَع في قطعة واحدة، كل صف سؤال.
- options يفصل بينها | (مثال: اسْمٌ|فِعْلٌ|حَرْفٌ).
- correct_answer: نص الخيار الصحيح، أو رقمه (يبدأ من صفر)، وفي tap الكلمة المطلوب ضغطها.
- q_word اختياري: في parse الكلمة المطلوب إعرابها، وفي correct الكلمة الخطأ التي تُصحح.
- شرح السؤال في العمود explanation.

يعيد ٠ عند النجاح، و١ عند فشل التحقق أو التراجع، و٢ عند خطأ في صياغة الدفعة.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lib as C  # noqa: E402

BACKUPS_DIR = C.ROOT / "tools" / "backups"
TEMPLATES_DIR = C.ROOT / "tools" / "templates"

CSV_COLUMNS = (
    "passage_key",
    "lesson",
    "level",
    "text",
    "source",
    "q_type",
    "q_prompt",
    "options",
    "correct_answer",
    "explanation",
    "q_word",
)
REQUIRED_COLUMNS = ("lesson", "level", "text", "q_type", "q_prompt", "correct_answer", "explanation")
OPTION_SEPARATORS = "|"
ARABIC_TO_LATIN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


class BatchError(Exception):
    """خطأ في صياغة الدفعة يمنع الكتابة."""


# ---------------------------------------------------------------------------
# قراءة الدفعة
# ---------------------------------------------------------------------------


def _clean(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _is_blank_row(row: dict) -> bool:
    return not any(_clean(value) for value in row.values())


def _resolve_answer(question_type: str, answer_text: str, options: list[str], where: str) -> int | str:
    """يحوّل نص الإجابة في CSV إلى فهرس خيار أو كلمة tap."""
    if not answer_text:
        raise BatchError(f"{where}: correct_answer مطلوب")

    if question_type == "tap":
        return answer_text

    letters = answer_text.translate(ARABIC_TO_LATIN)
    if letters.isdigit():
        index = int(letters)
        if not 0 <= index < len(options):
            raise BatchError(
                f"{where}: correct_answer={letters} خارج نطاق الخيارات (٠–{len(options) - 1})"
            )
        return index

    for index, option in enumerate(options):
        if option == answer_text:
            return index
    target = C.normalized_text(answer_text)
    matches = [
        index for index, option in enumerate(options) if C.normalized_text(option) == target
    ]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise BatchError(f"{where}: correct_answer يطابق أكثر من خيار")
    raise BatchError(
        f"{where}: correct_answer «{C.snippet(answer_text, 24)}» ليس أحد الخيارات: "
        + " · ".join(options)
    )


def _build_question(
    question_type: str,
    prompt: str,
    options_text: str,
    answer_text: str,
    explain: str,
    where: str,
    word: str = "",
) -> dict:
    if question_type not in C.QUESTION_TYPES:
        raise BatchError(
            f"{where}: q_type غير مدعوم «{question_type}» (المسموح: {'، '.join(C.QUESTION_TYPES)})"
        )
    if not prompt:
        raise BatchError(f"{where}: q_prompt مطلوب")
    if not explain:
        raise BatchError(f"{where}: explanation (تفسير الإجابة) مطلوب")

    question: dict = {"id": "", "type": question_type, "prompt": prompt}

    if question_type != "tap":
        options = [_clean(part) for part in options_text.split(OPTION_SEPARATORS)]
        options = [option for option in options if option]
        if len(options) < 2:
            raise BatchError(f"{where}: options يحتاج خيارين على الأقل مفصولين بـ|")
        if len(set(options)) != len(options):
            raise BatchError(f"{where}: options فيها خيار مكرر")
        question["options"] = options

    question["answer"] = _resolve_answer(question_type, answer_text, question.get("options", []), where)
    question["explain"] = explain
    if question_type == "parse" and word:
        question["word"] = word
    if question_type == "correct" and word:
        question["wrong"] = word
    return question


def read_csv_batch(path: Path) -> list[dict]:
    """يقرأ ملف CSV ويعيد قطعًا بلا معرّفات."""
    if not path.exists():
        raise BatchError(f"ملف CSV غير موجود: {C.rel(path)}")
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except OSError as error:
        raise BatchError(f"تعذّرت قراءة {C.rel(path)}: {error}") from error
    if not raw.strip():
        raise BatchError(f"ملف CSV فارغ: {C.rel(path)}")

    first_line = raw.splitlines()[0]
    delimiter = max((",", ";", "\t"), key=first_line.count)

    reader = csv.DictReader(io.StringIO(raw), delimiter=delimiter)
    headers = [(_clean(name) or "") for name in (reader.fieldnames or [])]
    reader.fieldnames = headers

    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise BatchError(
            f"{C.rel(path)}: أعمدة مفقودة: {'، '.join(missing)}. "
            f"الأعمدة المطلوبة: {'، '.join(CSV_COLUMNS)}"
        )
    unknown = [column for column in headers if column and column not in CSV_COLUMNS]
    if unknown:
        print(f"تنبيه: أعمدة غير معروفة في {C.rel(path)} ستُهمل: {'، '.join(unknown)}")

    groups: list[dict] = []
    seen_keys: dict[str, int] = {}
    current: dict | None = None

    for line_number, row in enumerate(reader, start=2):
        if _is_blank_row(row):
            continue
        where = f"{C.rel(path)} · السطر {C.ar(line_number)}"
        key = _clean(row.get("passage_key")) or f"row-{line_number}"
        if key != (current or {}).get("key"):
            if key in seen_keys:
                raise BatchError(
                    f"{where}: passage_key «{key}» تكرر بعد قطعة أخرى؛ "
                    "اجعل صفوف القطعة الواحدة متتابعة"
                )
            seen_keys[key] = line_number
            current = {
                "key": key,
                "where": where,
                "lesson": _clean(row.get("lesson")),
                "level": _clean(row.get("level")),
                "text": _clean(row.get("text")),
                "source": _clean(row.get("source")),
                "questions": [],
            }
            groups.append(current)

        for field in ("lesson", "level", "text", "source"):
            value = _clean(row.get(field))
            if value and current[field] and field != "source" and value != current[field]:
                raise BatchError(f"{where}: {field} لا يطابق بقية صفوف القطعة «{key}»")
            if value and not current[field]:
                current[field] = value

        current["questions"].append(
            _build_question(
                _clean(row.get("q_type")),
                _clean(row.get("q_prompt")),
                _clean(row.get("options")),
                _clean(row.get("correct_answer")),
                _clean(row.get("explanation")),
                where,
                _clean(row.get("q_word")),
            )
        )

    return [_finalize_group(group) for group in groups]


def read_json_batch(path: Path) -> list[dict]:
    """يقرأ ملف JSON ويعيد قطعًا بلا معرّفات."""
    data, problem = C.read_json(path)
    if problem:
        raise BatchError(f"{C.rel(path)}: {problem}")

    default_lesson = None
    default_level = None
    entries = data
    if isinstance(data, dict):
        if isinstance(data.get("passages"), list):
            entries = data["passages"]
            default_lesson = data.get("lesson")
            default_level = data.get("level")
        elif isinstance(data.get("lessons"), list):
            raise BatchError(
                f"{C.rel(path)}: هذا ملف دروس لا قطع؛ استخدم content/lessons.json"
            )
        else:
            raise BatchError(f"{C.rel(path)}: المطلوب قائمة قطع أو كائن فيه passages")
    if not isinstance(entries, list) or not entries:
        raise BatchError(f"{C.rel(path)}: لا توجد قطع في الملف")

    batches: list[dict] = []
    for index, entry in enumerate(entries, start=1):
        where = f"{C.rel(path)} · القطعة {C.ar(index)}"
        if not isinstance(entry, dict):
            raise BatchError(f"{where}: القطعة يجب أن تكون كائنًا")
        group = {
            "key": _clean(entry.get("key")) or f"entry-{index}",
            "where": where,
            "lesson": _clean(entry.get("lesson", default_lesson)),
            "level": _clean(entry.get("level", default_level)),
            "text": _clean(entry.get("text")),
            "source": _clean(entry.get("source")),
            "questions": [],
        }
        raw_questions = entry.get("questions")
        if not isinstance(raw_questions, list) or not raw_questions:
            raise BatchError(f"{where}: questions مطلوبة وقائمة غير فارغة")
        for q_index, raw in enumerate(raw_questions, start=1):
            q_where = f"{where} · السؤال {C.ar(q_index)}"
            if not isinstance(raw, dict):
                raise BatchError(f"{q_where}: السؤال يجب أن يكون كائنًا")
            question_type = _clean(raw.get("type"))
            options = raw.get("options")
            if isinstance(options, list):
                options_text = OPTION_SEPARATORS.join(_clean(option) for option in options)
            else:
                options_text = _clean(options)
            answer = raw.get("answer")
            if isinstance(answer, bool):
                raise BatchError(f"{q_where}: answer لا يكون true/false")
            if isinstance(answer, int):
                answer_text = str(answer)
            else:
                answer_text = _clean(answer)
            group["questions"].append(
                _build_question(
                    question_type,
                    _clean(raw.get("prompt")),
                    options_text,
                    answer_text,
                    _clean(raw.get("explain") or raw.get("explanation")),
                    q_where,
                    _clean(raw.get("word") or raw.get("wrong")),
                )
            )
        batches.append(_finalize_group(group))
    return batches


def _finalize_group(group: dict) -> dict:
    """يتحقق من حقول القطعة ويعيدها بشكلها النهائي."""
    where = group["where"]
    try:
        lesson = int(group["lesson"].translate(ARABIC_TO_LATIN))
    except (TypeError, ValueError):
        raise BatchError(f"{where}: lesson يجب أن يكون رقمًا") from None
    try:
        level = int(group["level"].translate(ARABIC_TO_LATIN))
    except (TypeError, ValueError):
        raise BatchError(f"{where}: level يجب أن يكون رقمًا") from None

    if not 1 <= lesson <= C.LESSON_COUNT:
        raise BatchError(f"{where}: lesson خارج النطاق ١–{C.LESSON_COUNT}")
    if level not in C.LEVELS:
        raise BatchError(f"{where}: level يجب أن يكون بين ١ و{len(C.LEVELS)}")
    if not group["text"]:
        raise BatchError(f"{where}: نص القطعة مطلوب")
    if not group["questions"]:
        raise BatchError(f"{where}: كل قطعة تحتاج سؤالًا واحدًا على الأقل")

    for q_index, question in enumerate(group["questions"], start=1):
        question["id"] = f"q{q_index}"
        if question["type"] == "tap":
            occurrences = C.tap_occurrences(group["text"], str(question["answer"]))
            if occurrences != 1:
                raise BatchError(
                    f"{where} · السؤال {C.ar(q_index)}: كلمة tap "
                    f"«{C.snippet(str(question['answer']), 24)}» تظهر "
                    f"{C.ar(occurrences)} مرة (المطلوب مرة واحدة)"
                )

    return {
        "key": group["key"],
        "where": where,
        "lesson": lesson,
        "level": level,
        "text": group["text"],
        "source": group["source"],
        "questions": group["questions"],
    }


# ---------------------------------------------------------------------------
# حالة المحتوى الحالية
# ---------------------------------------------------------------------------


def level_file(lesson: int, level: int) -> Path:
    return C.PASSAGES_DIR / f"L{lesson:02d}" / f"level{level}.json"


def read_level_file(path: Path, lesson: int, level: int) -> list[dict]:
    """يعيد قطع الملف الحالية، أو قائمة فارغة إن لم يوجد."""
    if not path.exists():
        return []
    data, problem = C.read_json(path)
    if problem:
        raise BatchError(f"{C.rel(path)}: {problem}")
    if not isinstance(data, dict) or not isinstance(data.get("passages"), list):
        raise BatchError(f"{C.rel(path)}: بنية الملف غير صحيحة (passages مطلوبة)")
    passages = data["passages"]
    if data.get("lesson") != lesson or data.get("level") != level:
        raise BatchError(
            f"{C.rel(path)}: lesson/level في الملف لا يطابقان موقعه في المجلد"
        )
    return passages


def passage_sequence(passages: list[dict]) -> int:
    """أكبر تسلسل مستخدم + ١، مع تجاهل المعرّفات غير الصحيحة."""
    highest = 0
    for passage in passages:
        passage_id = passage.get("id") if isinstance(passage, dict) else None
        if not isinstance(passage_id, str):
            continue
        parts = passage_id.rsplit("-", 1)
        if len(parts) != 2 or not parts[1].isdigit():
            continue
        highest = max(highest, int(parts[1]))
    return highest + 1


def classroom_info() -> dict[int, dict]:
    """الدروس من lessons.json: {id: lesson}"""
    lessons = C.load_lessons(C.Report())
    return {
        lesson["id"]: lesson
        for lesson in lessons
        if isinstance(lesson, dict) and isinstance(lesson.get("id"), int)
    }


# ---------------------------------------------------------------------------
# التخطيط والكتابة
# ---------------------------------------------------------------------------


def plan_batch(
    batches: list[dict],
) -> tuple[dict[tuple[int, int], list[dict]], set[str], list[str], list[str]]:
    """يعيّن المعرّفات ويجمع القطع لكل ملف. يعيد (الخطة، المعرّفات الجديدة، أخطاء، تنبيهات)."""
    problems: list[str] = []
    notes: list[str] = []
    lessons = classroom_info()
    existing_texts: dict[str, str] = {}
    existing_ids: set[str] = set()

    for record in C.collect_passage_files(C.Report()):
        data = record["data"]
        if not isinstance(data, dict):
            continue
        for passage in data.get("passages") or []:
            if not isinstance(passage, dict):
                continue
            if isinstance(passage.get("id"), str):
                existing_ids.add(passage["id"])
            if isinstance(passage.get("text"), str):
                existing_texts[C.normalized_text(passage["text"])] = passage["id"]

    plan: dict[tuple[int, int], list[dict]] = {}
    new_ids: set[str] = set()
    seen_in_batch: dict[str, str] = {}

    for batch in batches:
        lesson_id = batch["lesson"]
        level = batch["level"]
        lesson = lessons.get(lesson_id)
        if lesson is None:
            problems.append(f"{batch['where']}: درس غير موجود: {C.ar(lesson_id)}")
            continue
        if lesson.get("ready") is not True:
            notes.append(
                f"{batch['where']}: الدرس {C.ar(lesson_id)} غير جاهز (ready=false)، "
                "فلن تُبنى قطعه حتى يجهز"
            )

        text_key = C.normalized_text(batch["text"])
        if text_key in seen_in_batch:
            problems.append(
                f"{batch['where']}: نص مكرر داخل الدفعة (سبق في {seen_in_batch[text_key]})"
            )
            continue
        if text_key in existing_texts:
            problems.append(
                f"{batch['where']}: نص موجود في البنك بالفعل ({existing_texts[text_key]})"
            )
            continue
        seen_in_batch[text_key] = batch["where"]

        path = level_file(lesson_id, level)
        try:
            current = plan.get((lesson_id, level))
            if current is None:
                current = read_level_file(path, lesson_id, level)
            sequence = passage_sequence(current)
        except BatchError as error:
            problems.append(str(error))
            continue

        passage_id = f"L{lesson_id:02d}-L{level}-{sequence:04d}"
        while passage_id in existing_ids:
            sequence += 1
            passage_id = f"L{lesson_id:02d}-L{level}-{sequence:04d}"
        existing_ids.add(passage_id)

        passage = {
            "id": passage_id,
            "lesson": lesson_id,
            "level": level,
            "text": batch["text"],
            "source": batch["source"],
            "questions": batch["questions"],
        }
        current.append(passage)
        plan[(lesson_id, level)] = current
        new_ids.add(passage_id)

    return plan, new_ids, problems, notes


def render_level_file(lesson: int, level: int, passages: list[dict]) -> str:
    """يكتب ملف المستوى بنفس تنسيق بقية ملفات المحتوى."""
    lines = ["{", f'  "lesson": {lesson},', f'  "level": {level},', '  "passages": [']
    for index, passage in enumerate(passages):
        last = index == len(passages) - 1
        lines.append("    {")
        for field in ("id", "lesson", "level", "text", "source"):
            value = json.dumps(passage.get(field), ensure_ascii=False)
            lines.append(f'      "{field}": {value},')
        questions = passage.get("questions") or []
        lines.append('      "questions": [')
        for question_index, question in enumerate(questions):
            comma = "" if question_index == len(questions) - 1 else ","
            lines.append("        " + json.dumps(question, ensure_ascii=False) + comma)
        lines.append("      ]")
        lines.append("    }" + ("" if last else ","))
    lines.append("  ]")
    lines.append("}")
    return "\n".join(lines) + "\n"


def write_batch(plan: dict[tuple[int, int], list[dict]]) -> tuple[list[Path], Path | None]:
    """يأخذ نسخة احتياطية ثم يكتب ملفات المستويات. يعيد (الملفات، مجلد النسخة)."""
    affected: list[tuple[Path, list[dict], int, int]] = []
    for (lesson, level), passages in sorted(plan.items()):
        affected.append((level_file(lesson, level), passages, lesson, level))

    backup_dir: Path | None = None
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    if any(path.exists() for path, _, _, _ in affected):
        backup_dir = BACKUPS_DIR / stamp
        suffix = 1
        while backup_dir.exists():
            backup_dir = BACKUPS_DIR / f"{stamp}-{suffix}"
            suffix += 1
        backup_dir.mkdir(parents=True, exist_ok=True)

    # النسخة والبيان يُكتبان قبل لمس أي ملف محتوى، ليكون التراجع ممكنًا في كل لحظة.
    manifest = {
        "tool": "add_passages.py",
        "createdAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "files": [],
    }
    for path, _passages, _lesson, _level in affected:
        existed = path.exists()
        if existed and backup_dir is not None:
            target = backup_dir / Path(C.rel(path))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        manifest["files"].append({"path": C.rel(path), "existed": existed})
    if backup_dir is not None:
        (backup_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    written: list[Path] = []
    try:
        for path, passages, lesson, level in affected:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render_level_file(lesson, level, passages), encoding="utf-8")
            written.append(path)
    except OSError as error:
        restore_backup(backup_dir, written)
        clean_empty_dirs()
        raise BatchError(f"تعذّرت الكتابة، وتم التراجع: {error}") from error
    return written, backup_dir


def restore_backup(backup_dir: Path | None, written: list[Path]) -> list[str]:
    """يعيد الملفات كما كانت قبل الكتابة."""
    manifest_path = backup_dir / "manifest.json" if backup_dir is not None else None
    if manifest_path is not None and manifest_path.exists():
        restored: list[str] = []
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest.get("files", []):
            original = C.ROOT / entry["path"]
            if entry.get("existed"):
                saved = backup_dir / entry["path"]
                if saved.exists():
                    original.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(saved, original)
                    restored.append(entry["path"])
            elif original.exists():
                original.unlink()
        return restored
    for path in written:
        if path.exists():
            path.unlink()
    return []


def clean_empty_dirs() -> None:
    """يحذف مجلدات الدروس التي أنشأتها الأداة ثم تُركت فارغة."""
    if not C.PASSAGES_DIR.exists():
        return
    for path in sorted(C.PASSAGES_DIR.iterdir()):
        if path.is_dir() and not any(path.iterdir()):
            path.rmdir()


# ---------------------------------------------------------------------------
# البرنامج
# ---------------------------------------------------------------------------


def print_summary(
    plan: dict[tuple[int, int], list[dict]], new_ids: set[str], notes: list[str]
) -> None:
    total_passages = 0
    total_questions = 0
    print("\nخطة الإضافة")
    print("=" * 46)
    for (lesson, level), passages in sorted(plan.items()):
        new_items = [item for item in passages if item.get("id") in new_ids]
        questions = sum(len(item.get("questions") or []) for item in new_items)
        total_passages += len(new_items)
        total_questions += questions
        print(
            f"• L{lesson:02d}/مستوى {C.ar(level)}: "
            f"{C.ar(len(new_items))} قطعة · {C.ar(questions)} سؤال "
            f"← {C.rel(level_file(lesson, level))}"
        )
    print(f"المجموع: {C.ar(total_passages)} قطعة · {C.ar(total_questions)} سؤال")
    for note in notes:
        print(f"تنبيه: {note}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="add_passages.py",
        description="إضافة دفعة قطع إلى content/passages ثم فحص المحتوى وبناء data/.",
    )
    parser.add_argument("--csv", action="append", default=[], metavar="FILE", help="ملف CSV للدفعة")
    parser.add_argument("--json", action="append", default=[], metavar="FILE", help="ملف JSON للدفعة")
    parser.add_argument("--dry-run", action="store_true", help="عرض الخطة دون كتابة")
    parser.add_argument("--no-build", action="store_true", help="بعد النجاح لا تشغّل build_data.py")
    parser.add_argument("--strict", action="store_true", help="اعتبار تحذيرات الفحص أخطاءً")
    parser.add_argument(
        "--require-passages", action="store_true", help="اعتبار نقص بنك القطع خطأً"
    )
    parser.add_argument("--quiet", action="store_true", help="إخفاء التحذيرات في تقرير الفحص")
    parser.add_argument(
        "--allow-demo",
        action="store_true",
        help="السماح بصفوف القوالب التي يبدأ مفتاحها بـdemo- (للتجربة فقط)",
    )
    args = parser.parse_args(argv)

    if not args.csv and not args.json:
        parser.print_help()
        print(
            "\nمثال: python3 tools/add_passages.py "
            f"--csv {C.rel(TEMPLATES_DIR / 'passages.csv')}"
        )
        return 2

    try:
        batches: list[dict] = []
        for raw_path in args.csv:
            batches.extend(read_csv_batch(Path(raw_path)))
        for raw_path in args.json:
            batches.extend(read_json_batch(Path(raw_path)))
    except BatchError as error:
        print(f"خطأ في الدفعة: {error}")
        return 2

    if not batches:
        print("لا توجد قطع في الدفعة.")
        return 2

    demo_keys = [batch["key"] for batch in batches if batch["key"].startswith("demo-")]
    if demo_keys and not args.allow_demo:
        print(
            "الدفعة من قالب توضيحي ولم تُكتب: "
            + "، ".join(demo_keys[:3])
            + ("…" if len(demo_keys) > 3 else "")
        )
        print(
            "انسخ القالب إلى ملف جديد وعدّل الصفوف، أو أضف --allow-demo "
            "لتجربة الأداة على نسخة تجريبية."
        )
        return 2

    try:
        plan, new_ids, problems, notes = plan_batch(batches)
    except BatchError as error:
        print(f"خطأ في الدفعة: {error}")
        return 2

    if problems:
        print("الدفعة بها أخطاء، ولم يُكتب شيء:")
        for problem in problems:
            print(f"• {problem}")
        return 2

    print_summary(plan, new_ids, notes)

    if args.dry_run:
        print("\nتجربة دون كتابة (--dry-run). لم يتغيّر أي ملف.")
        return 0

    try:
        written, backup_dir = write_batch(plan)
    except BatchError as error:
        print(f"\n{error}")
        return 1
    print(f"\nملفات مكتوبة: {C.ar(len(written))}")
    if backup_dir is not None:
        print(f"نسخة احتياطية: {C.rel(backup_dir)}")

    report, summary = C.validate_content(
        strict=args.strict, require_passages=args.require_passages
    )
    print("\n" + C.format_report(report, summary, verbose=not args.quiet))

    if not report.ok:
        restored = restore_backup(backup_dir, written)
        clean_empty_dirs()
        print("\nفشل الفحص بعد الكتابة: تم التراجع تلقائيًا.")
        for path in restored:
            print(f"• أُعيد: {path}")
        print("أصلح أخطاء الدفعة أعلاه ثم أعد المحاولة.")
        return 1

    print("\nتمت إضافة الدفعة بنجاح ✔")

    if args.no_build:
        print("لم يُبنَ data/ (--no-build). شغّل python3 tools/build_data.py بعد المراجعة.")
        return 0

    import build_data  # noqa: PLC0415  — استيراد متأخر حتى تعمل الأداة وحدها

    # التقرير التفصيلي طُبع أعلاه، فلا يعيده البناء مرة ثانية.
    build_argv = ["--quiet"]
    if args.strict:
        build_argv.append("--strict")
    if args.require_passages:
        build_argv.append("--require-passages")
    return build_data.main(build_argv)


if __name__ == "__main__":
    raise SystemExit(main())
