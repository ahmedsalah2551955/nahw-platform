"""semantics.py — قيود المعنى: تمنع جملًا سليمة نحويًا لكنها غريبة المعنى.

تُستعمل في المولّد: توافق الفعل مع المفعول، والصفة مع الموصوف، والمكان مع الاسم،
وملاحق الزمان والحال مع نوع الجملة. كلها على مفاتيح المعجم أو الكلمات بلا تشكيل.
"""

from __future__ import annotations

import re

_DIAC = re.compile("[\u064b-\u0652\u0670]")


def strip(word: str) -> str:
    return _DIAC.sub("", word)


PLURAL_OF = {
    "kutub": "kitab", "aqlam": "qalam", "abwab": "bab", "durus": "dars",
    "tullab": "talib", "mu3allimun": "mu3allim", "mu3allimat": "mu3allima",
    "muhandisun": "muhandis", "hadaiq": "hadiqa", "majarid": "x_waraqa",
    "asdiqa": "sadiq", "zuhur": "warda", "talibat": "talib",
    "mumarridat": "mumarrida", "fallahun": "fallah", "3amilun": "3amil",
    "tujjar": "tajir", "atibba": "tabib",
}


def canon(key: str | None) -> str | None:
    if key is None:
        return None
    return PLURAL_OF.get(key, key)


PERSON_KEYS = {
    "talib", "mu3allim", "walad", "ab", "umm", "akh", "ukht", "fallah", "tabib",
    "muhandis", "3amil", "tajir", "jar", "sadiq", "musafir", "khabbaz", "najjar",
    "qaid", "baia3", "haris", "mumarrida", "mu3allima", "mudarris", "sayyad",
    "shurti", "x_tabbakh", "x_rassam", "x_saiq", "x_khayyat", "x_3alim", "x_katib",
    "x_sha3ir", "x_mudir", "x_la3ib", "x_dayf", "x_jundi", "x_khal", "x_jadd",
    "x_tabbakha", "x_khayyata", "x_katiba", "x_3alima", "x_mudira", "x_jadda", "x_bint",
}
ANIMAL_KEYS = {
    "usfur", "tair", "qitt", "hisan", "asad", "nahla", "farasha", "x_jamal",
    "x_hamama", "x_ghazal", "x_arnab", "x_fil", "x_kharuf", "x_baqara", "x_nasr",
}
VEHICLES = {"x_qatar", "x_tayyara", "sayyara", "hafila", "x_darraja"}

# ---------------------------------------------------------------------------
# الفعل والمفعول
# ---------------------------------------------------------------------------

_READ = {"kitab", "qissa", "risala", "x_jarida", "x_majalla", "x_mu3jam", "dars",
         "waqib", "x_kharita", "daftar", "kurrasa"}
_OPEN = {"bab", "nafidha", "haqiba", "kitab", "daftar", "x_khizana", "risala",
         "x_jarida", "x_majalla", "x_mu3jam", "kurrasa"}
_CARRY = {"haqiba", "kitab", "qalam", "daftar", "x_ibriq", "x_khatam", "x_mi3taf",
          "x_qamis", "x_sahn", "x_misbah", "x_mistara", "x_kharita", "x_wisada",
          "x_jarida", "x_majalla", "x_mu3jam", "risala", "kub", "kurrasa", "miftah",
          "hatif", "x_mizalla", "x_qubba3a"}
_ABSTRACT_OBJ = {"3ilm", "adab", "khuluq", "ta3awun", "waqt", "x_amana", "x_khayr", "x_sidq"}

