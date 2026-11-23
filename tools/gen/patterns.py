"""patterns.py — جمل نموذجية (أُطر) لبناء القطع والأمثلة والأسئلة.

كل إطار قائمة كلمات: كلمات حرفية مشكولة بعلامتها، وخانات يملؤها المعجم.
الخانة تعرف موقعها الإعرابي وحالتها، فيُشتق التشكيل وعلامة الإعراب آليًا.
`focus` = الدروس التي يُعدّ الإطار شرحًا لها، و`targets` = المفاتيح التي تُبنى عليها الأسئلة.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Pattern:
    pid: str
    tokens: tuple
    focus: tuple
    targets: tuple = ()
    dual: tuple | None = None
    tail: str = "."


# ---------------------------------------------------------------------------
# بناة الكلمات والخانات
# ---------------------------------------------------------------------------


def lit(word: str, role: str, sign: str, pos: str, case: str | None = None,
        sign_key: str | None = None, key: str | None = None, tag: str | None = None) -> dict:
    return {
        "kind": "lit",
        "word": word,
        "role": role,
        "sign": sign,
        "pos": pos,
        "case": case,
        "sign_key": sign_key,
        "key": key,
        "tag": tag,
    }


def choice(key: str, options: list[dict], role: str | None = None, tag: str | None = None) -> dict:
    return {"kind": "choice", "key": key, "options": options, "role": role, "tag": tag}


def phrase(key: str, options: list[list[dict]], tag: str | None = None) -> dict:
    return {"kind": "phrase", "key": key, "options": options, "tag": tag}


def noun(key: str, role: str, case: str, pool: str = "thing", definite: bool = True,
         number: str = "sg", gender: str = "any", only: tuple | None = None,
         tag: str | None = None) -> dict:
    return {
        "kind": "noun",
        "key": key,
        "role": role,
        "case": case,
        "pos": "اسم",
        "pool": pool,
        "definite": definite,
        "number": number,
        "gender": gender,
        "only": only,
        "tag": tag,
    }


def mudhaf(key: str, role: str, case: str, pool: str = "thing",
           number: str = "sg", gender: str = "any", only: tuple | None = None) -> dict:
    return {
        "kind": "mudhaf",
        "key": key,
        "role": role,
        "case": case,
        "pos": "اسم",
        "pool": pool,
        "definite": False,
        "number": number,
        "gender": gender,
        "only": only,
        "tag": None,
    }


def la_noun(key: str, role: str = "اسم لا", only: tuple | None = None) -> dict:
    return {
        "kind": "noun_la",
        "key": key,
        "role": role,
        "case": "acc",
        "pos": "اسم",
        "pool": "person",
        "definite": False,
        "number": "sg",
        "gender": "any",
        "only": only,
        "tag": None,
    }


def adj(key: str, role: str, case: str, pool: str = "thing", definite: bool = False,
        gender: str = "agree", number: str = "sing", only: tuple | None = None,
        tag: str | None = None) -> dict:
    return {
        "kind": "adj",
        "key": key,
        "role": role,
        "case": case,
        "pos": "اسم",
        "pool": pool,
        "definite": definite,
        "number": number,
        "gender": gender,
        "only": only,
        "tag": tag,
    }


# كلمات حرفية متكررة
def harf(word: str, role: str = "حرف جر",
         sign: str = "مبني على السكون لا محل له من الإعراب.") -> dict:
    return lit(word, role, sign, "حرف")


def pres(word: str, role: str = "فعل مضارع", key: str | None = None,
         sign: str = "مرفوع وعلامة رفعه الضمة الظاهرة.") -> dict:
    return lit(word, role, sign, "فعل", "nom", "damma", key=key)


def past(word: str, sign: str = "مبني على الفتح لا محل له من الإعراب.",
         key: str | None = None) -> dict:
    return lit(word, "فعل ماض", sign, "فعل", key=key)


def past_ta(word: str) -> dict:
    return lit(
        word,
        "فعل ماض",
        "مبني على السكون لاتصاله بتاء الفاعل، والتاء ضمير متصل في محل رفع فاعل.",
        "فعل",
    )


def amr(word: str, sign: str = "مبني على السكون لا محل له من الإعراب.") -> dict:
    return lit(word, "فعل أمر", sign, "فعل")


def obj(word: str, role: str = "مفعول به") -> dict:
    return lit(word, role, "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")


def nom(word: str, role: str) -> dict:
    return lit(word, role, "مرفوع وعلامة رفعه الضمة الظاهرة.", "اسم", "nom", "damma")


def jar_noun(word: str, role: str = "اسم مجرور") -> dict:
    return lit(word, role, "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")


def jar_diptote(word: str, role: str = "اسم مجرور") -> dict:
    return lit(word, role,
               "مجرور وعلامة جره الفتحة نيابة عن الكسرة لأنه ممنوع من الصرف.",
               "اسم", "gen", "fatha")


# ---------------------------------------------------------------------------
# الأُطر — مرتبة بترقيم الدروس
# ---------------------------------------------------------------------------

PATTERNS = [
    # ١–٥ الأساسيات =========================================================
    Pattern(
        "P01-nominal",
        (
            noun("MUBTADA", "مبتدأ", "nom", "thing"),
            adj("NAT", "نعت", "nom", "thing", definite=True, gender="agree:MUBTADA",
                only=("jadid", "qadim", "kabir", "saghir", "jamil")),
            adj("KHABAR", "خبر", "nom", "thing", gender="agree:MUBTADA",
                only=("jadid", "qadim", "kabir", "saghir", "jamil", "mufid")),
        ),
        focus=(1, 2, 5, 10, 13, 14, 31),
        targets=("MUBTADA", "KHABAR"),
        dual=("MUBTADA", "NAT", "KHABAR"),
    ),
    Pattern(
        "P02-verbal",
        (
            pres("يَقْرَأُ"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m"),
            noun("MAFUL", "مفعول به", "acc", "thing",
                 only=("dars", "kitab", "qissa", "risala", "waqib", "sura")),
        ),
        focus=(1, 6, 10, 11, 20),
        targets=("FA3IL", "MAFUL"),
    ),
    Pattern(
        "P03-harf",
        (
            noun("MUBTADA", "مبتدأ", "nom", "thing"),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "place"),
        ),
        focus=(1, 4, 5, 10, 14, 30),
        targets=("MAJRUR",),
    ),
    Pattern(
        "P04-tanwin",
        (
            noun("MUBTADA", "مبتدأ", "nom", "thing", definite=False),
            adj("NAT", "نعت", "nom", "thing", gender="agree:MUBTADA",
                only=("jadid", "qadim", "kabir", "saghir")),
            adj("KHABAR", "خبر", "nom", "thing", gender="agree:MUBTADA",
                only=("jadid", "qadim", "kabir", "saghir", "mufid")),
        ),
        focus=(2,),
        targets=("MUBTADA",),
    ),
    Pattern(
        "P06-nida",
        (
            harf("يَا", "حرف نداء"),
            choice("MUNANDA", [
                lit("مُحَمَّدُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
                lit("عَلِيُّ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
                lit("خَالِدُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
                lit("طَالِبُ", "منادى", "مبني على الضم في محل نصب لأنه نكرة مقصودة.", "اسم"),
            ]),
            amr("اجْتَهِدْ"),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("3ilm", "3amal", "dars", "waqib")),
        ),
        focus=(2, 27),
        targets=("MAJRUR",),
    ),
    Pattern(
        "P07-idafa",
        (
            mudhaf("MUDHAF", "مبتدأ", "nom", "thing", only=("bab", "kitab", "dars")),
            noun("MUDHAF_ILAYH", "مضاف إليه", "gen", "person",
                 only=("talib", "mu3allim", "ab", "jar")),
            adj("KHABAR", "خبر", "nom", "thing", gender="agree"),
        ),
        focus=(2, 29),
        targets=("MUDHAF_ILAYH",),
    ),
    Pattern(
        "P08-qad",
        (lit("قَدْ", "حرف تحقيق", "مبني على السكون لا محل له من الإعراب.", "حرف"),
         past("نَجَحَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m")),
        focus=(3,),
        targets=("FA3IL",),
    ),
    Pattern(
        "P09-sawfa",
        (lit("سَوْفَ", "حرف استقبال", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
         pres("يَعُودُ"),
         noun("FA3IL", "فاعل", "nom", "person", gender="m",
              only=("musafir", "talib", "fallah", "tabib"))),
        focus=(3,),
        targets=("FA3IL",),
    ),
    Pattern(
        "P10-ta-tanith",
        (
            past("نَجَحَتْ", "مبني على الفتح، والتاء حرف تأنيث ساكن لا محل له من الإعراب."),
            choice("FA3IL", [
                lit("فَاطِمَةُ", "فاعل", "مرفوع وعلامة رفعه الضمة الظاهرة.", "اسم", "nom", "damma"),
                lit("عَائِشَةُ", "فاعل", "مرفوع وعلامة رفعه الضمة الظاهرة.", "اسم", "nom", "damma"),
                lit("مَرْيَمُ", "فاعل", "مرفوع وعلامة رفعه الضمة الظاهرة.", "اسم", "nom", "damma"),
                lit("سَلْمَى", "فاعل", "مرفوع وعلامة رفعه الضمة المقدرة على الألف.", "اسم", "nom", "damma"),
            ]),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("imtihan", "dars", "waqib", "3ilm")),
        ),
        focus=(3,),
        targets=("MAJRUR",),
    ),
    Pattern(
        "P11-ta-fail",
        (
            choice("FI3L", [
                past_ta("نَجَحْتُ"), past_ta("تَفَوَّقْتُ"), past_ta("أَحْسَنْتُ"),
            ]),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("imtihan", "dars", "waqib", "3ilm")),
        ),
        focus=(3,),
        targets=("MAJRUR",),
    ),
    Pattern(
        "P12-hal",
        (
            harf("هَلْ", "حرف استفهام"),
            past("حَضَرَ"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m",
                 only=("musafir", "jar", "tajir", "tabib", "talib", "mu3allim")),
        ),
        focus=(4, 47),
        targets=("FA3IL",),
        tail="؟",
    ),
    Pattern(
        "P13-min-ila",
        (
            harf("مِنَ"),
            noun("MIN", "اسم مجرور", "gen", "place",
                 only=("bayt", "madrasa", "qarya", "madina")),
            harf("إِلَى"),
            noun("ILA", "اسم مجرور", "gen", "place",
                 only=("madrasa", "masjid", "suq", "maktaba", "hadiqa")),
            noun("MUBTADA", "مبتدأ مؤخر", "nom", "thing", only=("tariq",)),
            adj("NA3T", "نعت", "nom", "thing", gender="agree:MUBTADA",
                only=("qasir", "tawil")),
        ),
        focus=(4, 30),
        targets=("MIN", "ILA"),
    ),
    Pattern(
        "P14-nominal-jumla",
        (
            noun("MUBTADA", "مبتدأ", "nom", "thing", only=("tair", "usfur")),
            adj("NAT", "نعت", "nom", "animal", definite=True, gender="agree",
                only=("jamil", "saghir", "sari3", "latif")),
            pres("يُغَرِّدُ", key="FI3L"),
        ),
        focus=(5, 14),
        targets=("MUBTADA",),
    ),
    Pattern(
        "P15-shibh",
        (
            noun("MUBTADA", "مبتدأ", "nom", "thing"),
            harf("عَلَى"),
            noun("MAJRUR", "اسم مجرور", "gen", "thing",
                 only=("maktab", "kursi", "lawh", "jidar")),
        ),
        focus=(5, 10, 14, 30),
        targets=("MUBTADA", "MAJRUR"),
    ),
    # ٦ الجملة الفعلية ======================================================
    Pattern(
        "P16-verbal-f",
        (
            pres("تَكْتُبُ"),
            noun("FA3IL", "فاعل", "nom", "person", gender="f",
                 only=("umm", "ukht", "mumarrida", "mu3allima")),
            noun("MAFUL", "مفعول به", "acc", "thing",
                 only=("dars", "risala", "qissa", "waqib")),
        ),
        focus=(6, 11, 20),
        targets=("FA3IL", "MAFUL"),
    ),
    Pattern(
        "P17-verbal-past",
        (
            past("فَتَحَ"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m",
                 only=("haris", "baia3", "najjar", "3amil", "shurti")),
            noun("MAFUL", "مفعول به", "acc", "thing", only=("bab", "nafidha", "haqiba")),
        ),
        focus=(6, 11, 20),
        targets=("FA3IL", "MAFUL"),
    ),
    # ٧ المفرد والمثنى والجمع ================================================
    Pattern(
        "P18-dual",
        (
            noun("MUBTADA", "مبتدأ", "nom", "person", number="dual", gender="m",
                 only=("talib", "mu3allim", "muhandis", "walad", "tabib", "tajir",
                       "fallah", "musafir")),
            adj("NAT", "نعت", "nom", "person", gender="m", number="dual", definite=True,
                only=("mujtahid", "nashit", "hadir")),
            adj("KHABAR", "خبر", "nom", "person", gender="m", number="dual",
                only=("mujtahid", "nashit", "hadir")),
        ),
        focus=(7, 31, 32),
        targets=("MUBTADA", "KHABAR"),
    ),
    Pattern(
        "P19-plural-m",
        (
            noun("MUBTADA", "مبتدأ", "nom", "person", number="pl", gender="m",
                 only=("mu3allimun", "muhandisun", "tullab", "fallahun", "3amilun", "tujjar")),
            adj("NAT", "نعت", "nom", "person", gender="m", number="pl", definite=True,
                only=("mujtahid", "nashit", "hadir")),
            adj("KHABAR", "خبر", "nom", "person", gender="m", number="pl",
                only=("mujtahid", "nashit", "hadir")),
        ),
        focus=(7, 31, 33),
        targets=("MUBTADA", "KHABAR"),
    ),
    Pattern(
        "P20-plural-f",
        (
            noun("MUBTADA", "مبتدأ", "nom", "person", number="pl", gender="f",
                 only=("mu3allimat", "talibat", "mumarridat")),
            adj("NAT", "نعت", "nom", "person", gender="f", number="pl", definite=True,
                only=("mujtahid", "nashit", "hadir")),
            adj("KHABAR", "خبر", "nom", "person", gender="f", number="pl",
                only=("mujtahid", "nashit", "hadir")),
        ),
        focus=(7, 31, 34),
        targets=("MUBTADA", "KHABAR"),
    ),
    # ٨–٩ الإعراب والبناء والمعرب والمبني ===================================
    Pattern(
        "P21-ism-ishara",
        (
            lit("هَذَا", "اسم إشارة", "مبني على السكون في محل رفع مبتدأ.", "اسم"),
            noun("KHABAR", "خبر", "nom", "thing", definite=False, gender="m",
                 only=("kitab", "qalam", "daftar", "lawh", "kursi", "hatif",
                       "miftah", "bab", "dars", "qissa", "risala", "sura")),
            adj("NAT", "نعت", "nom", "thing", gender="m", definite=False,
                only=("jadid", "kabir", "saghir", "jamil")),
        ),
        focus=(8, 9),
        targets=("KHABAR",),
    ),
    Pattern(
        "P22-damir",
        (
            lit("أَنَا", "ضمير منفصل", "مبني على السكون في محل رفع مبتدأ.", "اسم", key="DAMIR"),
            noun("KHABAR", "خبر", "nom", "person", definite=False, gender="m",
                 only=("talib", "mu3allim", "muhandis", "fallah", "tabib")),
            adj("NAT", "نعت", "nom", "person", gender="m",
                only=("mujtahid", "nashit", "muhadhdhab")),
        ),
        focus=(8, 9),
        targets=("DAMIR",),
    ),
    # ١٠ علامات الإعراب الأصلية =============================================
    Pattern(
        "P23-jazm",
        (
            lit("لَمْ", "حرف نفي وجزم", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            lit("يَكْتُبْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون.", "فعل", "jazm", "sukun",
                key="FI3L"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m"),
            noun("MAFUL", "مفعول به", "acc", "thing",
                 only=("dars", "risala", "qissa", "waqib")),
        ),
        focus=(10, 44),
        targets=("FI3L", "MAFUL"),
    ),
    # ١١ الفاعل =============================================================
    Pattern(
        "P24-fail-muakhkhar",
        (
            past("حَضَرَ"),
            harf("إِلَى"),
            noun("MAJRUR", "اسم مجرور", "gen", "place",
                 only=("madrasa", "hadiqa", "maktaba")),
            noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False,
                 only=("talib", "mu3allim", "jar", "musafir")),
        ),
        focus=(11,),
        targets=("FA3IL",),
    ),
    # ١٢ نائب الفاعل ========================================================
    Pattern(
        "P25-passive",
        (
            lit("كُتِبَ", "فعل ماض مبني للمجهول", "مبني على الفتح لا محل له من الإعراب.", "فعل"),
            noun("NAIB", "نائب فاعل", "nom", "thing",
                 only=("dars", "risala", "qissa", "waqib")),
            choice("ZARF", [
                obj("الْيَوْمَ", "مفعول فيه (ظرف زمان)"),
                obj("صَبَاحًا", "مفعول فيه (ظرف زمان)"),
                obj("مَسَاءً", "مفعول فيه (ظرف زمان)"),
                obj("لَيْلًا", "مفعول فيه (ظرف زمان)"),
            ]),
        ),
        focus=(12,),
        targets=("NAIB",),
    ),
    Pattern(
        "P26-passive-place",
        (
            lit("فُتِحَ", "فعل ماض مبني للمجهول", "مبني على الفتح لا محل له من الإعراب.", "فعل"),
            noun("NAIB", "نائب فاعل", "nom", "thing",
                 only=("bab", "nafidha", "haqiba", "maktab")),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "place",
                 only=("madrasa", "hadiqa", "qarya")),
        ),
        focus=(12,),
        targets=("NAIB",),
    ),
    # ١٣ المبتدأ ============================================================
    Pattern(
        "P27-mubtada-muakhkhar",
        (
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "thing",
                 only=("haqiba", "maktab", "fasl", "raf")),
            noun("MUBTADA", "مبتدأ مؤخر", "nom", "thing", definite=False,
                 only=("kitab", "qalam", "lawh", "daftar")),
        ),
        focus=(13,),
        targets=("MUBTADA",),
    ),
    # ١٥ كان وأخواتها =======================================================
    Pattern(
        "P28-kana",
        (
            past("كَانَ"),
            noun("ISM_KANA", "اسم كان", "nom", "person"),
            adj("KHABAR_KANA", "خبر كان", "acc", "person", gender="agree"),
        ),
        focus=(15,),
        targets=("ISM_KANA", "KHABAR_KANA"),
    ),
    Pattern(
        "P29-kana-place",
        (
            past("كَانَتِ", "مبني على الفتح، والتاء حرف تأنيث ساكن لا محل له من الإعراب."),
            noun("ISM_KANA", "اسم كان", "nom", "place", gender="f"),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "place",
                 only=("qarya", "madina", "hadiqa", "suq")),
        ),
        focus=(15,),
        targets=("ISM_KANA",),
    ),
    # ١٦ كاد وأخواتها =======================================================
    Pattern(
        "P30-kada",
        (
            past("كَادَ"),
            noun("ISM_KADA", "اسم كاد", "nom", "person", gender="m",
                 only=("musafir", "talib", "fallah", "tajir", "jar", "tabib",
                       "muhandis", "baia3", "najjar", "shurti")),
            choice("KHABAR_KADA", [
                pres("يَعُودُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
                pres("يَحْضُرُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
                pres("يَصِلُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
                pres("يَخْرُجُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
            ]),
        ),
        focus=(16,),
        targets=("ISM_KADA",),
    ),
    # ١٧ إن وأخواتها ========================================================
    Pattern(
        "P31-inna",
        (
            lit("إِنَّ", "حرف توكيد ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
            noun("ISM_INNA", "اسم إن", "acc", "abstract"),
            adj("KHABAR_INNA", "خبر إن", "nom", "abstract", gender="agree"),
        ),
        focus=(17,),
        targets=("ISM_INNA", "KHABAR_INNA"),
    ),
    Pattern(
        "P32-inna-person",
        (
            lit("إِنَّ", "حرف توكيد ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
            noun("ISM_INNA", "اسم إن", "acc", "person"),
            adj("KHABAR_INNA", "خبر إن", "nom", "person", gender="agree"),
        ),
        focus=(17,),
        targets=("ISM_INNA", "KHABAR_INNA"),
    ),
    # ١٨ لا النافية للجنس ===================================================
    Pattern(
        "P33-la-nafiya",
        (
            lit("لَا", "حرف نفي للنوع", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            la_noun("ISM_LA", only=("talib", "mu3allim", "walad", "fallah", "tabib",
                                    "tajir", "jar", "najjar", "baia3", "haris",
                                    "mudarris", "sayyad")),
            adj("KHABAR_LA", "خبر لا", "nom", "person", gender="agree",
                only=("kasul", "mujtahid", "nashit", "ghafil")),
        ),
        focus=(18,),
        targets=("ISM_LA", "KHABAR_LA"),
    ),
    # ١٩ ظن وأخواتها ========================================================
    Pattern(
        "P34-dhanna",
        (
            past_ta("ظَنَنْتُ"),
            noun("MAFUL_AWAL", "مفعول به أول", "acc", "thing",
                 only=("dars", "kitab", "risala", "waqib")),
            adj("MAFUL_THANI", "مفعول به ثان", "acc", "thing", gender="agree",
                only=("sahl", "mufid", "sa3b", "jamil", "muhimm")),
        ),
        focus=(19,),
        targets=("MAFUL_AWAL", "MAFUL_THANI"),
    ),
    # ٢١ المفعول المطلق =====================================================
    Pattern(
        "P35-mutlaq",
        (
            phrase("MASDAR_SENTENCE", [
                [past_ta("فَهِمْتُ"), obj("الدَّرْسَ"), obj("فَهْمًا", "مفعول مطلق")],
                [past_ta("حَفِظْتُ"), obj("الْقِصَّةَ"), obj("حِفْظًا", "مفعول مطلق")],
                [past_ta("قَرَأْتُ"), obj("الْكِتَابَ"), obj("قِرَاءَةً", "مفعول مطلق")],
                [past_ta("كَتَبْتُ"), obj("الرِّسَالَةَ"), obj("كِتَابَةً", "مفعول مطلق")],
                [past_ta("أَحْبَبْتُ"), obj("الْعِلْمَ"), obj("حُبًّا", "مفعول مطلق")],
                [past_ta("سَمِعْتُ"), obj("الْقِصَّةَ"), obj("سَمَاعًا", "مفعول مطلق")],
                [past_ta("شَرَحْتُ"), obj("الدَّرْسَ"), obj("شَرْحًا", "مفعول مطلق")],
                [past_ta("نَظَّفْتُ"), obj("الْغُرْفَةَ"), obj("تَنْظِيفًا", "مفعول مطلق")],
                [past_ta("رَسَمْتُ"), obj("الصُّورَةَ"), obj("رَسْمًا", "مفعول مطلق")],
                [past_ta("حَلَلْتُ"), obj("الْمَسْأَلَةَ"), obj("حَلًّا", "مفعول مطلق")],
            ]),
        ),
        focus=(21,),
        targets=("MASDAR_SENTENCE",),
    ),
    # ٢٢ المفعول لأجله ======================================================
    Pattern(
        "P37-ajlih",
        (
            phrase("LI_AJLIH", [
                [past_ta("جِئْتُ"), obj("رَغْبَةً", "مفعول لأجله"), harf("فِي"), jar_noun("الْعِلْمِ")],
                [past_ta("جِئْتُ"), obj("طَلَبًا", "مفعول لأجله"), harf("لِلْعِلْمِ")],
                [past_ta("جِئْتُ"), obj("حِرْصًا", "مفعول لأجله"), harf("عَلَى"), jar_noun("التَّفَوُّقِ")],
                [past_ta("اجْتَهَدْتُ"), obj("اجْتِهَادًا", "مفعول لأجله"), harf("فِي"), jar_noun("الْعَمَلِ")],
                [past_ta("قُمْتُ"), obj("احْتِرَامًا", "مفعول لأجله"), harf("لِلْمُعَلِّمِ")],
                [past_ta("صَمَتُّ"), obj("خَوْفًا", "مفعول لأجله"), harf("مِنَ"), jar_noun("الْخَطَأِ")],
                [past_ta("أَسْرَعْتُ"), obj("شَوْقًا", "مفعول لأجله"), harf("إِلَى"), jar_noun("النَّجَاحِ")],
                [past_ta("سَعَيْتُ"), obj("سَعْيًا", "مفعول لأجله"), harf("إِلَى"), jar_noun("الْمَعْرِفَةِ")],
                [past_ta("اجْتَهَدْتُ"), obj("طَمَعًا", "مفعول لأجله"), harf("فِي"), jar_noun("النَّجَاحِ")],
                [past_ta("سَعَيْتُ"), obj("رَغْبَةً", "مفعول لأجله"), harf("فِي"), jar_noun("التَّفَوُّقِ")],
            ]),
        ),
        focus=(22,),
        targets=("LI_AJLIH",),
    ),
    # ٢٣ المفعول فيه ========================================================
    Pattern(
        "P38-zarf",
        (
            past_ta("سَافَرْتُ"),
            choice("ZARF_ZAMAN", [
                obj("صَبَاحًا", "مفعول فيه (ظرف زمان)"),
                obj("مَسَاءً", "مفعول فيه (ظرف زمان)"),
                obj("لَيْلًا", "مفعول فيه (ظرف زمان)"),
                obj("ظُهْرًا", "مفعول فيه (ظرف زمان)"),
            ]),
            harf("إِلَى"),
            noun("MAJRUR", "اسم مجرور", "gen", "place",
                 only=("madina", "qarya", "hadiqa", "maktaba", "suq", "masjid",
                       "madrasa", "mahatta", "mazra3a", "mustashfa")),
        ),
        focus=(23,),
        targets=("ZARF_ZAMAN",),
    ),
    Pattern(
        "P39-zarf-makan",
        (
            past_ta("جَلَسْتُ"),
            lit("أَمَامَ", "مفعول فيه (ظرف مكان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha"),
            noun("MUDHAF_ILAYH", "مضاف إليه", "gen", "place"),
        ),
        focus=(23,),
        targets=("MUDHAF_ILAYH",),
    ),
    # ٢٤ الحال ==============================================================
    Pattern(
        "P40-hal",
        (
            past("جَاءَ"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m"),
            choice("HAL", [
                obj("مُسْرِعًا", "حال"),
                obj("مُتْعَبًا", "حال"),
                obj("فَرِحًا", "حال"),
                obj("مُبْتَسِمًا", "حال"),
                obj("نَشِيطًا", "حال"),
            ]),
        ),
        focus=(24,),
        targets=("HAL",),
    ),
    # ٢٥ التمييز ============================================================
    Pattern(
        "P41-tamyiz",
        (
            phrase("TAMYIZ", [
                [past_ta("اشْتَرَيْتُ"), obj("رِطْلًا", "تمييز"), obj("عَسَلًا", "تمييز")],
                [past_ta("اشْتَرَيْتُ"), obj("رِطْلًا", "تمييز"), obj("سُكَّرًا", "تمييز")],
                [past_ta("اشْتَرَيْتُ"), obj("صَاعًا", "تمييز"), obj("قَمْحًا", "تمييز")],
                [past_ta("اشْتَرَيْتُ"), obj("لِتْرًا", "تمييز"), obj("لَبَنًا", "تمييز")],
                [past_ta("اشْتَرَيْتُ"), obj("لِتْرًا", "تمييز"), obj("زَيْتًا", "تمييز")],
                [past_ta("اشْتَرَيْتُ"), obj("ذِرَاعًا", "تمييز"), obj("قُمَاشًا", "تمييز")],
                [past_ta("وَزَنْتُ"), obj("رِطْلًا", "تمييز"), obj("لَحْمًا", "تمييز")],
                [past_ta("كِلْتُ"), obj("صَاعًا", "تمييز"), obj("أَرُزًّا", "تمييز")],
                [past_ta("مَلَأْتُ"), obj("لِتْرًا", "تمييز"), obj("مَاءً", "تمييز")],
                [past_ta("حَصَدْتُ"), obj("قِنْطَارًا", "تمييز"), obj("قُطْنًا", "تمييز")],
            ]),
        ),
        focus=(25,),
        targets=("TAMYIZ",),
    ),
    # ٢٦ المستثنى بإلا ======================================================
    Pattern(
        "P42-istithna",
        (
            past("حَضَرَ"),
            noun("MUSTATHNA_MINHU", "مستثنى منه", "nom", "person", number="pl", gender="m",
                 only=("tullab", "mu3allimun", "fallahun", "3amilun", "tujjar", "atibba")),
            lit("إِلَّا", "حرف استثناء", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            choice("MUSTATHNA", [
                obj("خَالِدًا", "مستثنى"),
                obj("مُحَمَّدًا", "مستثنى"),
                obj("عَلِيًّا", "مستثنى"),
                obj("عُمَرَ", "مستثنى"),
            ]),
        ),
        focus=(26,),
        targets=("MUSTATHNA",),
    ),
    # ٢٧ المنادى ============================================================
    Pattern(
        "P43-nida-amr",
        (
            harf("يَا", "حرف نداء"),
            choice("MUNANDA", [
                lit("طَالِبُ", "منادى", "مبني على الضم في محل نصب لأنه نكرة مقصودة.", "اسم"),
                lit("مُحَمَّدُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
                lit("عَلِيُّ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
                lit("خَالِدُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
            ]),
            amr("اجْتَهِدْ"),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("3ilm", "3amal", "dars", "waqib")),
        ),
        focus=(27,),
        targets=("MAJRUR",),
    ),
    # ٢٨ المفعول معه =======================================================
    Pattern(
        "P44-ma3a",
        (
            past_ta("سِرْتُ"),
            choice("MA3A", [
                obj("وَالنَّهْرَ", "مفعول معه"),
                obj("وَالطَّرِيقَ", "مفعول معه"),
                obj("وَالشَّاطِئَ", "مفعول معه"),
            ]),
            choice("ZARF", [
                obj("صَبَاحًا", "مفعول فيه (ظرف زمان)"),
                obj("مَسَاءً", "مفعول فيه (ظرف زمان)"),
                obj("لَيْلًا", "مفعول فيه (ظرف زمان)"),
                obj("مُبَكِّرًا", "مفعول فيه (ظرف زمان)"),
            ]),
        ),
        focus=(28,),
        targets=("MA3A",),
    ),
    # ٣١–٣٦ العلامات الفرعية ================================================
    Pattern(
        "P45-five-nouns",
        (
            past("جَاءَ"),
            choice("FIVE", [
                lit("أَبُوكَ", "فاعل", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "اسم", "nom", "waw"),
                lit("أَخُوكَ", "فاعل", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "اسم", "nom", "waw"),
                lit("أَبُوهُ", "فاعل", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "اسم", "nom", "waw"),
                lit("أَخُوهُ", "فاعل", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "اسم", "nom", "waw"),
            ]),
            harf("مِنَ"),
            noun("MAJRUR", "اسم مجرور", "gen", "place",
                 only=("suq", "madrasa", "haql", "maktaba")),
        ),
        focus=(31, 35),
        targets=("FIVE",),
    ),
    Pattern(
        "P46-diptote",
        (
            phrase("FI3L_HARF", [
                [past("ذَهَبْتُ"), harf("إِلَى")],
                [past("عُدْتُ"), harf("مِنْ")],
                [past("سَافَرْتُ"), harf("إِلَى")],
                [past("رَجَعْتُ"), harf("مِنْ")],
            ]),
            choice("DIPTOTE", [
                jar_diptote("مَسَاجِدَ"),
                jar_diptote("مَكَاتِبَ"),
                jar_diptote("مَدَائِنَ"),
                jar_diptote("مَصَانِعَ"),
                jar_diptote("مَجَالِسَ"),
            ]),
        ),
        focus=(31, 36),
        targets=("DIPTOTE",),
    ),
    Pattern(
        "P46b-diptote-name",
        (
            past_ta("سَلَّمْتُ"),
            harf("عَلَى"),
            choice("DIPTOTE_NAME", [
                jar_diptote("أَحْمَدَ"),
                jar_diptote("عُثْمَانَ"),
                jar_diptote("مَرْيَمَ"),
                jar_diptote("فَاطِمَةَ"),
                jar_diptote("زَيْنَبَ"),
                jar_diptote("يُوسُفَ"),
            ]),
        ),
        focus=(36,),
        targets=("DIPTOTE_NAME",),
    ),
    # ٣٧ النعت ==============================================================
    Pattern(
        "P47-nat",
        (
            noun("MUBTADA", "مبتدأ", "nom", "person"),
            adj("NAT", "نعت", "nom", "person", definite=True, gender="agree"),
            adj("KHABAR", "خبر", "nom", "person", gender="agree"),
        ),
        focus=(37,),
        targets=("NAT",),
    ),
    # ٣٨ العطف ==============================================================
    Pattern(
        "P48-atf",
        (
            past("حَضَرَ"),
            noun("MA3TUF_ALAYH", "معطوف عليه", "nom", "person", gender="m"),
            lit("ثُمَّ", "حرف عطف", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
            noun("MA3TUF", "معطوف", "nom", "person", gender="m",
                 only=("mu3allim", "tabib", "muhandis", "jar", "tajir", "najjar")),
        ),
        focus=(38,),
        targets=("MA3TUF",),
    ),
    # ٣٩ التوكيد ============================================================
    Pattern(
        "P49-tawkid",
        (
            past("حَضَرَ"),
            noun("MUAQQAD", "مؤكد", "nom", "person", gender="m",
                 only=("mu3allim", "talib", "tabib", "muhandis", "tajir", "jar",
                       "fallah", "najjar", "shurti", "baia3")),
            lit("نَفْسُهُ", "توكيد معنوي", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو مضاف والهاء مضاف إليه.", "اسم", "nom", "damma"),
        ),
        focus=(39,),
        targets=("MUAQQAD",),
    ),
    # ٤٠ البدل ==============================================================
    Pattern(
        "P50-badal",
        (
            past_ta("قَابَلْتُ"),
            noun("MUBDAL_MINHU", "مبدل منه", "acc", "person", gender="m"),
            choice("BADAL", [
                obj("خَالِدًا", "بدل"),
                obj("مُحَمَّدًا", "بدل"),
                obj("عَلِيًّا", "بدل"),
                obj("عُمَرَ", "بدل"),
                obj("يُوسُفَ", "بدل"),
            ]),
        ),
        focus=(40,),
        targets=("BADAL",),
    ),
    # ٤١ إعراب الفعل الماضي =================================================
    Pattern(
        "P51-madi",
        (
            past("كَتَبَ", key="FI3L"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m",
                 only=("talib", "walad", "mu3allim")),
            noun("MAFUL", "مفعول به", "acc", "thing",
                 only=("dars", "risala", "qissa", "waqib")),
        ),
        focus=(8, 9, 41),
        targets=("FI3L",),
    ),
    Pattern(
        "P52-madi-ta",
        (
            past_ta("حَفِظْتُ"),
            noun("MAFUL", "مفعول به", "acc", "thing", only=("dars", "qissa", "waqib")),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "place",
                 only=("bayt", "ghurfa", "fasl", "maktab")),
        ),
        focus=(41,),
        targets=("MAJRUR",),
    ),
    # ٤٢ رفع الفعل المضارع ==================================================
    Pattern(
        "P53-mudari",
        (
            pres("يَكْتُبُ", key="FI3L"),
            noun("FA3IL", "فاعل", "nom", "person", gender="m",
                 only=("talib", "walad", "mu3allim")),
            noun("MAFUL", "مفعول به", "acc", "thing",
                 only=("dars", "risala", "qissa", "waqib")),
        ),
        focus=(42,),
        targets=("FI3L",),
    ),
    Pattern(
        "P54-khamsa",
        (
            phrase("KHAMSA", [
                [nom("الطُّلَّابُ", "مبتدأ"),
                 lit("يَكْتُبُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الدُّرُوسَ")],
                [nom("الطَّالِبَاتُ", "مبتدأ"),
                 lit("يَكْتُبْنَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الدُّرُوسَ")],
                [nom("الْمُعَلِّمُونَ", "مبتدأ"),
                 lit("يَشْرَحُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الدُّرُوسَ")],
                [nom("الْفَلَّاحُونَ", "مبتدأ"),
                 lit("يَحْصُدُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الْقَمْحَ")],
                [nom("الْأَطِبَّاءُ", "مبتدأ"),
                 lit("يُعَالِجُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الْمَرْضَى")],
                [nom("التُّجَّارُ", "مبتدأ"),
                 lit("يَبِيعُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("السِّلَعَ")],
                [nom("الْعُمَّالُ", "مبتدأ"),
                 lit("يَبْنُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الْبُيُوتَ")],
                [nom("الْمُهَنْدِسُونَ", "مبتدأ"),
                 lit("يَرْسُمُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الْمَشْرُوعَ")],
                [nom("الْحُرَّاسُ", "مبتدأ"),
                 lit("يَحْمُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الْبَابَ")],
                [nom("الْبَائِعُونَ", "مبتدأ"),
                 lit("يَبِيعُونَ", "فعل مضارع", "مرفوع وعلامة رفعه ثبوت النون لأنه من الأفعال الخمسة.", "فعل", "nom", "nun", key="KHAMSA_FI3L"),
                 obj("الْفَاكِهَةَ")],
            ]),
        ),
        focus=(42,),
        targets=("KHAMSA_FI3L",),
    ),
    # ٤٣ نصب الفعل المضارع ==================================================
    Pattern(
        "P55-nasb",
        (
            lit("أُرِيدُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
            lit("أَنْ", "حرف نصب", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            lit("أَنْجَحَ", "فعل مضارع منصوب", "منصوب وعلامة نصبه الفتحة الظاهرة.", "فعل", "acc", "fatha", key="FI3L_NASB"),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("dars", "imtihan", "3ilm", "3amal")),
        ),
        focus=(43,),
        targets=("FI3L_NASB", "MAJRUR"),
    ),
    Pattern(
        "P56-lan",
        (
            lit("لَنْ", "حرف نصب", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            choice("FI3L_NASB", [
                lit("أَتَأَخَّرَ", "فعل مضارع منصوب", "منصوب وعلامة نصبه الفتحة الظاهرة.", "فعل", "acc", "fatha"),
                lit("أَغِيبَ", "فعل مضارع منصوب", "منصوب وعلامة نصبه الفتحة الظاهرة.", "فعل", "acc", "fatha"),
                lit("أَبْتَعِدَ", "فعل مضارع منصوب", "منصوب وعلامة نصبه الفتحة الظاهرة.", "فعل", "acc", "fatha"),
                lit("أَتَكَاسَلَ", "فعل مضارع منصوب", "منصوب وعلامة نصبه الفتحة الظاهرة.", "فعل", "acc", "fatha"),
            ]),
            harf("عَنِ"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("dars", "waqib", "3amal")),
        ),
        focus=(43,),
        targets=("FI3L_NASB",),
    ),
    # ٤٥ فعل الأمر ==========================================================
    Pattern(
        "P57-amr",
        (
            phrase("AMR", [
                [amr("اكْتُبْ"), obj("الدَّرْسَ")],
                [amr("اقْرَأِ"), obj("الْكِتَابَ")],
                [amr("اِفْتَحِ"), obj("الْبَابَ")],
                [amr("اِحْفَظِ"), obj("الْقِصَّةَ")],
                [amr("اِشْرَبِ"), obj("الْمَاءَ")],
                [amr("اِكْتُبِ"), obj("الرِّسَالَةَ")],
                [amr("اِفْهَمِ"), obj("الدَّرْسَ")],
                [amr("اُنْظُرْ"), harf("إِلَى"), jar_noun("اللَّوْحِ")],
                [amr("اِجْلِسْ"), harf("عَلَى"), jar_noun("الْكُرْسِيِّ")],
                [amr("اِسْتَمِعْ"), harf("إِلَى"), jar_noun("الدَّرْسِ")],
            ]),
            choice("ZARF", [
                obj("صَبَاحًا", "مفعول فيه (ظرف زمان)"),
                obj("مَسَاءً", "مفعول فيه (ظرف زمان)"),
                lit("بِاِهْتِمَامٍ", "اسم مجرور",
                    "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra"),
            ]),
        ),
        focus=(45,),
        targets=("AMR",),
    ),
    # ٤٦ أسلوب الشرط ========================================================
    Pattern(
        "P58-shart",
        (
            lit("إِنْ", "أداة شرط جازمة", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            phrase("SHART", [
                [lit("تَجْتَهِدْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه فعل الشرط.", "فعل", "jazm", "sukun", key="SHART_FI3L"),
                 lit("تَنْجَحْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه جواب الشرط.", "فعل", "jazm", "sukun", key="JAWAB")],
                [lit("تَقْرَأْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه فعل الشرط.", "فعل", "jazm", "sukun", key="SHART_FI3L"),
                 lit("تَفْهَمْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه جواب الشرط.", "فعل", "jazm", "sukun", key="JAWAB")],
                [lit("تَعْمَلْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه فعل الشرط.", "فعل", "jazm", "sukun", key="SHART_FI3L"),
                 lit("تَرْبَحْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه جواب الشرط.", "فعل", "jazm", "sukun", key="JAWAB")],
                [lit("تَصْبِرْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه فعل الشرط.", "فعل", "jazm", "sukun", key="SHART_FI3L"),
                 lit("تَفُزْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه جواب الشرط.", "فعل", "jazm", "sukun", key="JAWAB")],
                [lit("تَتَعَلَّمْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه فعل الشرط.", "فعل", "jazm", "sukun", key="SHART_FI3L"),
                 lit("تَتَقَدَّمْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه جواب الشرط.", "فعل", "jazm", "sukun", key="JAWAB")],
                [lit("تَحْفَظْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه فعل الشرط.", "فعل", "jazm", "sukun", key="SHART_FI3L"),
                 lit("تَتَفَوَّقْ", "فعل مضارع", "مجزوم وعلامة جزمه السكون لأنه جواب الشرط.", "فعل", "jazm", "sukun", key="JAWAB")],
            ]),
            harf("فِي"),
            noun("MAJRUR", "اسم مجرور", "gen", "abstract",
                 only=("dars", "3amal", "imtihan")),
        ),
        focus=(46,),
        targets=("SHART_FI3L", "JAWAB"),
    ),
    # ٤٧ أسلوب الاستفهام ====================================================
    Pattern(
        "P59-istifham",
        (
            lit("مَنْ", "اسم استفهام", "مبني على السكون في محل رفع مبتدأ.", "اسم", key="ADAT"),
            phrase("SUAL", [
                [past("فَتَحَ"), obj("الْبَابَ")],
                [past("كَتَبَ"), obj("الدَّرْسَ")],
                [past("قَرَأَ"), obj("الْكِتَابَ")],
                [past("شَرِبَ"), obj("الْمَاءَ")],
                [past("أَكَلَ"), obj("الطَّعَامَ")],
                [past("حَفِظَ"), obj("الدَّرْسَ")],
                [past("رَسَمَ"), obj("الصُّورَةَ")],
                [past("فَهِمَ"), obj("الدَّرْسَ")],
                [past("سَمِعَ"), obj("الْقِصَّةَ")],
                [past("نَظَّفَ"), obj("الْغُرْفَةَ")],
            ]),
        ),
        focus=(47,),
        targets=("ADAT",),
        tail="؟",
    ),
    Pattern(
        "P60-ayna",
        (
            lit("أَيْنَ", "اسم استفهام", "مبني على الفتح في محل نصب مفعول فيه، وهو خبر مقدم.", "اسم", key="ADAT"),
            noun("MUBTADA", "مبتدأ مؤخر", "nom", "thing",
                 only=("kitab", "qalam", "haqiba", "kub", "lawh", "daftar", "kursi", "hatif")),
            adj("NAT", "نعت", "nom", "thing", definite=True,
                only=("jadid", "qadim", "saghir", "kabir")),
        ),
        focus=(47,),
        targets=("ADAT",),
        tail="؟",
    ),
    # ٤٨ أسلوب التعجب =======================================================
    Pattern(
        "P61-ta3ajjub",
        (
            lit("مَا", "اسم تعجب", "اسم مبني على السكون في محل رفع مبتدأ.", "اسم", key="TA3AJJUB"),
            lit("أَجْمَلَ", "فعل ماض", "مبني على الفتح لا محل له من الإعراب.", "فعل", key="TA3AJJUB_FI3L"),
            noun("MAFUL", "مفعول به", "acc", "place",
                 only=("hadiqa", "madina", "qarya", "mazra3a", "maktaba",
                       "masjid", "suq", "maydan", "fina", "qa3a", "dar", "ghurfa",
                       "mahatta", "madrasa")),
        ),
        focus=(48,),
        targets=("TA3AJJUB", "TA3AJJUB_FI3L"),
        tail="!",
    ),
    # ٤٩–٥٣ المشتقات ========================================================
    Pattern(
        "P62-ism-fail",
        (
            noun("MUBTADA", "مبتدأ", "nom", "person", gender="m"),
            lit("فَاهِمٌ", "خبر", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو اسم فاعل عامل.", "اسم", "nom", "damma", key="ISM_FAIL"),
            lit("دَرْسَهُ", "مفعول به", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف والهاء مضاف إليه.", "اسم", "acc", "fatha"),
        ),
        focus=(49,),
        targets=("ISM_FAIL",),
    ),
    Pattern(
        "P63-ism-maful",
        (
            noun("MUBTADA", "مبتدأ", "nom", "thing",
                 only=("bab", "dars", "kitab", "risala", "lawh", "daftar", "qissa")),
            adj("NAT", "نعت", "nom", "thing", definite=True, gender="agree:MUBTADA",
                only=("jadid", "qadim", "kabir", "saghir")),
            adj("KHABAR", "خبر", "nom", "thing", gender="agree:MUBTADA",
                only=("maftuh", "maksur", "maktub", "maqru", "mutqan")),
        ),
        focus=(50,),
        targets=("KHABAR",),
    ),
    Pattern(
        "P64-mubalagha",
        (
            noun("MUBTADA", "مبتدأ", "nom", "person", gender="m",
                 only=("talib", "mu3allim", "mudarris", "walad", "muhandis", "tabib")),
            choice("MUBALAGHA", [
                lit("فَهَّامٌ", "خبر", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو صيغة مبالغة عاملة.", "اسم", "nom", "damma"),
                lit("عَلَّامَةٌ", "خبر", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو صيغة مبالغة عاملة.", "اسم", "nom", "damma"),
                lit("حَفَّاظٌ", "خبر", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو صيغة مبالغة عاملة.", "اسم", "nom", "damma"),
            ]),
            lit("دَرْسَهُ", "مفعول به", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف والهاء مضاف إليه.", "اسم", "acc", "fatha"),
        ),
        focus=(51,),
        targets=("MUBALAGHA",),
    ),
    Pattern(
        "P65-tafdil",
        (
            noun("MUBTADA", "مبتدأ", "nom", "abstract"),
            lit("أَنْفَعُ", "خبر", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو اسم تفضيل.", "اسم", "nom", "damma", key="TAFDIL"),
            lit("مِنَ", "حرف جر", "مبني على السكون لا محل له من الإعراب.", "حرف"),
            choice("MAJRUR", [
                jar_noun("الْمَالِ"), jar_noun("الْجَاهِ"),
                jar_noun("اللَّهْوِ"), jar_noun("الْكَسَلِ"),
            ]),
        ),
        focus=(52,),
        targets=("TAFDIL",),
    ),
    Pattern(
        "P66-zaman-makan",
        (
            noun("MUBTADA", "مبتدأ", "nom", "place",
                 only=("madrasa", "maktaba", "masjid", "qa3a", "dar")),
            lit("مَجْلِسُ", "خبر", "مرفوع وعلامة رفعه الضمة الظاهرة، وهو اسم مكان عامل.", "اسم", "nom", "damma", key="MAKAN"),
            noun("MUDHAF_ILAYH", "مضاف إليه", "gen", "abstract",
                 only=("3ilm", "adab", "fahm", "hiwar", "ta3awun")),
        ),
        focus=(53,),
        targets=("MAKAN",),
    ),
]

PATTERN_BY_ID = {pattern.pid: pattern for pattern in PATTERNS}
