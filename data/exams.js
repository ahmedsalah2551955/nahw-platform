/* ملف مولّد آليًا بواسطة tools/build_data.py — لا تعدّله يدويًا. */
window.NahwData = window.NahwData || {};
window.NahwData.exams = {
  "schema": "nahw.exams/2",
  "kinds": [
    {
      "kind": "quick",
      "label": "تدريب سريع",
      "scope": "lesson",
      "questions": [
        5
      ],
      "allQuestions": false,
      "minutes": [
        0
      ],
      "passPercent": null,
      "records": {
        "result": false,
        "mistakes": false,
        "streak": true,
        "crown": false
      },
      "unlockLevel": false
    },
    {
      "kind": "level",
      "label": "اختبار المستوى",
      "scope": "lesson",
      "questions": [
        10
      ],
      "allQuestions": false,
      "minutes": [
        10
      ],
      "passPercent": 70,
      "records": {
        "result": true,
        "mistakes": true,
        "streak": false,
        "crown": false
      },
      "unlockLevel": true
    },
    {
      "kind": "lesson",
      "label": "اختبار الدرس الشامل",
      "scope": "lesson",
      "questions": [
        20
      ],
      "allQuestions": false,
      "minutes": [
        20
      ],
      "passPercent": 70,
      "records": {
        "result": true,
        "mistakes": true,
        "streak": false,
        "crown": true
      },
      "unlockLevel": false
    },
    {
      "kind": "section",
      "label": "اختبار القسم",
      "scope": "lessons",
      "questions": [
        25
      ],
      "allQuestions": false,
      "minutes": [
        25
      ],
      "passPercent": 65,
      "records": {
        "result": true,
        "mistakes": true,
        "streak": false,
        "crown": false
      },
      "unlockLevel": false
    },
    {
      "kind": "mixed",
      "label": "الاختبار المختلط",
      "scope": "selection",
      "questions": [
        10,
        20,
        30
      ],
      "allQuestions": false,
      "minutes": [
        0,
        10,
        20,
        30
      ],
      "passPercent": 60,
      "records": {
        "result": true,
        "mistakes": true,
        "streak": false,
        "crown": false
      },
      "unlockLevel": false
    },
    {
      "kind": "final",
      "label": "الاختبار النهائي (محاكاة)",
      "scope": "all-ready",
      "questions": [
        40
      ],
      "allQuestions": false,
      "minutes": [
        60
      ],
      "passPercent": 60,
      "records": {
        "result": true,
        "mistakes": true,
        "streak": false,
        "crown": false
      },
      "unlockLevel": false
    },
    {
      "kind": "mistakes",
      "label": "مراجعة الأخطاء",
      "scope": "mistakes",
      "questions": [],
      "allQuestions": true,
      "minutes": [
        0
      ],
      "passPercent": null,
      "records": {
        "result": false,
        "mistakes": true,
        "streak": true,
        "crown": false
      },
      "unlockLevel": false
    },
    {
      "kind": "daily",
      "label": "تحدي اليوم",
      "scope": "daily",
      "questions": [
        7
      ],
      "allQuestions": false,
      "minutes": [
        5
      ],
      "passPercent": 50,
      "records": {
        "result": false,
        "mistakes": false,
        "streak": true,
        "crown": false
      },
      "unlockLevel": false
    }
  ],
  "templates": [
    {
      "id": "exam-quick",
      "kind": "quick",
      "scope": "lesson",
      "title": "تدريب سريع",
      "note": "خمسة أسئلة من درس واحد بلا مؤقت، لا تفتح مستوى ولا تُسجَّل في سجل النتائج.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 5,
      "minutes": 0,
      "passPercent": null,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-level",
      "kind": "level",
      "scope": "lesson",
      "title": "اختبار المستوى",
      "note": "عشرة أسئلة من مستوى واحد بعد إتمام تدريبه؛ النجاح ٧٠٪ يفتح المستوى التالي.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 10,
      "minutes": 10,
      "passPercent": 70,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-lesson",
      "kind": "lesson",
      "scope": "lesson",
      "title": "اختبار الدرس الشامل",
      "note": "عشرون سؤالًا من مستويات الدرس السبعة بعد اجتياز ثلاثة مستويات؛ النجاح يمنح التاج.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 20,
      "minutes": 20,
      "passPercent": 70,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-basics",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار الأساسيات",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: الأساسيات.",
      "lessons": [
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-marfuat",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار المرفوعات",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: المرفوعات.",
      "lessons": [
        11,
        12,
        13,
        14
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-nawasikh",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار النواسخ",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: النواسخ.",
      "lessons": [
        15,
        16,
        17,
        18,
        19
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-mansubat",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار المنصوبات",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: المنصوبات.",
      "lessons": [
        20,
        21,
        22,
        23,
        24,
        25,
        26,
        27,
        28
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-majrurat",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار المجرورات",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: المجرورات.",
      "lessons": [
        29,
        30
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-subsidiary",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار العلامات الفرعية",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: العلامات الفرعية.",
      "lessons": [
        31,
        32,
        33,
        34,
        35,
        36
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-tawabi",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار التوابع",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: التوابع.",
      "lessons": [
        37,
        38,
        39,
        40
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-verbs",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار إعراب الفعل والأساليب",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: إعراب الفعل والأساليب.",
      "lessons": [
        41,
        42,
        43,
        44,
        45,
        46,
        47,
        48
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-section-derivatives",
      "kind": "section",
      "scope": "lessons",
      "title": "اختبار المشتقات",
      "note": "أسئلة قسم كامل بعد إتقان درسين فيه؛ ٢٥ سؤالًا في ٢٥ دقيقة، والنجاح ٦٥٪. القسم: المشتقات.",
      "lessons": [
        49,
        50,
        51,
        52,
        53
      ],
      "levels": [
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 25,
      "minutes": 25,
      "passPercent": 65,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-mixed",
      "kind": "mixed",
      "scope": "selection",
      "title": "الاختبار المختلط",
      "note": "الطالب يختار الدروس والمستوى والعدد والمؤقت؛ النجاح ٦٠٪.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 10,
      "minutes": 0,
      "passPercent": 60,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    },
    {
      "id": "exam-final",
      "kind": "final",
      "scope": "all-ready",
      "title": "الاختبار النهائي (محاكاة)",
      "note": "٤٠ سؤالًا في ٦٠ دقيقة من الدروس المتقنة بعد ٢٠ درسًا، مع شهادة داخلية.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 40,
      "minutes": 60,
      "passPercent": 60,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2,
      "maxLessons": 20
    },
    {
      "id": "exam-mistakes",
      "kind": "mistakes",
      "scope": "mistakes",
      "title": "مراجعة الأخطاء",
      "note": "كل الأخطاء المحفوظة بلا مؤقت، ويُزال الخطأ عند الإصابة.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 0,
      "minutes": 0,
      "passPercent": null,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 1
    },
    {
      "id": "exam-daily",
      "kind": "daily",
      "scope": "daily",
      "title": "تحدي اليوم",
      "note": "سبعة أسئلة في خمس دقائق؛ النجاح ٥٠٪ مع نقاط وسلسلة يومية.",
      "lessons": [],
      "levels": [
        1,
        2,
        3,
        4,
        5,
        6,
        7
      ],
      "questions": 7,
      "minutes": 5,
      "passPercent": 50,
      "weights": {
        "easy": 30,
        "medium": 40,
        "hard": 30
      },
      "feedback": false,
      "minPerLesson": 2
    }
  ]
};