# جذر الفعل ← المفاعيل المسموحة (ما ليس هنا يُقبل كما هو)
VERB_OBJECTS = {
    "قرأ": _READ,
    "طالع": _READ,
    "راجع": _READ,
    "كتب": {"dars", "waqib", "qissa", "risala", "kitab"},
    "رسم": {"sura", "x_kharita", "warda", "shajara", "bayt", "sayyara", "usfur"},
    "فتح": _OPEN,
    "غلق": {"bab", "nafidha", "haqiba", "kitab", "daftar", "x_khizana", "kurrasa"},
    "حمل": _CARRY,
    "رتب": {"daftar", "haqiba", "kub", "qalam", "x_ibriq", "x_sahn", "x_mi3taf",
            "x_qamis", "x_wisada", "x_waraqa", "x_mistara", "x_kharita", "x_khizana",
            "kitab", "kurrasa"},
    "غسل": {"kub", "x_ibriq", "x_sahn", "x_mi3taf", "x_qamis", "x_wisada", "haqiba",
            "thawb", "x_sajjada", "x_mil3aqa", "x_qubba3a"},
    "نظف": {"haqiba", "kub", "x_ibriq", "x_sahn", "x_mi3taf", "x_qamis", "x_wisada",
            "x_tilfaz", "x_misbah", "x_khatam", "x_kharita", "x_mil3aqa", "nafidha",
            "tawila", "sabbura", "lawh"},
    "صلح": {"qalam", "x_jaras", "x_misbah", "x_tilfaz", "x_khatam", "x_mi3taf", "x_qamis",
            "x_ibriq", "x_darraja", "sa3a", "miftah", "hatif", "kursi", "tawila", "bab",
            "nafidha", "x_miraw"},
    "بيع": {"daftar", "haqiba", "kitab", "qalam", "x_mi3taf", "x_qamis", "x_qubba3a",
            "x_mizalla", "thawb", "kub", "x_jarida", "x_majalla", "ta3am", "x_mu3jam"},
    "شتر": {"daftar", "haqiba", "kitab", "qalam", "x_mi3taf", "x_qamis", "x_qubba3a",
            "x_mizalla", "thawb", "kub", "x_jarida", "x_majalla", "ta3am", "x_mu3jam"},
    "حفظ": {"dars", "qissa", "waqib"},
    "حب": _ABSTRACT_OBJ - {"waqt"},
    "نشر": _ABSTRACT_OBJ - {"waqt"},
    "حترم": _ABSTRACT_OBJ,
    "قدر": _ABSTRACT_OBJ,
}

_SUFFIXES = ("ون", "وا", "ين", "ان", "ت", "ن", "ا", "ي")


def _candidates(word: str) -> list[str]:
    w = strip(word)
    if w.startswith("ال"):
        w = w[2:]
    out = {w}
    for base in list(out):
        for pre in ("ي", "ت", "أ", "ن", "ا"):
            if base.startswith(pre) and len(base) > 3:
                out.add(base[1:])
    for base in list(out):
        for suf in _SUFFIXES:
            if base.endswith(suf) and len(base) - len(suf) >= 3:
                out.add(base[: -len(suf)])
    return list(out)


def verb_root(word: str, roots) -> str | None:
    cands = _candidates(word)
    for root in roots:
        if root in cands:
            return root
    return None


def verb_object_ok(verb_word: str, obj_key: str | None) -> bool:
    key = canon(obj_key)
    if key is None:
        return True
    root = verb_root(verb_word, VERB_OBJECTS)
    if root is None:
        return True
    return key in VERB_OBJECTS[root]


# ---------------------------------------------------------------------------
# الصفة والموصوف
# ---------------------------------------------------------------------------

_PRINTED = {"kitab", "qissa", "risala", "x_jarida", "x_majalla", "x_mu3jam", "dars",
            "waqib", "daftar", "kurrasa"}
_HEAVY_OK = {"haqiba", "kitab", "qalam", "risala", "x_majalla", "x_jarida", "nafidha",
             "tawila", "x_khizana", "x_darraja", "x_wisada", "daftar", "sa3a", "hatif",
             "khasub", "kub", "x_sahn", "x_ibriq", "x_mi3taf", "x_qamis", "x_qubba3a",
             "x_mizalla", "miftah", "x_mu3jam", "kurrasa", "kursi"}
_HARD_OK = {"dars", "waqib", "qissa", "kitab", "risala", "x_jarida", "x_majalla",
            "x_mu3jam", "imtihan", "3amal", "fahm", "hiwar", "najah", "lahw", "x_salam",
            "ta3awun", "tafawwuq", "hubb", "3ilm", "x_3adl", "x_khayr", "x_sihha", "adab"}
