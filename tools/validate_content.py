#!/usr/bin/env python3
"""validate_content.py — فحص محتوى منصة النحو.

    python3 tools/validate_content.py
    python3 tools/validate_content.py --strict
    python3 tools/validate_content.py --require-passages
    python3 tools/validate_content.py --json

يعيد ٠ عند النجاح، و١ عند وجود أخطاء (أو تحذيرات مع --strict).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lib as C  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="validate_content.py",
        description="فحص دروس content/lessons.json وقطع content/passages.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="اعتبار كل تحذير خطأً يمنع البناء",
    )
    parser.add_argument(
        "--require-passages",
        action="store_true",
        help="اعتبار نقص بنك القطع (١٠ لكل مستوى من ١ إلى ٧) خطأً",
    )
    parser.add_argument(
        "--require-exams",
        action="store_true",
        help="اعتبار غياب قالب لأي نوع من أنواع الاختبارات الثمانية خطأً",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="إخفاء التحذيرات والملاحظات، وعرض الأخطاء فقط",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="إخراج النتيجة بصيغة JSON بدل التقرير العربي",
    )
    args = parser.parse_args(argv)

    report, summary = C.validate_content(
        strict=args.strict,
        require_passages=args.require_passages,
        require_exams=args.require_exams,
    )

    if args.json:
        payload = {
            "ok": report.ok,
            "summary": C.json_safe_summary(summary),
            "errors": [
                {"where": item.where, "message": item.message} for item in report.errors
            ],
            "warnings": [
                {"where": item.where, "message": item.message} for item in report.warnings
            ],
            "notices": [
                {"where": item.where, "message": item.message} for item in report.notices
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(C.format_report(report, summary, verbose=not args.quiet))

    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
