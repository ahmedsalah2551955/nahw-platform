#!/usr/bin/env python3
"""content_lib.py — منطق مشترك لفحص محتوى منصة النحو وبنائه.

مكتبة بايثون القياسية فقط. تستخدمها أداتان:
    tools/validate_content.py   فحص المحتوى وإخراج تقرير
    tools/build_data.py         الفحص ثم توليد data/*.js

قواعد الفحص مأخوذة من plan v2.md (البندان ٦ و٨ و٩) ومن docs/content-guide.md.

مخططات الإصدار الثاني:
    nahw.lessons/2   دروس ٥٣ بسبعة مستويات وستة أنواع أسئلة
    nahw.passages/2  قطع لكل مستوى من ١ إلى ٧
    nahw.exams/2     قوالب الاختبارات الثمانية
    nahw.build/2     مخرجات data/
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content"
DATA_DIR = ROOT / "data"
LESSONS_FILE = CONTENT_DIR / "lessons.json"
PASSAGES_DIR = CONTENT_DIR / "passages"
EXAMS_FILE = CONTENT_DIR / "exams" / "exams.json"

SCHEMA_LESSONS = "nahw.lessons/2"
SCHEMA_PASSAGES = "nahw.passages/2"
SCHEMA_EXAMS = "nahw.exams/2"
SCHEMA_BUILD = "nahw.build/2"
SCHEMA_PRECACHE = "nahw.precache/2"

LESSON_COUNT = 53
LEVELS = (1, 2, 3, 4, 5, 6, 7)
PASSAGES_PER_LEVEL = 10
EXAMPLES_PER_LESSON = 5
EXPLANATION_RANGE = (3, 6)

# ---------------------------------------------------------------------------
# الأقسام التسعة — مطابقة لـ js/data-loader.js
# ---------------------------------------------------------------------------

SECTIONS = [
    {"id": "basics", "name": "الأساسيات", "from": 1, "to": 10},
    {"id": "marfuat", "name": "المرفوعات", "from": 11, "to": 14},
    {"id": "nawasikh", "name": "النواسخ", "from": 15, "to": 19},
    {"id": "mansubat", "name": "المنصوبات", "from": 20, "to": 28},
    {"id": "majrurat", "name": "المجرورات", "from": 29, "to": 30},
    {"id": "subsidiary", "name": "العلامات الفرعية", "from": 31, "to": 36},
    {"id": "tawabi", "name": "التوابع", "from": 37, "to": 40},
    {"id": "verbs", "name": "إعراب الفعل والأساليب", "from": 41, "to": 48},
    {"id": "derivatives", "name": "المشتقات", "from": 49, "to": 53},
]
SECTION_BY_ID = {section["id"]: section for section in SECTIONS}

# ---------------------------------------------------------------------------
# المستويات السبعة — من plan v2.md (البند ٨)
# كل مستوى = لون + رمز + نص، لا لون وحده.
# ---------------------------------------------------------------------------

QUESTION_TYPES = ("mcq", "tap", "fill", "transform", "parse", "correct")
QUESTION_TYPE_LABELS = {
    "mcq": "اختيار من متعدد",
    "tap": "ضغط على كلمة في القطعة",
    "fill": "إكمال فراغ",
    "transform": "تحويل",
    "parse": "اختيار الإعراب الصحيح لكلمة",
    "correct": "اختيار تصحيح الخطأ",
}

LEVEL_SPECS = {
    1: {
        "name": "سهل (تأسيسي)",
        "symbol": "●",
        "tone": "green",
        "words": (3, 6),
        "sentences": (1, 1),
        "questions": 1,
        "tagline": "جملة قصيرة وسؤال مباشر واحد بخيار واضح.",
        "focus": ("mcq", "tap"),
    },
    2: {
        "name": "سهل متوسط",
        "symbol": "◆",
        "tone": "lime",
        "words": (6, 10),
        "sentences": (1, 2),
        "questions": 2,
        "tagline": "تحديد الكلمة المطلوبة مع إعراب مبسّط.",
        "focus": ("mcq", "tap", "fill"),
    },
    3: {
        "name": "متوسط",
        "symbol": "▲",
        "tone": "amber",
        "words": (8, 16),
        "sentences": (2, 2),
        "questions": 3,
        "tagline": "جملتان: تحديد وإعراب وعلامة إعراب.",
        "focus": ("mcq", "tap", "fill"),
    },
    4: {
        "name": "صعب متوسط",
        "symbol": "■",
        "tone": "orange",
        "words": (12, 24),
        "sentences": (2, 3),
        "questions": 4,
        "tagline": "فراغ وتحويل وقاعدة من درس سابق.",
        "focus": ("mcq", "fill", "transform", "tap"),
    },
    5: {
        "name": "صعب",
        "symbol": "★",
        "tone": "red",
        "words": (16, 32),
        "sentences": (3, 4),
        "questions": 5,
        "tagline": "إعراب كامل وتصحيح خطأ وتعليل.",
        "focus": ("parse", "correct", "fill", "transform", "mcq"),
    },
    6: {
        "name": "تحدي متوسط",
        "symbol": "✚",
        "tone": "violet",
        "words": (12, 26),
        "sentences": (2, 3),
        "questions": 5,
        "tagline": "الدرس مع درس أو درسين سابقين: موقع إعرابي وإعراب وفراغ مركّب.",
        "focus": ("parse", "fill", "mcq", "tap"),
    },
    7: {
        "name": "تحدي صعب",
        "symbol": "✦",
        "tone": "navy",
        "words": (16, 32),
        "sentences": (3, 4),
        "questions": 6,
        "tagline": "ثلاثة دروس سابقة: إعراب كامل وتصحيح خطأين وتحويل وتعليل.",
        "focus": ("parse", "correct", "transform", "fill", "mcq", "tap"),
    },
}
LEVEL_RULES = {
    level: {
        "name": spec["name"],
        "words": spec["words"],
        "sentences": spec["sentences"],
        "questions": (spec["questions"], spec["questions"]),
        "focus": spec["focus"],
    }
    for level, spec in LEVEL_SPECS.items()
}

# أنواع الأسئلة المطلوبة في المستويين المتقدمين (تحذير إن غابت)
LEVEL_REQUIRED_TYPES = {6: ("parse",), 7: ("parse", "correct", "transform")}

# ---------------------------------------------------------------------------
# بوابات الفتح — من plan v2.md (البند ٨)
# ---------------------------------------------------------------------------

LEVEL_GATES = {2: 70, 3: 70, 4: 70, 5: 70, 6: 70, 7: 75}
MASTERY_RULE = {"level7": 80, "level5": 80, "level6": 75}

# ---------------------------------------------------------------------------
# أنواع الاختبارات الثمانية — من plan v2.md (البند ٩)
# questions/minutes/passPercent: مجموعة قيم مسموحة؛ None يعني بلا مؤقت أو بلا نجاح.
# ---------------------------------------------------------------------------

EXAM_SCOPES = ("lesson", "lessons", "selection", "all-ready", "mistakes", "daily")
EXAM_KINDS = {
    "quick": {
        "label": "تدريب سريع",
        "scope": "lesson",
        "questions": {5},
        "minutes": {0},
        "passPercent": None,
        "records": {"result": False, "mistakes": False, "streak": True, "crown": False},
        "unlockLevel": False,
    },
    "level": {
        "label": "اختبار المستوى",
        "scope": "lesson",
        "questions": {10},
        "minutes": {10},
        "passPercent": 70,
        "records": {"result": True, "mistakes": True, "streak": False, "crown": False},
        "unlockLevel": True,
    },
    "lesson": {
        "label": "اختبار الدرس الشامل",
        "scope": "lesson",
        "questions": {20},
        "minutes": {20},
        "passPercent": 70,
        "records": {"result": True, "mistakes": True, "streak": False, "crown": True},
        "unlockLevel": False,
    },
    "section": {
        "label": "اختبار القسم",
        "scope": "lessons",
        "questions": {25},
        "minutes": {25},
        "passPercent": 65,
        "records": {"result": True, "mistakes": True, "streak": False, "crown": False},
        "unlockLevel": False,
    },
    "mixed": {
        "label": "الاختبار المختلط",
        "scope": "selection",
        "questions": {10, 20, 30},
        "minutes": {0, 10, 20, 30},
        "passPercent": 60,
        "records": {"result": True, "mistakes": True, "streak": False, "crown": False},
        "unlockLevel": False,
    },
    "final": {
        "label": "الاختبار النهائي (محاكاة)",
        "scope": "all-ready",
        "questions": {40},
        "minutes": {60},
        "passPercent": 60,
        "records": {"result": True, "mistakes": True, "streak": False, "crown": False},
        "unlockLevel": False,
    },
    "mistakes": {
        "label": "مراجعة الأخطاء",
        "scope": "mistakes",
        "questions": None,  # كل الأخطاء
        "minutes": {0},
        "passPercent": None,
        "records": {"result": False, "mistakes": True, "streak": True, "crown": False},
        "unlockLevel": False,
    },
    "daily": {
        "label": "تحدي اليوم",
        "scope": "daily",
        "questions": {7},
        "minutes": {5},
        "passPercent": 50,
        "records": {"result": False, "mistakes": False, "streak": True, "crown": False},
        "unlockLevel": False,
    },
}
EXAM_WEIGHTS = ("easy", "medium", "hard")
EXAM_DEFAULT_WEIGHTS = {"easy": 30, "medium": 40, "hard": 30}
EXAM_DIFFICULTY_LABELS = {"easy": "سهل", "medium": "متوسط", "hard": "صعب"}
EXAM_MIN_PER_LESSON = 2

# صعوبة السؤال مشتقة من مستوى القطعة — مطابقة لـ js/exam-engine.js
EXAM_DIFFICULTY_RANGES = {"easy": (1, 2), "medium": (3, 4), "hard": (5, 7)}


def difficulty_of_level(level) -> str:
    """صعوبة السؤال من مستوى القطعة: ١–٢ سهل، ٣–٤ متوسط، ٥–٧ صعب."""
    try:
        number = int(level)
    except (TypeError, ValueError):
        return "easy"
    if number <= 2:
        return "easy"
    if number <= 4:
        return "medium"
    return "hard"

ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

# ---------------------------------------------------------------------------
# أدوات عربية
# ---------------------------------------------------------------------------

_DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
_TATWEEL_RE = re.compile("\u0640")
_LETTER_RE = re.compile(r"[\u0621-\u064A\u0671-\u06D3]")
_NON_ARABIC_RE = re.compile(r"[^\u0621-\u064A]+")
_SENTENCE_RE = re.compile(r"[.!؟…]+")
_NORMALIZE_MAP = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",
        "ؤ": "و",
        "ئ": "ي",
        "ى": "ي",
        "ة": "ه",
    }
)


def ar(value: object) -> str:
    """يحوّل الأرقام اللاتينية إلى عربية هندية للعرض في الطرفية."""
    return str(value).translate(ARABIC_DIGITS)


def rel(path: Path) -> str:
    """مسار نسبي لجذر المشروع، أو المسار كما هو."""
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def snippet(text: str, limit: int = 42) -> str:
    value = str(text or "").strip().replace("\n", " ")
    return value if len(value) <= limit else value[: limit - 1] + "…"


def strip_diacritics(text: str) -> str:
    return _TATWEEL_RE.sub("", _DIACRITICS_RE.sub("", text or ""))


def normalized_words(text: str) -> list[str]:
    """كلمات مجرّدة من التشكيل والترقيم ومطبّعة الهمزات."""
    clean = _NON_ARABIC_RE.sub(" ", strip_diacritics(text))
    clean = clean.translate(_NORMALIZE_MAP)
    return [word for word in clean.split() if word]


def normalized_text(text: str) -> str:
    return " ".join(normalized_words(text))


def word_count(text: str) -> int:
    return len(normalized_words(text))


def sentence_count(text: str) -> int:
    return len([part for part in _SENTENCE_RE.split(text or "") if word_count(part)])


def tashkeel_counts(text: str) -> tuple[int, int]:
    """(عدد الحروف، عدد الحركات)"""
    return len(_LETTER_RE.findall(text or "")), len(_DIACRITICS_RE.findall(text or ""))


def contains_words(haystack: str, needle: str) -> bool:
    """هل تظهر كلمات needle (بعد التطبيع) داخل haystack؟"""
    wanted = normalized_words(needle)
    if not wanted:
        return False
    available = set(normalized_words(haystack))
    return all(word in available for word in wanted)


def tap_occurrences(text: str, answer: str) -> int:
    """عدد ظهور كلمة الإجابة في النص، مع قبول «ال» التعريف وحدها كاختلاف."""
    wanted = normalized_words(answer)
    if len(wanted) != 1:
        return 0
    target = wanted[0]
    count = 0
    for token in normalized_words(text):
        if token == target:
            count += 1
        elif token.startswith("ال") and token[2:] == target:
            count += 1
        elif target.startswith("ال") and target[2:] == token:
            count += 1
    return count


# ---------------------------------------------------------------------------
# تقرير الفحص
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Finding:
    severity: str  # error | warning | notice
    message: str
    where: str = ""


class Report:
    """يجمع نتائج الفحص بثلاث درجات: أخطاء، تحذيرات، ملاحظات."""

    def __init__(self) -> None:
        self.findings: list[Finding] = []

    def add(self, severity: str, message: str, where: str = "") -> None:
        self.findings.append(Finding(severity, message, where))

    def error(self, message: str, where: str = "") -> None:
        self.add("error", message, where)

    def warn(self, message: str, where: str = "") -> None:
        self.add("warning", message, where)

    def notice(self, message: str, where: str = "") -> None:
        self.add("notice", message, where)

    def promote_warnings(self) -> None:
        self.findings = [
            Finding("error" if item.severity == "warning" else item.severity, item.message, item.where)
            for item in self.findings
        ]

    @property
    def errors(self) -> list[Finding]:
        return [item for item in self.findings if item.severity == "error"]

    @property
    def warnings(self) -> list[Finding]:
        return [item for item in self.findings if item.severity == "warning"]

    @property
    def notices(self) -> list[Finding]:
        return [item for item in self.findings if item.severity == "notice"]

    @property
    def ok(self) -> bool:
        return not self.errors


# ---------------------------------------------------------------------------
# قراءة الملفات
# ---------------------------------------------------------------------------


def read_json(path: Path) -> tuple[object | None, str | None]:
    """يعيد (البيانات، رسالة الخطأ)."""
    if not path.exists():
        return None, "الملف غير موجود"
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except OSError as error:
        return None, f"تعذّرت قراءة الملف: {error}"
    try:
        return json.loads(raw), None
    except json.JSONDecodeError as error:
        return None, f"JSON غير صالح: السطر {error.lineno}، العمود {error.colno}: {error.msg}"


def load_lessons(report: Report) -> list:
    data, problem = read_json(LESSONS_FILE)
    where = rel(LESSONS_FILE)
    if problem:
        report.error(problem, where)
        return []

    lessons = data
    if isinstance(data, dict):
        lessons = data.get("lessons")
        if lessons is None:
            report.error("الملف يجب أن يحتوي المفتاح lessons", where)
            return []
    if not isinstance(lessons, list):
        report.error("lessons يجب أن تكون قائمة", where)
        return []
    return lessons


# ---------------------------------------------------------------------------
# فحص الدروس
# ---------------------------------------------------------------------------


def _check_diacritics(text, report: Report, where: str, field: str, missing: str = "error") -> None:
    if not isinstance(text, str) or not text.strip():
        return
    letters, marks = tashkeel_counts(text)
    if letters < 2:
        return
    if marks == 0:
        report.add(missing, f"{field} بلا تشكيل: «{snippet(text)}»", where)
    elif marks / letters < 0.5:
        report.warn(
            f"{field} ناقص التشكيل ({ar(marks)} حركة لـ{ar(letters)} حرفًا): «{snippet(text)}»",
            where,
        )


def _check_text(text, report: Report, where: str, field: str) -> bool:
    if not isinstance(text, str) or not text.strip():
        report.error(f"{field} مطلوب ونصه غير فارغ", where)
        return False
    return True


def validate_lessons(lessons: list, report: Report, summary: dict) -> None:
    summary["lessons_total"] = len(lessons)
    summary["section_counts"] = {section["id"]: 0 for section in SECTIONS}

    ids: list[int] = []
    seen_ids: dict[int, str] = {}
    titles: dict[str, int] = {}
    ready = 0

    for index, lesson in enumerate(lessons):
        order_where = f"content/lessons.json · العنصر {index + 1}"
        if not isinstance(lesson, dict):
            report.error("عنصر الدرس يجب أن يكون كائنًا", order_where)
            continue

        lesson_id = lesson.get("id")
        if not isinstance(lesson_id, int) or isinstance(lesson_id, bool):
            report.error("معرّف الدرس مطلوب كعدد صحيح", order_where)
            where = order_where
        else:
            where = f"content/lessons.json · الدرس {ar(lesson_id)}"
            ids.append(lesson_id)
            if lesson_id in seen_ids:
                report.error(
                    f"معرّف درس مكرر: {ar(lesson_id)} (سبق في {seen_ids[lesson_id]})",
                    where,
                )
            else:
                seen_ids[lesson_id] = where
            if lesson_id < 1 or lesson_id > LESSON_COUNT:
                report.error(f"معرّف خارج النطاق ١–{ar(LESSON_COUNT)}: {ar(lesson_id)}", where)

        section_id = lesson.get("section")
        section = SECTION_BY_ID.get(section_id) if isinstance(section_id, str) else None
        if section is None:
            report.error(f"قسم غير معروف: {section_id!r}", where)
        elif isinstance(lesson_id, int) and not isinstance(lesson_id, bool):
            if not (section["from"] <= lesson_id <= section["to"]):
                report.error(
                    f"القسم «{section['name']}» مخصص للدروس "
                    f"{ar(section['from'])}–{ar(section['to'])}",
                    where,
                )
            summary["section_counts"][section["id"]] += 1

        title = lesson.get("title")
        if not isinstance(title, str) or not title.strip():
            report.error("عنوان الدرس مطلوب", where)
        else:
            clean_title = title.strip()
            if clean_title in titles:
                report.warn(
                    f"عنوان مكرر مع الدرس {ar(titles[clean_title])}: «{clean_title}»", where
                )
            else:
                titles[clean_title] = lesson_id if isinstance(lesson_id, int) else index + 1
            if len(clean_title) > 60:
                report.warn(f"عنوان طويل ({ar(len(clean_title))} حرفًا): «{snippet(clean_title, 30)}»", where)

        is_ready = lesson.get("ready")
        if not isinstance(is_ready, bool):
            report.error("الحقل ready يجب أن يكون true أو false", where)
            is_ready = False
        if is_ready:
            ready += 1
            validate_ready_lesson(lesson, report, where, summary)
        elif any(key in lesson for key in ("explanation", "ruleTable", "examples", "tip")):
            report.notice("الدرس يحتوي محتوى لكن ready=false، فلن يظهر في المنصة", where)

    expected = list(range(1, LESSON_COUNT + 1))
    missing = [value for value in expected if value not in ids]
    extra = sorted({value for value in ids if value not in expected})
    if missing:
        report.error(
            f"دروس ناقصة ({ar(len(missing))}): " + "، ".join(ar(value) for value in missing),
            rel(LESSONS_FILE),
        )
    if extra:
        report.error(
            "معرّفات خارج النطاق: " + "، ".join(ar(value) for value in extra),
            rel(LESSONS_FILE),
        )
    if len(ids) == len(set(ids)) and len(ids) == LESSON_COUNT and ids != expected:
        report.error("ترتيب الدروس يجب أن يكون تصاعديًا من ١ إلى ٥٣", rel(LESSONS_FILE))

    summary["lessons_ready"] = ready
    summary["lessons_pending"] = summary["lessons_total"] - ready


def validate_ready_lesson(lesson: dict, report: Report, where: str, summary: dict) -> None:
    """شرح وجدول وخمسة أمثلة معربة وصندوق تذكّر — شرط ready=true."""
    explanation = lesson.get("explanation")
    if not isinstance(explanation, list):
        report.error("الدروس الجاهزة تحتاج explanation كقائمة أسطر", where)
    else:
        low, high = EXPLANATION_RANGE
        if not low <= len(explanation) <= high:
            report.error(
                f"عدد أسطر الشرح يجب أن يكون بين {ar(low)} و{ar(high)}، والموجود {ar(len(explanation))}",
                where,
            )
        for line in explanation:
            if not isinstance(line, str) or not line.strip():
                report.error("سطر شرح فارغ أو غير نصي", where)

    table = lesson.get("ruleTable")
    if not isinstance(table, dict):
        report.error("الدروس الجاهزة تحتاج ruleTable", where)
    else:
        _check_text(table.get("title"), report, where, "عنوان جدول القاعدة")
        headers = table.get("headers")
        rows = table.get("rows")
        if not isinstance(headers, list) or len(headers) < 2:
            report.error("ruleTable.headers يحتاج عمودين على الأقل", where)
        if not isinstance(rows, list) or not rows:
            report.error("ruleTable.rows يحتاج صفًا واحدًا على الأقل", where)
        if isinstance(headers, list) and isinstance(rows, list):
            for row_index, row in enumerate(rows, start=1):
                if not isinstance(row, list) or len(row) != len(headers):
                    report.error(
                        f"صف الجدول {ar(row_index)} لا يطابق عدد الأعمدة ({ar(len(headers))})",
                        where,
                    )
                else:
                    for cell in row:
                        if not isinstance(cell, str) or not cell.strip():
                            report.error(f"خلية فارغة في صف الجدول {ar(row_index)}", where)

    examples = lesson.get("examples")
    if not isinstance(examples, list):
        report.error("الدروس الجاهزة تحتاج examples كقائمة", where)
        examples = []
    elif len(examples) != EXAMPLES_PER_LESSON:
        report.error(
            f"عدد الأمثلة يجب أن يكون {ar(EXAMPLES_PER_LESSON)} بالضبط، والموجود {ar(len(examples))}",
            where,
        )

    seen_sentences: dict[str, int] = {}
    for example_index, example in enumerate(examples, start=1):
        example_where = f"{where} · المثال {ar(example_index)}"
        if not isinstance(example, dict):
            report.error("المثال يجب أن يكون كائنًا", example_where)
            continue
        sentence = example.get("sentence")
        if not isinstance(sentence, str) or not sentence.strip():
            report.error("جملة المثال مطلوبة", example_where)
            sentence = ""
        else:
            _check_diacritics(sentence, report, example_where, "جملة المثال")
            key = normalized_text(sentence)
            if key in seen_sentences:
                report.warn(
                    f"جملة مكررة مع المثال {ar(seen_sentences[key])}: «{snippet(sentence)}»",
                    example_where,
                )
            else:
                seen_sentences[key] = example_index
            summary["examples_total"] += 1

        parsing = example.get("parsing")
        if not isinstance(parsing, list) or not parsing:
            report.error("كل مثال يحتاج إعرابًا كاملًا", example_where)
            continue

        parsed_words: list[str] = []
        for item_index, item in enumerate(parsing, start=1):
            item_where = f"{example_where} · الكلمة {ar(item_index)}"
            if not isinstance(item, dict):
                report.error("عنصر الإعراب يجب أن يكون كائنًا", item_where)
                continue
            for field in ("word", "role", "sign"):
                value = item.get(field)
                if not isinstance(value, str) or not value.strip():
                    report.error(f"حقل الإعراب «{field}» مطلوب", item_where)
            word = item.get("word")
            if isinstance(word, str) and word.strip():
                if sentence and not contains_words(sentence, word):
                    report.warn(
                        f"كلمة الإعراب «{snippet(word, 24)}» لا تظهر في الجملة", item_where
                    )
                parsed_words.extend(normalized_words(word))

        sentence_words = normalized_words(sentence) if sentence else []
        if sentence_words:
            remaining = list(parsed_words)
            missing_words = []
            for word in sentence_words:
                if word in remaining:
                    remaining.remove(word)
                else:
                    missing_words.append(word)
            if missing_words:
                report.warn(
                    "كلمات بلا إعراب: " + "، ".join(missing_words[:8])
                    + ("…" if len(missing_words) > 8 else ""),
                    example_where,
                )

    tip = lesson.get("tip")
    if isinstance(tip, str):
        tip = [tip]
    if not isinstance(tip, list) or not tip:
        report.error("الدروس الجاهزة تحتاج tip (صندوق تذكّر)", where)
    else:
        for line in tip:
            if not isinstance(line, str) or not line.strip():
                report.error("سطر تذكّر فارغ أو غير نصي", where)


# ---------------------------------------------------------------------------
# فحص القطع
# ---------------------------------------------------------------------------


def collect_passage_files(report: Report) -> list[dict]:
    """يقرأ content/passages/Lnn/levelN.json ويعيد سجلات الملفات."""
    records: list[dict] = []
    if not PASSAGES_DIR.exists():
        report.notice("مجلد content/passages غير موجود بعد", rel(PASSAGES_DIR))
        return records

    for lesson_dir in sorted(PASSAGES_DIR.iterdir()):
        if not lesson_dir.is_dir():
            continue
        match = re.fullmatch(r"L(\d{2})", lesson_dir.name)
        if not match:
            if not lesson_dir.name.startswith("_"):
                report.warn("مجلد غير معروف في content/passages", rel(lesson_dir))
            continue
        lesson_number = int(match.group(1))
        for path in sorted(lesson_dir.glob("level*.json")):
            level_match = re.fullmatch(r"level([1-7])\.json", path.name)
            if not level_match:
                report.warn("اسم ملف مستوى غير صحيح", rel(path))
                continue
            data, problem = read_json(path)
            if problem:
                report.error(problem, rel(path))
                data = None
            records.append(
                {
                    "path": path,
                    "lesson": lesson_number,
                    "level": int(level_match.group(1)),
                    "data": data,
                }
            )
    if not records:
        report.notice("لا توجد ملفات قطع بعد", rel(PASSAGES_DIR))
    return records


def validate_passages(
    lessons: list,
    records: list[dict],
    report: Report,
    summary: dict,
    require_passages: bool = False,
) -> None:
    lesson_by_id = {
        lesson["id"]: lesson
        for lesson in lessons
        if isinstance(lesson, dict) and isinstance(lesson.get("id"), int)
    }

    passage_ids: dict[str, str] = {}
    passage_texts: dict[str, str] = {}
    counts: dict[tuple[int, int], int] = {}
    questions_by_type = {question_type: 0 for question_type in QUESTION_TYPES}
    total_passages = 0
    total_questions = 0

    for record in records:
        data = record["data"]
        path_label = rel(record["path"])
        if data is None:
            continue
        if not isinstance(data, dict):
            report.error("ملف القطع يجب أن يكون كائنًا", path_label)
            continue

        if data.get("lesson") != record["lesson"]:
            report.error(
                f"lesson في الملف ({data.get('lesson')!r}) لا يطابق المجلد "
                f"L{record['lesson']:02d}",
                path_label,
            )
        if data.get("level") != record["level"]:
            report.error(
                f"level في الملف ({data.get('level')!r}) لا يطابق اسم الملف level{record['level']}.json",
                path_label,
            )

        passages = data.get("passages")
        if not isinstance(passages, list):
            report.error("الحقل passages يجب أن يكون قائمة", path_label)
            continue
        if record["lesson"] not in lesson_by_id:
            report.error(f"قطع لدرس غير موجود: {ar(record['lesson'])}", path_label)
        elif lesson_by_id[record["lesson"]].get("ready") is not True:
            report.warn(
                f"قطع لدرس غير جاهز ({ar(record['lesson'])}); لن تُبنى حتى يصبح ready=true",
                path_label,
            )

        counts[(record["lesson"], record["level"])] = len(passages)
        for index, passage in enumerate(passages, start=1):
            passage_where = f"{path_label} · القطعة {ar(index)}"
            total_questions += validate_passage(
                passage,
                record,
                passage_where,
                report,
                passage_ids,
                passage_texts,
                questions_by_type,
            )
            total_passages += 1

    summary["passages_total"] = total_passages
    summary["questions_total"] = total_questions
    summary["questions_by_type"] = questions_by_type
    summary["passages_by_lesson_level"] = counts

    ready_lessons = [
        lesson["id"]
        for lesson in lessons
        if isinstance(lesson, dict)
        and lesson.get("ready") is True
        and isinstance(lesson.get("id"), int)
    ]
    shortfalls = [
        (lesson_id, level, counts.get((lesson_id, level), 0))
        for lesson_id in ready_lessons
        for level in LEVELS
        if counts.get((lesson_id, level), 0) < PASSAGES_PER_LEVEL
    ]
    summary["passages_expected"] = len(ready_lessons) * len(LEVELS) * PASSAGES_PER_LEVEL
    summary["lessons_with_complete_bank"] = sum(
        1
        for lesson_id in ready_lessons
        if all(counts.get((lesson_id, level), 0) >= PASSAGES_PER_LEVEL for level in LEVELS)
    )
    if shortfalls:
        details = "، ".join(
            f"L{lesson_id:02d}/م{level}: {ar(got)}/{ar(PASSAGES_PER_LEVEL)}"
            for lesson_id, level, got in shortfalls
        )
        message = (
            "بنك القطع غير مكتمل. المطلوب في مخطط v2 هو "
            f"{ar(PASSAGES_PER_LEVEL)} قطع لكل مستوى (١–٧) لكل درس جاهز، "
            f"أي {ar(len(LEVELS) * PASSAGES_PER_LEVEL)} قطعة للدرس. "
            f"الناقص ({ar(len(shortfalls))} مستوى): {details}"
        )
        if require_passages:
            report.error(message, rel(PASSAGES_DIR))
        else:
            report.warn(message + " (استخدم --require-passages لاعتباره خطأ)", rel(PASSAGES_DIR))


def validate_passage(
    passage,
    record: dict,
    where: str,
    report: Report,
    passage_ids: dict[str, str],
    passage_texts: dict[str, str],
    questions_by_type: dict[str, int],
) -> int:
    """يفحص قطعة واحدة ويعيد عدد أسئلتها الصالحة."""
    if not isinstance(passage, dict):
        report.error("القطعة يجب أن تكون كائنًا", where)
        return 0

    passage_id = passage.get("id")
    if not isinstance(passage_id, str) or not passage_id.strip():
        report.error("معرّف القطعة مطلوب", where)
    else:
        match = re.fullmatch(r"L(\d{2})-L([1-7])-(\d{4})", passage_id)
        if not match:
            report.error(f"صيغة المعرّف غير صحيحة: {passage_id}", where)
        else:
            if int(match.group(1)) != record["lesson"] or int(match.group(2)) != record["level"]:
                report.error(
                    f"المعرّف {passage_id} لا يطابق الدرس {ar(record['lesson'])} "
                    f"والمستوى {ar(record['level'])}",
                    where,
                )
        if passage_id in passage_ids:
            report.error(f"معرّف قطعة مكرر: {passage_id}", where)
        else:
            passage_ids[passage_id] = where

    if passage.get("lesson") != record["lesson"]:
        report.error("lesson في القطعة لا يطابق ملفها", where)
    if passage.get("level") != record["level"]:
        report.error("level في القطعة لا يطابق ملفها", where)

    text = passage.get("text")
    if not isinstance(text, str) or not text.strip():
        report.error("نص القطعة مطلوب", where)
        text = ""
    else:
        _check_diacritics(text, report, where, "نص القطعة")
        key = normalized_text(text)
        if key in passage_texts:
            report.error(f"نص قطعة مكرر (سبق في {passage_texts[key]})", where)
        else:
            passage_texts[key] = where

        rules = LEVEL_RULES[record["level"]]
        words = word_count(text)
        low, high = rules["words"]
        if words < low or words > high:
            report.warn(
                f"طول القطعة {ar(words)} كلمة، والمستوى {ar(record['level'])} "
                f"يستحب فيه {ar(low)}–{ar(high)}",
                where,
            )
        sentences = sentence_count(text)
        low, high = rules["sentences"]
        if sentences < low or sentences > high:
            report.warn(
                f"عدد الجمل {ar(sentences)}، والمستوى {ar(record['level'])} "
                f"يستحب فيه {ar(low)}–{ar(high)}",
                where,
            )

    source = passage.get("source")
    if not isinstance(source, str) or not source.strip():
        report.warn("source مفيد لتصنيف القطعة (حكم، موقف، طبيعة…) وهو مفقود", where)

    questions = passage.get("questions")
    if not isinstance(questions, list) or not questions:
        report.error("كل قطعة تحتاج سؤالًا واحدًا على الأقل", where)
        return 0

    rules = LEVEL_RULES[record["level"]]
    low, high = rules["questions"]
    if not low <= len(questions) <= high:
        report.warn(
            f"عدد الأسئلة {ar(len(questions))}، والمستوى {ar(record['level'])} "
            f"يستحب فيه {ar(low)}–{ar(high)}",
            where,
        )

    seen_question_ids: set[str] = set()
    seen_types: set[str] = set()
    valid = 0
    for question_index, question in enumerate(questions, start=1):
        question_where = f"{where} · السؤال {ar(question_index)}"
        if not isinstance(question, dict):
            report.error("السؤال يجب أن يكون كائنًا", question_where)
            continue

        question_id = question.get("id")
        if not isinstance(question_id, str) or not question_id.strip():
            report.error("معرّف السؤال مطلوب (q1، q2…)", question_where)
        else:
            if question_id in seen_question_ids:
                report.error(f"معرّف سؤال مكرر داخل القطعة: {question_id}", question_where)
            seen_question_ids.add(question_id)
            if not re.fullmatch(r"q\d+", question_id):
                report.warn(f"يُستحب أن يكون المعرّف بصيغة q1: {question_id}", question_where)

        question_type = question.get("type")
        if question_type not in QUESTION_TYPES:
            report.error(f"نوع سؤال غير مدعوم: {question_type!r}", question_where)

        prompt = question.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            report.error("نص السؤال مطلوب", question_where)
        else:
            _check_diacritics(prompt, report, question_where, "نص السؤال", missing="warning")

        explain = question.get("explain")
        if not isinstance(explain, str) or not explain.strip():
            report.error("تفسير الإجابة مطلوب", question_where)

        answer = question.get("answer")
        if question_type == "tap":
            if not isinstance(answer, str) or not answer.strip():
                report.error("إجابة tap يجب أن تكون كلمة موجودة في النص", question_where)
            elif text:
                occurrences = tap_occurrences(text, answer)
                if occurrences != 1:
                    report.error(
                        f"كلمة tap «{snippet(answer, 24)}» تظهر {ar(occurrences)} مرة "
                        "بعد تجريد التشكيل (المطلوب مرة واحدة)",
                        question_where,
                    )
        elif question_type in ("mcq", "fill", "transform", "parse", "correct"):
            options = question.get("options")
            if not isinstance(options, list) or len(options) < 2:
                report.error("السؤال يحتاج خيارين على الأقل", question_where)
                options = []
            else:
                for option in options:
                    if not isinstance(option, str) or not option.strip():
                        report.error("خيار فارغ أو غير نصي", question_where)
                if len(set(options)) != len(options):
                    report.warn("خيارات مكررة داخل السؤال", question_where)
                if len(options) > 6:
                    report.warn(f"عدد الخيارات كبير ({ar(len(options))})", question_where)
            if not isinstance(answer, int) or isinstance(answer, bool):
                report.error("answer يجب أن يكون رقم الخيار الصحيح (يبدأ من صفر)", question_where)
            elif options and not 0 <= answer < len(options):
                report.error(
                    f"answer={ar(answer)} خارج نطاق الخيارات (٠–{ar(len(options) - 1)})",
                    question_where,
                )
            if question_type == "parse":
                word = question.get("word")
                if word is not None:
                    if not isinstance(word, str) or not word.strip():
                        report.error("حقل word في سؤال parse لا يكون فارغًا", question_where)
                    elif text and not contains_words(text, word):
                        report.warn(
                            f"كلمة parse «{snippet(word, 24)}» لا تظهر في نص القطعة",
                            question_where,
                        )
            if question_type == "correct":
                wrong = question.get("wrong")
                if wrong is not None:
                    if not isinstance(wrong, str) or not wrong.strip():
                        report.error("حقل wrong في سؤال correct لا يكون فارغًا", question_where)
                    elif text and not contains_words(text, wrong):
                        report.warn(
                            f"كلمة correct «{snippet(wrong, 24)}» لا تظهر في نص القطعة",
                            question_where,
                        )

        if isinstance(question_type, str) and question_type in questions_by_type:
            valid += 1
            seen_types.add(question_type)
            questions_by_type[question_type] += 1

    required_types = LEVEL_REQUIRED_TYPES.get(record["level"], ())
    missing_types = [item for item in required_types if item not in seen_types]
    if missing_types:
        report.warn(
            f"المستوى {ar(record['level'])} يحتاج أسئلة من النوع: "
            + "، ".join(missing_types)
            + " (انظر plan v2.md البند ٨)",
            where,
        )

    return valid


# ---------------------------------------------------------------------------
# فحص قوالب الاختبارات
# ---------------------------------------------------------------------------


def load_exams(report: Report) -> dict | None:
    """يقرأ content/exams/exams.json ويعيد الكائن أو None."""
    data, problem = read_json(EXAMS_FILE)
    if problem:
        report.add("warning" if problem == "الملف غير موجود" else "error", problem, rel(EXAMS_FILE))
        return None
    if not isinstance(data, dict):
        report.error("ملف الاختبارات يجب أن يكون كائنًا فيه templates", rel(EXAMS_FILE))
        return None
    schema = data.get("schema")
    if schema != SCHEMA_EXAMS:
        report.warn(
            f"مخطط ملف الاختبارات {schema!r} والمتوقع {SCHEMA_EXAMS!r}", rel(EXAMS_FILE)
        )
    return data


def validate_exams(
    data: dict | None,
    report: Report,
    summary: dict,
    require_exams: bool = False,
) -> None:
    """يتحقق من قوالب الاختبارات الثمانية (plan v2.md البندان ٦.٣ و٩)."""
    summary["exams_total"] = 0
    summary["exam_kinds_present"] = []

    if data is None:
        if require_exams:
            report.error(
                "ملف قوالب الاختبارات مطلوب: content/exams/exams.json", rel(EXAMS_FILE)
            )
        return

    templates = data.get("templates")
    if not isinstance(templates, list) or not templates:
        report.error("الحقل templates مطلوب وقائمة غير فارغة", rel(EXAMS_FILE))
        return

    seen_ids: dict[str, str] = {}
    kinds: list[str] = []
    for index, template in enumerate(templates, start=1):
        where = f"{rel(EXAMS_FILE)} · القالب {ar(index)}"
        if not isinstance(template, dict):
            report.error("قالب الاختبار يجب أن يكون كائنًا", where)
            continue

        template_id = template.get("id")
        if not isinstance(template_id, str) or not re.fullmatch(r"exam-[a-z0-9-]+", template_id):
            report.error(f"معرّف قالب غير صحيح: {template_id!r} (المطلوب exam-…)", where)
        else:
            where = f"{rel(EXAMS_FILE)} · {template_id}"
            if template_id in seen_ids:
                report.error(f"معرّف قالب مكرر: {template_id}", where)
            else:
                seen_ids[template_id] = where

        kind = template.get("kind")
        spec = EXAM_KINDS.get(kind) if isinstance(kind, str) else None
        if spec is None:
            report.error(f"نوع اختبار غير معروف: {kind!r}", where)
            continue
        kinds.append(kind)

        title = template.get("title")
        if not isinstance(title, str) or not title.strip():
            report.error("عنوان الاختبار مطلوب", where)
        note = template.get("note")
        if note is not None and (not isinstance(note, str) or not note.strip()):
            report.error("note إذا وُجد لا يكون فارغًا", where)

        scope = template.get("scope")
        if scope not in EXAM_SCOPES:
            report.error(f"scope غير معروف: {scope!r} (المسموح: {'، '.join(EXAM_SCOPES)})", where)
        elif scope != spec["scope"]:
            report.error(
                f"scope «{scope}» لا يناسب النوع «{spec['label']}» "
                f"(المطلوب {spec['scope']})",
                where,
            )

        levels = template.get("levels")
        if not isinstance(levels, list) or not levels:
            report.error("levels مطلوبة وقائمة غير فارغة", where)
        else:
            for level in levels:
                if not isinstance(level, int) or isinstance(level, bool) or level not in LEVELS:
                    report.error(f"مستوى خارج النطاق ١–٧: {level!r}", where)
            if len(set(levels)) != len(levels):
                report.warn("مستويات مكررة في levels", where)

        lessons = template.get("lessons")
        if not isinstance(lessons, list):
            report.error("lessons مطلوبة كقائمة (وتكون فارغة إن اختيرت وقت التشغيل)", where)
            lessons = []
        for lesson_id in lessons:
            if (
                not isinstance(lesson_id, int)
                or isinstance(lesson_id, bool)
                or not 1 <= lesson_id <= LESSON_COUNT
            ):
                report.error(f"معرّف درس غير صالح في lessons: {lesson_id!r}", where)
        if len(set(lessons)) != len(lessons):
            report.error("معرّفات دروس مكررة في lessons", where)
        if scope == "lessons" and not lessons:
            report.error("اختبار القسم يحتاج lessons صريحة", where)
        if scope in ("lesson", "selection", "all-ready", "mistakes", "daily") and lessons:
            report.error(f"scope «{scope}» لا يحدد lessons مسبقًا", where)

        questions = template.get("questions")
        allowed = spec["questions"]
        if allowed is None and scope == "mistakes":
            if not isinstance(questions, int) or isinstance(questions, bool) or questions != 0:
                report.error("مراجعة الأخطاء تُعرَّف بـquestions=0 (كل الأخطاء)", where)
        elif not isinstance(questions, int) or isinstance(questions, bool) or questions not in allowed:
            report.error(
                f"questions={questions!r} غير مسموح لهذا النوع "
                f"(المسموح: {'، '.join(ar(item) for item in sorted(allowed))})",
                where,
            )

        minutes = template.get("minutes")
        if not isinstance(minutes, int) or isinstance(minutes, bool) or minutes not in spec["minutes"]:
            report.error(
                f"minutes={minutes!r} غير مسموح لهذا النوع "
                f"(المسموح: {'، '.join(ar(item) for item in sorted(spec['minutes']))})",
                where,
            )

        pass_percent = template.get("passPercent")
        if spec["passPercent"] is None:
            if pass_percent is not None:
                report.error("هذا النوع بلا نسبة نجاح، وpassPercent يجب أن يكون null", where)
        elif pass_percent != spec["passPercent"]:
            report.error(
                f"passPercent يجب أن يكون {ar(spec['passPercent'])}% لهذا النوع", where
            )

        weights = template.get("weights")
        if not isinstance(weights, dict):
            report.error("weights مطلوبة (easy/medium/hard)", where)
        else:
            extra = [key for key in weights if key not in EXAM_WEIGHTS]
            if extra:
                report.error("مفاتيح غير معروفة في weights: " + "، ".join(extra), where)
            values = []
            for key in EXAM_WEIGHTS:
                value = weights.get(key)
                if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 100:
                    report.error(f"وزن غير صالح في weights.{key}: {value!r}", where)
                else:
                    values.append(value)
            if len(values) == len(EXAM_WEIGHTS) and sum(values) != 100:
                report.error(f"مجموع أوزان الصعوبة يجب أن يكون ١٠٠، والموجود {ar(sum(values))}", where)

        if template.get("feedback") is not False:
            report.error("feedback يجب أن يكون false: لا تغذية راجعة أثناء الاختبار", where)

        min_per_lesson = template.get("minPerLesson", EXAM_MIN_PER_LESSON)
        if not isinstance(min_per_lesson, int) or isinstance(min_per_lesson, bool) or min_per_lesson < 0:
            report.error("minPerLesson يجب أن يكون عددًا غير سالب", where)
        elif scope == "lessons" and isinstance(questions, int) and not isinstance(questions, bool):
            needed = min_per_lesson * len(lessons)
            if needed > questions:
                report.error(
                    f"التغطية مستحيلة: {ar(len(lessons))} درسًا × {ar(min_per_lesson)} "
                    f"سؤالًا = {ar(needed)}، والأسئلة {ar(questions)}",
                    where,
                )

        max_lessons = template.get("maxLessons")
        if max_lessons is not None:
            if (
                not isinstance(max_lessons, int)
                or isinstance(max_lessons, bool)
                or not 1 <= max_lessons <= LESSON_COUNT
            ):
                report.error(f"maxLessons غير صالح: {max_lessons!r}", where)
            elif scope == "all-ready" and isinstance(questions, int) and not isinstance(questions, bool):
                if min_per_lesson * max_lessons > questions:
                    report.error(
                        f"maxLessons={ar(max_lessons)} يفوق ما تحمله "
                        f"{ar(questions)} سؤالًا مع حد أدنى {ar(min_per_lesson)} لكل درس",
                        where,
                    )

    summary["exams_total"] = len(seen_ids)
    summary["exam_kinds_present"] = sorted(set(kinds))
    missing_kinds = [kind for kind in EXAM_KINDS if kind not in set(kinds)]
    if missing_kinds:
        message = "أنواع اختبارات بلا قالب: " + "، ".join(
            EXAM_KINDS[kind]["label"] for kind in missing_kinds
        )
        if require_exams:
            report.error(message, rel(EXAMS_FILE))
        else:
            report.warn(message + " (استخدم --require-exams لاعتباره خطأ)", rel(EXAMS_FILE))


# ---------------------------------------------------------------------------
# الفحص الكامل
# ---------------------------------------------------------------------------


def validate_content(
    strict: bool = False,
    require_passages: bool = False,
    require_exams: bool = False,
) -> tuple[Report, dict]:
    report = Report()
    summary: dict = {
        "lessons_total": 0,
        "lessons_ready": 0,
        "lessons_pending": 0,
        "examples_total": 0,
        "passages_total": 0,
        "passages_expected": 0,
        "lessons_with_complete_bank": 0,
        "questions_total": 0,
        "questions_by_type": {question_type: 0 for question_type in QUESTION_TYPES},
        "passages_by_lesson_level": {},
        "section_counts": {},
        "exams_total": 0,
        "exam_kinds_present": [],
    }

    lessons = load_lessons(report)
    validate_lessons(lessons, report, summary)
    records = collect_passage_files(report)
    validate_passages(lessons, records, report, summary, require_passages)
    validate_exams(load_exams(report), report, summary, require_exams)

    if strict:
        report.promote_warnings()
    return report, summary


# ---------------------------------------------------------------------------
# التوليد
# ---------------------------------------------------------------------------


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def content_files() -> list[Path]:
    """ملفات المحتوى التي تدخل في البناء."""
    paths: list[Path] = []
    if LESSONS_FILE.exists():
        paths.append(LESSONS_FILE)
    if PASSAGES_DIR.exists():
        paths.extend(sorted(PASSAGES_DIR.glob("L*/level*.json")))
    if EXAMS_FILE.exists():
        paths.append(EXAMS_FILE)
    return paths


def content_timestamp() -> str:
    """وقت آخر تعديل على المحتوى.

    يُستخدم وقتًا للبناء حتى تكون المخرجات ثابتة وقابلة للمقارنة في --check،
    بدل وقت التشغيل المتغير في كل مرة.
    """
    paths = content_files()
    if not paths:
        return now_iso()
    latest = max(path.stat().st_mtime for path in paths)
    return datetime.fromtimestamp(latest, timezone.utc).replace(microsecond=0).isoformat()


def content_hash() -> str:
    """بصمة محتوى الدروس والقطع، لتحديد ما إذا كانت data/ بحاجة لإعادة بناء."""
    digest = hashlib.sha256()
    paths = content_files()
    for path in paths:
        digest.update(rel(path).encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def js_value(value) -> str:
    """JSON آمن للاستخدام داخل ملف JavaScript."""
    raw = json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=False)
    return raw.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def level_meta() -> list[dict]:
    """بيانات سلّم المستويات السبعة للواجهة: لون ورمز ونص وحدود وتركيز الأسئلة."""
    meta = []
    for level in LEVELS:
        spec = LEVEL_SPECS[level]
        meta.append(
            {
                "level": level,
                "name": spec["name"],
                "symbol": spec["symbol"],
                "tone": spec["tone"],
                "tagline": spec["tagline"],
                "words": list(spec["words"]),
                "sentences": list(spec["sentences"]),
                "questions": spec["questions"],
                "focus": list(spec["focus"]),
                "gate": LEVEL_GATES.get(level),
            }
        )
    return meta


def exam_kinds_meta() -> list[dict]:
    """قواعد الأنواع الثمانية للاختبارات كما في plan v2.md البند ٩."""
    meta = []
    for kind, spec in EXAM_KINDS.items():
        meta.append(
            {
                "kind": kind,
                "label": spec["label"],
                "scope": spec["scope"],
                "questions": sorted(spec["questions"]) if spec["questions"] else [],
                "allQuestions": spec["questions"] is None,
                "minutes": sorted(spec["minutes"]),
                "passPercent": spec["passPercent"],
                "records": spec["records"],
                "unlockLevel": spec["unlockLevel"],
            }
        )
    return meta


def lesson_counts(passages_by_lesson: dict[int, dict[int, list]]) -> dict[int, dict]:
    counts: dict[int, dict] = {}
    for lesson_id, levels in passages_by_lesson.items():
        passages = sum(len(items) for items in levels.values())
        questions = sum(
            len(passage.get("questions") or [])
            for items in levels.values()
            for passage in items
            if isinstance(passage, dict)
        )
        by_level = {}
        for level in LEVELS:
            items = levels.get(level) or []
            by_level[str(level)] = {
                "passages": len(items),
                "questions": sum(
                    len(passage.get("questions") or [])
                    for passage in items
                    if isinstance(passage, dict)
                ),
            }
        counts[lesson_id] = {
            "passages": passages,
            "questions": questions,
            "levels": sorted(level for level, items in levels.items() if items),
            "byLevel": by_level,
        }
    return counts


def load_passage_bundles() -> dict[int, dict[int, list]]:
    """يقرأ القطع ويجمعها: {lesson_id: {level: [passages]}}"""
    bundles: dict[int, dict[int, list]] = {}
    for record in collect_passage_files(Report()):
        data = record["data"]
        if not isinstance(data, dict):
            continue
        passages = data.get("passages")
        if not isinstance(passages, list):
            continue
        bundles.setdefault(record["lesson"], {})[record["level"]] = passages
    return bundles


def json_safe_summary(summary: dict) -> dict:
    """يحوّل ملخص الفحص إلى JSON صالح (مفاتيح الإحصاء المركبة تصير نصوصًا)."""
    clean: dict = {}
    for key, value in summary.items():
        if key == "passages_by_lesson_level":
            clean[key] = {
                f"L{lesson:02d}-L{level}": count for (lesson, level), count in value.items()
            }
        else:
            clean[key] = value
    return clean


def format_report(report: Report, summary: dict, verbose: bool = True) -> str:
    """تقرير عربي منسّق للطرفية."""
    lines: list[str] = []
    lines.append("تقرير فحص المحتوى")
    lines.append("=" * 46)
    lines.append(
        f"الدروس: {ar(summary['lessons_total'])} · "
        f"جاهزة: {ar(summary['lessons_ready'])} · "
        f"قيد الإعداد: {ar(summary['lessons_pending'])}"
    )
    if summary["lessons_total"]:
        lines.append(
            f"الأمثلة المعربة: {ar(summary['examples_total'])} · "
            f"القطع: {ar(summary['passages_total'])} · "
            f"الأسئلة: {ar(summary['questions_total'])}"
        )
        by_type = summary["questions_by_type"]
        lines.append(
            "الأسئلة حسب النوع: "
            + " · ".join(f"{name}: {ar(count)}" for name, count in by_type.items())
        )
        expected = summary.get("passages_expected", 0)
        if expected:
            lines.append(
                f"بنك القطع المتوقع للدروس الجاهزة (٧ مستويات × {ar(PASSAGES_PER_LEVEL)}): "
                f"{ar(expected)} قطعة، الموجود {ar(summary['passages_total'])}، "
                f"ودروس مكتملة البنك: {ar(summary.get('lessons_with_complete_bank', 0))}"
                f"/{ar(summary['lessons_ready'])}"
            )
        lines.append(
            f"قوالب الاختبارات: {ar(summary.get('exams_total', 0))} · "
            f"الأنواع الموجودة: {ar(len(summary.get('exam_kinds_present', [])))}/"
            f"{ar(len(EXAM_KINDS))}"
        )
        if summary["section_counts"]:
            lines.append(
                "توزيع الدروس على الأقسام: "
                + "، ".join(
                    f"{section['name']} {ar(summary['section_counts'].get(section['id'], 0))}"
                    for section in SECTIONS
                )
            )

    for title, items in (
        ("أخطاء", report.errors),
        ("تحذيرات", report.warnings),
        ("ملاحظات", report.notices),
    ):
        if not items:
            continue
        if not verbose and title != "أخطاء":
            lines.append(f"{title}: {ar(len(items))}")
            continue
        lines.append("")
        lines.append(f"{title} ({ar(len(items))})")
        lines.append("-" * 46)
        for item in items:
            prefix = f"[{item.where}] " if item.where else ""
            lines.append(f"• {prefix}{item.message}")

    lines.append("")
    if report.ok:
        lines.append("النتيجة: المحتوى سليم ✔")
    else:
        lines.append(f"النتيجة: فشل الفحص بـ{ar(len(report.errors))} خطأ ✘")
    return "\n".join(lines)