_OLD_OK = {"haqiba", "nafidha", "qissa", "sa3a", "sura", "tawila", "x_darraja",
           "x_khizana", "x_majalla", "x_wisada", "kitab", "daftar", "kursi", "bab",
           "qalam", "x_misbah", "x_mi3taf", "x_qamis", "x_jarida", "x_mu3jam", "risala",
           "jidar", "bayt", "maktab", "raf", "sayyara", "hafila", "x_qatar", "hatif",
           "khasub", "x_tilfaz", "kub", "x_sahn", "x_ibriq", "x_khatam", "miftah",
           "x_jaras", "qamar", "usfur", "shajara", "nahr", "bustan", "haql", "fasl",
           "mal3ab", "shari3", "ta3am", "thawb", "lawh", "sabbura", "kurrasa",
           "x_mimhat", "x_mistara", "x_mil3aqa", "x_qubba3a", "x_mizalla", "x_waraqa",
           "x_sajjada", "x_kharita", "x_miraw", "x_qatar", "x_tayyara", "maa"}

# صفة ← المسموح لها (مجموعة مفاتيح) أو ("not_person", مستثنى)
ADJ_RULES = {
    "maqru": _PRINTED | {"x_kharita"},
    "maktub": {"risala", "qissa", "waqib", "dars", "kitab", "x_jarida", "x_majalla",
               "daftar", "kurrasa"},
    "maftuh": {"bab", "nafidha", "kitab", "daftar", "haqiba", "x_khizana", "kurrasa",
               "x_jarida", "x_majalla", "x_mu3jam", "risala", "x_ibriq"},
    "maksur": {"nafidha", "kub", "x_sahn", "x_ibriq", "x_misbah", "kursi", "qalam",
               "lawh", "tawila", "x_jaras", "x_mizalla", "x_khatam", "hatif"},
    "murattab": {"dars", "waqib", "kitab", "daftar", "qissa", "risala", "x_majalla",
                 "madrasa", "maktaba", "ghurfa", "matbakh", "qa3a", "fasl", "haqiba",
                 "x_khizana", "raf", "maktab", "tawila", "mulhaq", "dar"},
    "mutqan": {"dars", "waqib", "kitab", "daftar", "qissa", "risala", "lawh", "x_majalla",
               "bab", "x_misbah"},
    "sa3b": _HARD_OK, "sahl": _HARD_OK,
    "x_thaqil": _HEAVY_OK, "x_khafif": _HEAVY_OK,
    "x_3atiq": _OLD_OK, "qadim": _OLD_OK | {"sadiq", "jar", "madrasa", "dar", "suq",
                                           "madina", "qarya", "masjid", "x_mathaf",
                                           "x_masna3", "maktaba", "x_funduq"},
    "jadid": _OLD_OK | {"talib", "mu3allim", "mu3allima", "jar", "mudarris", "3amil",
                        "x_la3ib", "mumarrida", "madrasa", "maktaba", "mahatta", "masjid",
                        "hadiqa", "x_matar", "x_masna3", "x_funduq", "x_mathaf", "dar",
                        "x_saydaliyya", "x_makhbaz", "mazra3a", "ghurfa", "qa3a",
                        "x_masrah", "mustashfa", "mulhaq", "matbakh", "tariq"},
    "x_thamin": _OLD_OK | {"dars", "waqib", "x_mu3jam"},
    "x_mulawwan": {"sura", "x_kharita", "warda", "usfur", "farasha", "x_qamis", "x_mi3taf",
                   "kitab", "daftar", "kurrasa", "x_qubba3a", "x_mizalla", "thawb",
                   "x_wisada", "x_sajjada", "kub", "x_sahn", "x_ibriq"},
    "x_murih": {"kursi", "x_wisada", "x_sajjada", "tawila", "hadiqa", "ghurfa", "dar"},
    "wasi3": {"madina", "mahatta", "masjid", "qarya", "x_funduq", "x_jazira", "x_makhbaz",
              "x_masrah", "x_mathaf", "x_shati", "madrasa", "hadiqa", "mazra3a", "qa3a",
              "ghurfa", "matbakh", "dar", "maktaba", "shari3", "tariq", "fina", "maydan",
              "bustan", "haql", "mal3ab", "nahr", "fasl", "mulhaq", "x_matar", "x_masna3",
              "x_ghaba", "x_buhayra", "x_jabal", "haqiba", "bab", "nafidha", "kursi",
              "tawila", "maktab", "x_khizana", "jidar"},
}


def adjective_ok(adj_key: str, noun_key: str | None) -> bool:
    key = canon(noun_key)
    if key is None:
        return True
    allowed = ADJ_RULES.get(adj_key)
    if allowed is None:
        return True
    return key in allowed


# ---------------------------------------------------------------------------
# المكان
# ---------------------------------------------------------------------------

_STUDY = {"kitab", "qalam", "daftar", "kurrasa", "x_mistara", "x_mimhat", "x_mu3jam",
          "x_kharita", "dars", "waqib", "qissa", "risala", "x_jarida", "x_majalla",
          "haqiba", "sabbura", "lawh", "sura", "x_waraqa"}
_KITCHEN = {"x_sahn", "x_ibriq", "x_mil3aqa", "kub", "ta3am", "maa"}
_CLOTHES = {"thawb", "x_qamis", "x_mi3taf", "x_qubba3a", "x_mizalla"}
_HOMEY = {"x_misbah", "x_wisada", "x_sajjada", "x_tilfaz", "x_miraw", "x_jaras", "miftah",
          "hatif", "sa3a", "khasub", "x_khatam", "kursi", "tawila", "raf", "maktab",
          "x_khizana", "bab", "nafidha", "jidar", "warda"}

_STUDY_PLACES = {"madrasa", "maktaba", "ghurfa", "qa3a", "mulhaq", "dar"}
_HOME_PLACES = {"ghurfa", "dar", "matbakh", "qa3a"}

PLACE_FOR = {}
for _k in _STUDY:
    PLACE_FOR[_k] = _STUDY_PLACES
for _k in _KITCHEN:
    PLACE_FOR[_k] = {"matbakh", "dar", "ghurfa"}
for _k in _CLOTHES:
    PLACE_FOR[_k] = {"ghurfa", "dar", "suq"}
for _k in _HOMEY:
    PLACE_FOR[_k] = {"ghurfa", "dar", "qa3a", "madrasa"}
PLACE_FOR.update({
    "sabbura": {"madrasa", "qa3a", "mulhaq"}, "lawh": {"madrasa", "qa3a", "mulhaq"},
    "fasl": {"madrasa"}, "mal3ab": {"madrasa", "qarya", "madina"},
    "bustan": {"qarya", "mazra3a", "madina"}, "haql": {"qarya", "mazra3a"},
    "nahr": {"qarya", "madina", "mazra3a"}, "shari3": {"madina", "qarya"},
    "shajara": {"hadiqa", "fina", "mazra3a", "madrasa"}, "bayt": {"qarya", "madina"},
    "x_qatar": {"mahatta"}, "x_tayyara": {"x_matar"}, "hafila": {"mahatta"},
    "sayyara": {"mahatta", "madina"}, "x_darraja": {"hadiqa", "fina", "maydan"},
    "qamar": set(), "warda": {"hadiqa", "mazra3a"}, "x_sullam": {"madrasa", "dar", "maktaba"},
    "jidar": {"madrasa", "dar", "ghurfa", "qa3a", "maktaba"},
    "x_jarida": {"maktaba", "ghurfa", "dar", "qa3a"},
    "sura": {"ghurfa", "dar", "qa3a", "madrasa", "maktaba"},
})
ANIMAL_PLACES = {"mazra3a", "hadiqa", "x_ghaba", "qarya", "fina"}

_DESK = {"kitab", "qalam", "daftar", "kurrasa", "x_mistara", "x_mimhat", "x_sahn", "x_ibriq",
         "kub", "ta3am", "x_mil3aqa", "x_misbah", "hatif", "khasub", "x_mu3jam", "x_kharita",
         "x_jarida", "x_majalla", "x_waraqa", "haqiba", "miftah", "sa3a", "x_khatam"}
_CLOTHES_ON = {"x_mi3taf", "x_qamis", "thawb", "x_qubba3a", "x_mizalla", "x_wisada"}
ON_RULES = {
    "kursi": {"haqiba", "kitab", "daftar", "kurrasa"} | _CLOTHES_ON,
    "tawila": _DESK,
    "maktab": _DESK,
    "raf": {"kitab", "qalam", "daftar", "kurrasa", "x_mu3jam", "x_majalla", "x_jarida", "kub",
            "x_sahn", "x_ibriq", "x_misbah", "haqiba"} | _CLOTHES_ON,
    "x_khizana": _CLOTHES_ON | {"haqiba", "kitab", "x_sahn", "kub", "x_misbah", "daftar"},
    "lawh": {"x_mimhat", "sura", "x_kharita", "x_waraqa"},
    "jidar": {"sura", "sa3a", "x_kharita"},
}
ON_OBJECTS = set(ON_RULES) | {"x_sullam"}
PORTABLE = _DESK | _CLOTHES_ON


def location_ok(subj_key: str | None, prep: str, obj_key: str | None) -> bool:
    subj = canon(subj_key)
    obj = canon(obj_key)
    if subj is None or obj is None:
        return True
    prep = strip(prep)
    if prep == "على":
        if obj not in ON_OBJECTS:
            return True
        if subj in PERSON_KEYS:
            return obj in {"kursi", "x_sullam"}
        if subj in ANIMAL_KEYS:
            return obj == "kursi" and subj == "qitt"
        if obj == "x_sullam":
            return False
        return subj in ON_RULES[obj] and subj != obj
    if prep == "في":
        if subj in PERSON_KEYS:
            return True
        if subj in ANIMAL_KEYS:
            return obj in ANIMAL_PLACES
        allowed = PLACE_FOR.get(subj)
        if allowed is None:
            return subj not in {"x_darraja"}
        return obj in allowed
    return True


# ---------------------------------------------------------------------------
# ملاحق الزمان والحال
# ---------------------------------------------------------------------------

_ACTIVITY = ("قرأ", "كتب", "راجع", "رتب", "حفظ", "رسم", "حل", "درس", "عمل", "نظف", "غسل",
             "شرح", "جدد", "نظم", "طبخ", "فتح", "طالع", "حمل", "صلح", "سمع", "فهم", "اجتهد",
             "زرع", "كتب")
_ACTIVITY_ROOTS = tuple(set(_ACTIVITY))
_NO_NEW_PLACE = ("إلى", "من", "في", "على", "عن", "حتى", "عند", "أمام", "خلف", "تحت", "فوق")
_VERB_ROLES_EXCLUDED = ("ناقص", "المقاربة")

SIMPLE_TIME = {"اليوم", "صباحا", "مساء", "ليلا", "في الصباح", "في المساء", "في الفجر"}
SEASON_TIME = {"في الصيف", "في الشتاء", "في الخريف", "في العطلة", "في الأسبوع"}


def _tense(tokens: list[dict]) -> tuple[str | None, bool]:
    """يعيد (الزمن، هل يوجد فعل تام)."""
    words = [strip(t["word"]) for t in tokens]
    verb = None
    for t in tokens:
        role = t["role"]
        if role.startswith("فعل") and not any(x in role for x in _VERB_ROLES_EXCLUDED):
            verb = t
            break
    if verb is None:
        return None, False
    if any(w in ("سوف", "لن") for w in words):
        return "future", True
    if "لم" in words:
        return "neg_past", True
    role = verb["role"]
    if "أمر" in role:
        return "imperative", True
    if "مضارع" in role:
        return "present", True
    return "past", True


def _verb_token(tokens: list[dict]) -> dict | None:
    for t in tokens:
        role = t["role"]
        if role.startswith("فعل") and not any(x in role for x in _VERB_ROLES_EXCLUDED):
            return t
    return None


def adjunct_ok(tokens: list[dict], adjunct_words: list[str]) -> bool:
    phrase = " ".join(strip(w) for w in adjunct_words)
    tense, verbal = _tense(tokens)
    if not verbal:
        # جملة اسمية: لا ظروف إلا اليوم/الآن لشخص موصوف بصفة
        if phrase in ("اليوم", "الآن"):
            subj = next((t for t in tokens if t["role"] in ("مبتدأ", "اسم كان", "اسم إن")
                         and t.get("entry") is not None), None)
            has_adj = any(t["role"] in ("خبر", "خبر كان", "خبر إن") for t in tokens)
            starts_demo = strip(tokens[0]["word"]) in ("هذا", "هذه", "هو", "هي", "أنا",
                                                          "نحن", "ليس")
            return (subj is not None and canon(subj["entry"].key) in PERSON_KEYS
                    and has_adj and not starts_demo)
        return False
    verb = _verb_token(tokens)
    if tense == "imperative":
        if phrase == "باهتمام":
            return verb_root(verb["word"], ("قرأ", "كتب", "حفظ", "سمع", "فهم", "درس", "راجع")) is not None
        return phrase == "الآن"
    if phrase == "باهتمام" or phrase in ("في المدرسة", "في البيت"):
        if verb_root(verb["word"], _ACTIVITY_ROOTS) is None:
            return False
        if tense == "neg_past":
            return False
        if phrase != "باهتمام" and any(strip(t["word"]) in _NO_NEW_PLACE for t in tokens):
            return False
        if any(canon(t["entry"].key) in ANIMAL_KEYS or canon(t["entry"].key) in VEHICLES
               for t in tokens if t.get("entry") is not None and t["role"] in ("فاعل", "نائب فاعل")):
            return False
        return True
    if verb_root(verb["word"], ("نجح", "فوز", "فاز", "تفوق", "احسن", "أحسن")) is not None:
        if phrase == "اليوم":
            return tense in ("past", "present", "neg_past")
        if phrase == "غدا":
            return tense in ("present", "future")
        return phrase in ("في الصباح", "صباحا") and tense in ("past", "present")
    if phrase in ("دائما", "كل يوم"):
        return tense == "present"
    if phrase == "غدا":
        return tense in ("present", "future")
    if phrase == "الآن":
        return tense in ("present",)
    if phrase in SIMPLE_TIME:
        return tense in ("past", "present", "future", "neg_past") and not (
            phrase == "اليوم" and tense == "future" and False)
    if phrase in SEASON_TIME:
        if tense == "past" and verb_root(verb["word"], ("سافر", "عاد", "رجع", "حضر", "وصل", "زار", "ذهب", "جاء")) is None:
            return False
        if tense == "neg_past":
            return False
        return tense in ("past", "present", "future") and any(
            canon(t["entry"].key) in PERSON_KEYS for t in tokens
            if t.get("entry") is not None and t["role"] in ("فاعل", "نائب فاعل", "مبتدأ"))
    return True


# ---------------------------------------------------------------------------
# فحص الجملة كاملة
# ---------------------------------------------------------------------------

_SUBJ_ROLES = ("فاعل", "مبتدأ", "نائب فاعل", "اسم كان", "اسم إن", "اسم كاد")


def sentence_ok(tokens: list[dict]) -> bool:
    """يرفض الجمل التي يخالف فيها الفعل مفعوله أو يخالف المكانُ اسمَه."""
    if not verb_gender_ok(tokens):
        return False
    last_verb = None
    subject_key = None
    for i, t in enumerate(tokens):
        role = t["role"]
        entry = t.get("entry")
        if role.startswith("فعل") and not any(x in role for x in _VERB_ROLES_EXCLUDED):
            last_verb = t["word"]
        if last_verb and entry is not None and (
                role.startswith("مفعول به") or role == "نائب فاعل"):
            if not verb_object_ok(last_verb, entry.key):
                return False
        if entry is not None and role in _SUBJ_ROLES:
            subject_key = entry.key
        if role == "حرف جر" and strip(t["word"]) in ("في", "على"):
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            if nxt is not None and nxt.get("entry") is not None and subject_key:
                if not location_ok(subject_key, t["word"], nxt["entry"].key):
                    return False
    return True


def verb_gender_ok(tokens: list[dict]) -> bool:
    """يرفض مخالفة الفعل لفاعله في التذكير والتأنيث (كَانَ العالمةُ، فُتِحَ الحقيبةُ)."""
    for i, t in enumerate(tokens[:-1]):
        role = t["role"]
        if not role.startswith("فعل") or "أمر" in role or " " in t["word"].strip():
            continue
        nxt = tokens[i + 1]
        if nxt["role"] not in ("فاعل", "نائب فاعل", "اسم كان", "اسم كاد") or nxt.get("entry") is None:
            continue
        entry = nxt["entry"]
        if getattr(entry, "number", "sg") != "sg" or nxt.get("number") not in (None, "sg"):
            continue
        word = strip(t["word"])
        if "ماض" in role:
            fem_verb = word.endswith("ت")
            if word in ("ليس",):
                continue
        elif "مضارع" in role:
            if word.startswith("أ") or word.startswith("ن"):
                continue
            fem_verb = word.startswith("ت")
        else:
            continue
        if fem_verb != (entry.gender == "f"):
            return False
    return True
