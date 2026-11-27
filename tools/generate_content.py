#!/usr/bin/env python3
"""generate_content.py — يولّد محتوى المراحل ١–٥ (الدروس ١–٥٣) من الأُطر والمعجم.

    python3 tools/generate_content.py --lessons 6-10        # توليد نطاق
    python3 tools/generate_content.py --lessons 6-10 --dry-run
    python3 tools/generate_content.py --lessons 1-5 --only-levels 6,7
    python3 tools/generate_content.py --check               # التحقق من التغطية فقط

يكتب:
    content/lessons.json                     شرح وجدول وتذكّر وأمثلة الدروس ٦–٥٣
    content/passages/Lnn/level1…7.json       ٧٠ قطعة لكل درس (١٠ لكل مستوى)
    content/passages/L01…L05/level6-7.json   المستويان الجديدان للدروس ١–٥

ثم يفحص ويبني بأمر tools/validate_content.py و tools/build_data.py.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content_lib as C  # noqa: E402
from gen import lexicon as LX  # noqa: E402
from gen import lexicon_extra  # noqa: E402,F401  (يضيف مفردات للمعجم)
from gen.lessons_meta import LESSONS as META  # noqa: E402
from gen import semantics as SEM  # noqa: E402
from gen.patterns import PATTERNS, harf, lit  # noqa: E402
from gen.patterns_extra import EXTRA_PATTERNS  # noqa: E402
from gen.patterns_extra2 import EXTRA2_PATTERNS  # noqa: E402

PATTERNS = list(PATTERNS) + list(EXTRA_PATTERNS) + list(EXTRA2_PATTERNS)

CONTENT = C.CONTENT_DIR
PASSAGES = C.PASSAGES_DIR
LESSONS_FILE = C.LESSONS_FILE

QUESTION_COUNTS = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 5, 7: 6}
SHAPES = {1: (1,), 2: (1, 2), 3: (2,), 4: (2, 3), 5: (3, 4), 6: (2, 3), 7: (3, 4)}
WORDS = {level: C.LEVEL_RULES[level]["words"] for level in C.LEVELS}
SENTENCES = {level: C.LEVEL_RULES[level]["sentences"] for level in C.LEVELS}

ANTONYM_PAIRS = [
    ("kabir", "saghir"), ("jadid", "qadim"), ("tawil", "qasir"),
    ("sahl", "sa3b"), ("nashit", "kasul"), ("sa3id", "marid"),
    ("maftuh", "maksur"),
]

ADJUNCTS = [
    [lit("الْيَوْمَ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [lit("صَبَاحًا", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [lit("مَسَاءً", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [lit("لَيْلًا", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [lit("دَائِمًا", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [lit("الْآنَ", "مفعول فيه (ظرف زمان)", "مبني على الفتح في محل نصب مفعول فيه.", "اسم", "acc", "fatha")],
    [harf("فِي"), lit("الصَّبَاحِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْمَسَاءِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْمَدْرَسَةِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْبَيْتِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [lit("بِاهْتِمَامٍ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
]

ADJUNCTS += [
    [lit("غَدًا", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [lit("لَيْلًا", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha")],
    [harf("فِي"), lit("الصَّيْفِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الشِّتَاءِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْعُطْلَةِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْفَجْرِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْأُسْبُوعِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [harf("فِي"), lit("الْخَرِيفِ", "اسم مجرور", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
    [lit("كُلَّ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة.", "اسم", "acc", "fatha"), lit("يَوْمٍ", "مضاف إليه", "مجرور وعلامة جره الكسرة الظاهرة.", "اسم", "gen", "kasra")],
]

POS_MODE_LESSONS = {1, 2, 3, 4}
PARSE_MODE_LESSONS = {8, 10, 31, 32, 33, 34, 35, 36, 41, 42, 43, 44, 45, 49, 50, 51, 52, 53}

ROLE_OPTIONS = {
    "مبتدأ": "مبتدأ",
    "مبتدأ مؤخر": "مبتدأ مؤخر",
    "خبر": "خبر",
    "فاعل": "فاعل",
    "نائب فاعل": "نائب فاعل",
    "مفعول به": "مفعول به",
    "اسم مجرور": "اسم مجرور",
    "نعت": "نعت",
    "اسم كان": "اسم كان",
    "خبر كان": "خبر كان",
    "اسم إن": "اسم إن",
    "خبر إن": "خبر إن",
    "اسم لا": "اسم لا",
    "خبر لا": "خبر لا",
    "مفعول به أول": "مفعول به أول",
    "مفعول به ثان": "مفعول به ثان",
    "مفعول مطلق": "مفعول مطلق",
    "مفعول لأجله": "مفعول لأجله",
    "مفعول فيه (ظرف زمان)": "مفعول فيه",
    "مفعول فيه (ظرف مكان)": "مفعول فيه",
    "حال": "حال",
    "تمييز": "تمييز",
    "مستثنى": "مستثنى",
    "مستثنى منه": "مستثنى منه",
    "مفعول معه": "مفعول معه",
    "مضاف إليه": "مضاف إليه",
    "معطوف": "معطوف",
    "معطوف عليه": "معطوف عليه",
    "توكيد معنوي": "توكيد",
    "مؤكد": "مؤكد",
    "بدل": "بدل",
    "مبدل منه": "مبدل منه",
    "اسم كاد": "اسم كاد",
}

ROLE_POOL_BY_POS = {
    "اسم": [
        "مبتدأ", "خبر", "فاعل", "مفعول به", "اسم مجرور", "نعت",
        "اسم كان", "خبر كان", "اسم إن", "خبر إن", "نائب فاعل", "حال",
        "مفعول مطلق", "مفعول لأجله", "مفعول فيه", "تمييز", "مستثنى",
        "مفعول معه", "بدل", "معطوف", "توكيد", "مضاف إليه",
    ],
    "فعل": ["فعل ماض", "فعل مضارع", "فعل أمر", "فعل مضارع منصوب"],
    "حرف": [
        "حرف جر", "حرف نداء", "حرف استفهام", "حرف عطف", "حرف نفي وجزم",
        "حرف نصب", "حرف تحقيق", "حرف استقبال", "حرف استثناء", "حرف توكيد ونصب",
    ],
}

ROLE_POOL = [
    "مبتدأ", "خبر", "فاعل", "مفعول به", "اسم مجرور", "نعت",
    "اسم كان", "خبر كان", "اسم إن", "خبر إن", "نائب فاعل", "حال",
    "مفعول مطلق", "مفعول لأجله", "مفعول فيه", "تمييز", "مستثنى",
    "مفعول معه", "بدل", "معطوف", "توكيد", "مضاف إليه",
]

SIGN_EXPLAIN_WORD = {
    "damma": "الضمة", "fatha": "الفتحة", "kasra": "الكسرة",
    "alif": "الألف", "ya": "الياء", "waw": "الواو",
    "nun": "ثبوت النون", "sukun": "السكون", "hadhf": "حذف حرف العلة",
}

RNG = random.Random(0)

CASE_VERB = {"nom": "رُفِعَتْ", "acc": "نُصِبَتْ", "gen": "جُرَّتْ", "jazm": "جُزِمَتْ"}


# ---------------------------------------------------------------------------
# فهارس المعجم
# ---------------------------------------------------------------------------

NOUN_BY_KEY = {}
ADJ_BY_KEY = {}
for _pool in (LX.THINGS, LX.PERSONS, LX.PLACES, LX.ABSTRACTS, LX.ANIMALS,
              LX.BROKEN_PLURALS, LX.OBJECT_NOUNS):
    for _entry in _pool:
        NOUN_BY_KEY[_entry.key] = _entry
for _pool in (LX.THING_ADJS, LX.PERSON_ADJS, LX.PLACE_ADJS, LX.ABSTRACT_ADJS,
              LX.ANIMAL_ADJS):
    for _entry in _pool:
        ADJ_BY_KEY[_entry.key] = _entry

POOL_NOUNS = {
    "thing": LX.THINGS + LX.OBJECT_NOUNS,
    "person": LX.PERSONS,
    "place": LX.PLACES,
    "abstract": LX.ABSTRACTS,
    "animal": LX.ANIMALS,
    "plural": LX.BROKEN_PLURALS,
}
POOL_ADJS = {
    "thing": LX.THING_ADJS,
    "person": LX.PERSON_ADJS,
    "place": LX.PLACE_ADJS,
    "abstract": LX.ABSTRACT_ADJS,
    "animal": LX.ANIMAL_ADJS,
    "plural": LX.THING_ADJS,
}


def noun_pool(spec: dict) -> list:
    if spec.get("only"):
        return [NOUN_BY_KEY[key] for key in spec["only"] if key in NOUN_BY_KEY]
    return POOL_NOUNS.get(spec.get("pool", "thing"), LX.THINGS)


def adj_pool(spec: dict) -> list:
    if spec.get("only"):
        return [ADJ_BY_KEY[key] for key in spec["only"] if key in ADJ_BY_KEY]
    return POOL_ADJS.get(spec.get("pool", "thing"), LX.THING_ADJS)


# ---------------------------------------------------------------------------
# تركيب الجمل
# ---------------------------------------------------------------------------


def _token(kind: str, word: str, role: str, sign: str, pos: str, case: str | None,
           sign_key: str | None, key: str | None, entry=None, definite=None,
           number=None, gender=None, tag=None, join=False) -> dict:
    return {
        "kind": kind,
        "word": word,
        "role": role,
        "sign": sign,
        "pos": pos,
        "case": case,
        "sign_key": sign_key,
        "key": key,
        "entry": entry,
        "definite": definite,
        "number": number,
        "gender": gender,
        "tag": tag,
        "join": join,
    }


def _render_noun_token(entry, spec: dict, case: str, number: str, gender: str) -> dict:
    definite = bool(spec.get("definite", True))
    surface = entry.surface(case, number=number, definite=definite)
    sign, sign_key, _ = entry.sign(case, number=number)
    if entry.form == "maqsur":
        sign, sign_key, _ = entry.sign(case)
    return _token("noun", surface, spec["role"], sign, "اسم", case, sign_key,
                  spec.get("key"), entry=entry, definite=definite,
                  number=number, gender=entry.gender)


def _render_la_token(entry, spec: dict) -> dict:
    surface = LX.strip_al(entry.base) + "َ"
    sign = "مبني على الفتح في محل نصب اسم لا."
    return _token("noun", surface, spec["role"], sign, "اسم", "acc", "fatha",
                  spec.get("key"), entry=entry, definite=False, number="sg",
                  gender=entry.gender)


def _render_adj_token(entry, spec: dict, case: str, number: str, gender: str) -> dict:
    definite = bool(spec.get("definite", False))
    surface = entry.surface(case, number=number, gender=gender, definite=definite)
    sign, sign_key, _ = entry.sign(case, number=number, gender=gender)
    return _token("adj", surface, spec["role"], sign, "اسم", case, sign_key,
                  spec.get("key"), entry=entry, definite=definite,
                  number=number, gender=gender)


def _fill_token(spec: dict, rng: random.Random, slots: dict, used: set) -> dict | None:
    kind = spec["kind"]
    if kind == "lit":
        return _token("lit", spec["word"], spec["role"], spec["sign"], spec["pos"],
                      spec.get("case"), spec.get("sign_key"), spec.get("key"),
                      tag=spec.get("tag"), join=spec.get("join", False))
    if kind == "choice":
        options = list(spec["options"])
        rng.shuffle(options)
        for option in options:
            token = _fill_token(option, rng, slots, used)
            if token is None:
                continue
            if not token["key"]:
                token["key"] = spec["key"]
            return token
        return None
    if kind == "phrase":
        options = list(spec["options"])
        rng.shuffle(options)
        for option in options:
            tokens = []
            local_used = set(used)
            for sub in option:
                token = _fill_token(sub, rng, slots, local_used)
                if token is None:
                    tokens = []
                    break
                if not token["key"]:
                    token["key"] = spec["key"]
                local_used.add(token["word"])
                tokens.append(token)
            if tokens:
                return {"kind": "group", "tokens": tokens, "key": spec["key"]}
        return None
    if kind == "mudhaf":
        candidates = [entry for entry in noun_pool(spec) if entry.key not in used]
        if not candidates:
            return None
        entry = rng.choice(candidates)
        surface = LX.strip_al(entry.base) + LX.DIACRITIC[spec["case"]]
        sign, sign_key, _ = entry.sign(spec["case"], number="sg")
        return _token("noun", surface, spec["role"], sign, "اسم", spec["case"],
                      sign_key, spec.get("key"), entry=entry, definite=False,
                      number="sg", gender=entry.gender)
    if kind == "noun_la":
        candidates = [entry for entry in noun_pool(spec) if entry.key not in used]
        if not candidates:
            return None
        entry = rng.choice(candidates)
        return _render_la_token(entry, spec)
    if kind == "noun":
        candidates = []
        number = spec.get("number", "sg")
        for entry in noun_pool(spec):
            if entry.key in used:
                continue
            if number == "pl" and entry.number != "pl":
                continue
            if number in ("sg", "dual") and entry.number != "sg":
                continue
            if spec.get("gender") in ("m", "f") and entry.gender != spec["gender"]:
                continue
            candidates.append(entry)
        if not candidates:
            return None
        entry = rng.choice(candidates)
        render_number = "dual" if number == "dual" else entry.number
        return _render_noun_token(entry, spec, spec["case"], render_number, entry.gender)
    if kind == "adj":
        gender_spec = spec.get("gender", "agree")
        if gender_spec.startswith("agree:"):
            ref = slots.get(gender_spec.split(":", 1)[1])
            gender = ref["gender"] if ref else "m"
        elif gender_spec in ("m", "f"):
            gender = gender_spec
        else:
            ref = next((tok for tok in slots.values() if tok.get("gender")), None)
            gender = ref["gender"] if ref else "m"
        number_spec = spec.get("number", "sing")
        if number_spec == "agree":
            ref = next((tok for tok in slots.values() if tok.get("number")), None)
            number_spec = "dual" if ref and ref.get("number") == "dual" else "sg"
        number = {"sing": "sg", "dual": "dual", "pl": "pl"}.get(number_spec, "sg")
        candidates = [entry for entry in adj_pool(spec) if entry.key not in used]
        ref_noun = None
        if gender_spec.startswith("agree:"):
            ref_noun = slots.get(gender_spec.split(":", 1)[1])
        else:
            ref_noun = next((tok for tok in slots.values() if tok.get("gender")), None)
        if ref_noun is not None and ref_noun.get("entry") is not None:
            ref_key = ref_noun["entry"].key
            candidates = [entry for entry in candidates
                          if SEM.adjective_ok(entry.key, ref_key)]
        if not candidates:
            return None
        entry = rng.choice(candidates)
        return _render_adj_token(entry, spec, spec["case"], number, gender)
    raise ValueError(f"نوع خانة غير معروف: {kind}")


def instantiate(pattern, rng: random.Random) -> dict | None:
    """يبني جملة من إطار: نصًّا وكلمات معربة. يعيد None إذا تعذر الملء."""
    tokens: list[dict] = []
    slots: dict[str, dict] = {}
    used: set[str] = set()
    for spec in pattern.tokens:
        token = _fill_token(spec, rng, slots, used)
        if token is None:
            return None
        if token["kind"] == "group":
            group = token["tokens"]
            tokens.extend(group)
            for item in group:
                if item.get("key"):
                    slots.setdefault(item["key"], item)
                used.add(item["word"])
            continue
        if token.get("key"):
            slots[token["key"]] = token
        used.add(token["word"])
        tokens.append(token)
    words = [token["word"] for token in tokens]
    if len(words) != len(set(words)):
        return None
    if not SEM.sentence_ok(tokens):
        return None
    entry_keys = [token["entry"].key for token in tokens if token.get("entry")]
    if len(entry_keys) != len(set(entry_keys)):
        return None
    adjective_keys = {token["entry"].key for token in tokens
                      if isinstance(token.get("entry"), LX.Adjective)}
    for first, second in ANTONYM_PAIRS:
        if first in adjective_keys and second in adjective_keys:
            return None
    return {
        "pattern": pattern,
        "text": _render_words(tokens, pattern.tail),
        "tokens": tokens,
        "slots": slots,
    }


# ---------------------------------------------------------------------------
# الأسئلة
# ---------------------------------------------------------------------------


def _sign_text(token: dict) -> str:
    return token["sign"].rstrip(".")


def _irob(token: dict, role: str | None = None, sign: str | None = None) -> str:
    role = _role_text(token["role"]) if role is None else role
    sign = token["sign"] if sign is None else sign
    sign = sign.rstrip(".")
    role_last = role.split()[-1] if role.split() else ""
    sign_first = sign.split()[0] if sign.split() else ""
    if role_last and role_last == sign_first:
        sign = sign[len(sign_first):].lstrip()
    return f"{role} {sign}"


def _role_text(role: str) -> str:
    return ROLE_OPTIONS.get(role, role)


def _render_words(tokens: list[dict], tail: str = ".") -> str:
    parts = []
    for token in tokens:
        if parts:
            parts.append(" ")
        parts.append(token["word"])
    return "".join(parts) + tail


def _sentence_text(sentences: list[dict]) -> str:
    return " ".join(sentence["text"] for sentence in sentences)


def _occurrences(text: str, word: str) -> int:
    return C.tap_occurrences(text, word)


def _mutations(token: dict) -> list[tuple[str, str]]:
    """صور أخرى للكلمة بحالات إعراب مختلفة: [(الصورة، الحالة)]."""
    entry = token.get("entry")
    if entry is None:
        return []
    results = []
    for case in ("nom", "acc", "gen"):
        if case == token.get("case"):
            continue
        if isinstance(entry, LX.Noun):
            surface = entry.surface(case, number=token.get("number") or "sg",
                                    definite=token.get("definite", True))
        else:
            surface = entry.surface(case, number=token.get("number") or "sg",
                                    gender=token.get("gender") or "m",
                                    definite=token.get("definite", False))
        if surface != token["word"] and all(surface != item[0] for item in results):
            results.append((surface, case))
    return results


def _replace_word(text: str, old: str, new: str) -> str | None:
    if old not in text:
        return None
    return text.replace(old, new, 1)


def _all_tokens(sentences: list[dict]) -> list[dict]:
    return [token for sentence in sentences for token in sentence["tokens"]]


def _focus_tokens(lesson: int, sentences: list[dict]) -> list[dict]:
    found = []
    for sentence in sentences:
        pattern = sentence["pattern"]
        if lesson not in pattern.focus:
            continue
        for token in sentence["tokens"]:
            if token.get("key") and token["key"] in pattern.targets:
                found.append(token)
    return found


def _fallback_tokens(sentences: list[dict]) -> list[dict]:
    return [token for token in _all_tokens(sentences)
            if token.get("entry") is not None or token.get("case")]


def _candidates(pool: list[dict], text: str, used: set, need_entry: bool = False,
                limit_per_word: int = 1) -> list[dict]:
    results = []
    for token in pool:
        if id(token) in used:
            continue
        if need_entry and token.get("entry") is None:
            continue
        if _occurrences(text, token["word"]) != limit_per_word:
            continue
        results.append(token)
    return results


def _mcq(prompt: str, options: list[str], answer_text: str, explain: str,
         extra: dict | None = None, qtype: str = "mcq") -> dict | None:
    options = list(dict.fromkeys(options))
    if answer_text not in options or len(options) < 2:
        return None
    RNG.shuffle(options)
    question = {
        "type": qtype,
        "prompt": prompt,
        "options": options,
        "answer": options.index(answer_text),
        "explain": explain,
    }
    if extra:
        question.update(extra)
    return question


def _role_question(token: dict, text: str, tokens: list[dict], rng: random.Random,
                   mode: str) -> dict | None:
    correct = token["role"]
    distractors = []
    for other in tokens:
        role = other["role"]
        if role != correct and role not in distractors and role in ROLE_OPTIONS:
            distractors.append(role)
    rng.shuffle(distractors)
    role_pool = ROLE_POOL_BY_POS.get(token["pos"], ROLE_POOL)
    extra_roles = [role for role in role_pool if role != correct]
    rng.shuffle(extra_roles)
    distractors = (distractors + extra_roles)[:2]
    if mode == "pos":
        options = ["اسم", "فعل", "حرف"]
        explain = LX.POS_EXPLAIN[token["pos"]].format(w=token["word"])
        if token["word"] == "الْآنَ":
            explain = "«الْآنَ» اسم؛ لأنه ظرف زمان مبني يدخل عليه حرف الجر، مثل «مِنَ الْآنَ»."
        return _mcq(
            f"مَا نَوْعُ كَلِمَةِ «{token['word']}» فِي الْجُمْلَةِ؟",
            options, token["pos"], explain,
        )
    if mode == "parse":
        correct_text = _irob(token) + "."
        wrong_texts = []
        for case in ("nom", "acc", "gen"):
            if case == token.get("case"):
                continue
            entry = token.get("entry")
            if isinstance(entry, LX.Noun):
                sign = entry.sign(case, number=token.get("number") or "sg")[0]
            elif isinstance(entry, LX.Adjective):
                sign = entry.sign(case, number=token.get("number") or "sg",
                                  gender=token.get("gender") or "m")[0]
            else:
                continue
            candidate = _irob(token, role=correct, sign=sign) + "."
            if candidate != correct_text:
                wrong_texts.append(candidate)
        def collect(same_pos: bool) -> None:
            for other in tokens:
                if other is token:
                    continue
                if same_pos and other["pos"] != token["pos"]:
                    continue
                candidate = _irob(other) + "."
                if candidate != correct_text and candidate not in wrong_texts:
                    wrong_texts.append(candidate)

        collect(True)
        if len(wrong_texts) < 2:
            collect(False)
        if len(wrong_texts) < 2:
            return None
        rng.shuffle(wrong_texts)
        options = [correct_text] + wrong_texts[:2]
        return _mcq(
            f"اخْتَرِ الْإِعْرَابَ الصَّحِيحَ لِكَلِمَةِ «{token['word']}» فِي الْجُمْلَةِ.",
            options, correct_text,
            f"«{token['word']}» {_irob(token)}.",
            qtype="parse",
        )
    options = []
    for role in [correct] + distractors:
        text = _role_text(role)
        if text not in options:
            options.append(text)
    return _mcq(
        f"مَا إِعْرَابُ كَلِمَةِ «{token['word']}» فِي الْجُمْلَةِ؟",
        options, _role_text(correct),
        f"«{token['word']}» {_irob(token)}.",
    )


def _sign_question(token: dict, tokens: list[dict], rng: random.Random) -> dict | None:
    case = token.get("case")
    key = token.get("sign_key")
    if case not in LX.SIGN_OPTIONS or not key:
        return None
    if token["word"] == "الْآنَ":  # ظرف مبني على الفتح: لا يُسأل عن «علامة النصب» فيه
        return None
    correct = SIGN_EXPLAIN_WORD.get(key)
    options = [word for word in LX.SIGN_OPTIONS[case] if word != correct]
    if correct not in LX.SIGN_OPTIONS[case]:
        return None
    rng.shuffle(options)
    return _mcq(
        f"بِمَ {CASE_VERB.get(case, 'أُعْرِبَتْ')} كَلِمَةُ «{token['word']}» فِي الْجُمْلَةِ؟",
        [correct] + options[:2], correct,
        f"«{token['word']}» {_irob(token)}.",
    )


def _tap_question(token: dict, text: str, rng: random.Random) -> dict | None:
    if _occurrences(text, token["word"]) != 1:
        return None
    return {
        "type": "tap",
        "prompt": (
            f"اضْغَطْ عَلَى الْكَلِمَةِ الَّتِي تَدُلُّ عَلَى «{token['role']}» "
            "فِي الْقِطْعَةِ."
        ),
        "answer": token["word"],
        "explain": f"«{token['word']}» {_irob(token)}.",
    }


def _fill_question(token: dict, sentences: list[dict], rng: random.Random) -> dict | None:
    if token.get("entry") is None or _occurrences(_sentence_text(sentences), token["word"]) != 1:
        return None
    mutations = _mutations(token)
    if len(mutations) < 2:
        return None
    sentence = next((item for item in sentences if token in item["tokens"]), None)
    if sentence is None:
        return None
    blanked = _replace_word(sentence["text"], token["word"], "___")
    if blanked is None:
        return None
    options = [token["word"]] + [surface for surface, _ in mutations[:2]]
    return _mcq(
        f"أَكْمِلِ الْفَرَاغَ بِالْكَلِمَةِ الصَّحِيحَةِ: {blanked}",
        options, token["word"],
        f"«{token['word']}» {_irob(token)}، ولا يصح تغيير حركة آخره.",
        qtype="fill",
    )


def _parse_question(token: dict, tokens: list[dict], rng: random.Random) -> dict | None:
    return _role_question(token, "", tokens, rng, "parse")


def _number_form(token: dict, number: str) -> str | None:
    entry = token.get("entry")
    if entry is None:
        return None
    case = token.get("case") or "nom"
    if isinstance(entry, LX.Noun):
        return entry.surface(case, number=number, definite=token.get("definite", True))
    return entry.surface(case, number=number, gender=token.get("gender") or "m",
                         definite=token.get("definite", False))


def _dual_form(token: dict) -> str | None:
    return _number_form(token, "dual")


def _singular_variant(token: dict, case: str) -> str | None:
    """صورة المفرد من جمع سالم (لأنها تصلح خيارًا خطأً معقولًا)."""
    entry = token.get("entry")
    if not isinstance(entry, LX.Noun):
        return None
    definite = token.get("definite", True)
    base = entry.base if definite else LX.strip_al(entry.base)
    if entry.form == "sound_masc":
        if case == "nom":
            return base + ("ُ" if definite else "ٌ")
        if case == "gen":
            return base + ("ِ" if definite else "ٍ")
        return base + ("َ" if definite else "ًا")
    if entry.form in ("sound_fem_pl", "maqsur"):
        stem = entry.base if definite else LX.strip_al(entry.base)
        if entry.form == "sound_fem_pl":
            if not stem.endswith("َات"):
                return None
            stem = stem[: -len("َات")] + "َة"
        if case == "nom":
            return stem + ("ُ" if definite else "ٌ")
        if case == "gen":
            return stem + ("ِ" if definite else "ٍ")
        return stem + ("ً" if definite else "ً")
    return None


def _form_variants(token: dict, exclude: set[str]) -> list[str]:
    """صور إعرابية بديلة للكلمة (حالات وأعداد) لاستخدامها خيارات خطأ."""
    entry = token.get("entry")
    if entry is None:
        return []
    current = token.get("number") or "sg"
    numbers = [current]
    if current != "sg":
        numbers.append("sg")
    results: list[str] = []
    for case in ("nom", "acc", "gen"):
        for number in numbers:
            if isinstance(entry, LX.Noun):
                surface = entry.surface(case, number=number,
                                        definite=token.get("definite", True))
            else:
                surface = entry.surface(case, number=number,
                                        gender=token.get("gender") or "m",
                                        definite=token.get("definite", False))
            if surface not in exclude and surface not in results:
                results.append(surface)
        singular = _singular_variant(token, case)
        if singular and singular not in exclude and singular not in results:
            results.append(singular)
    return results


def _extra_variants(token: dict, case: str) -> list[str]:
    """صور بعدد مختلف (مثنى/جمع) لإبعاد الخطأ عن صورة الكلمة الخطأ نفسها."""
    entry = token.get("entry")
    if entry is None:
        return []
    current = token.get("number") or "sg"
    results: list[str] = []
    for number in ("dual", "pl", "sg"):
        if number == current:
            continue
        if isinstance(entry, LX.Noun):
            surface = entry.surface(case, number=number,
                                    definite=token.get("definite", True))
        else:
            surface = entry.surface(case, number=number,
                                    gender=token.get("gender") or "m",
                                    definite=token.get("definite", False))
        if surface not in results:
            results.append(surface)
    return results


def _correct_question(error: dict, rng: random.Random) -> dict | None:
    token = error["token"]
    correct = error["correct"]
    mutations = [surface for surface, _ in _mutations(token) if surface != error["wrong"]]
    options = [correct]
    for surface in _form_variants(token, {correct, error["wrong"]}):
        if surface not in options:
            options.append(surface)
    if len(options) < 3:
        for surface in _extra_variants(token, token.get("case") or "nom"):
            if surface not in options and surface != error["wrong"]:
                options.append(surface)
            if len(options) >= 3:
                break
    if len(options) < 3 and error["wrong"] not in options:
        options.append(error["wrong"])
    if len(options) < 3:
        return None
    options = options[:3]
    return _mcq(
        f"فِي الْقِطْعَةِ خَطَأٌ فِي كَلِمَةِ «{error['wrong']}». اخْتَرِ التَّصْحِيحَ الصَّحِيحَ.",
        options, correct,
        f"الصَّوَابُ «{correct}»؛ لِأَنَّهُ {_irob(token)}.",
        {"wrong": error["wrong"]},
        qtype="correct",
    )


def _dual_sentence(sentence: dict) -> str | None:
    pattern = sentence["pattern"]
    if not pattern.dual:
        return None
    texts = []
    for token in sentence["tokens"]:
        if token.get("key") in pattern.dual and token.get("entry") is not None:
            entry = token["entry"]
            if isinstance(entry, LX.Noun):
                texts.append(entry.surface(token["case"], number="dual",
                                           definite=token.get("definite", True)))
            else:
                texts.append(entry.surface(token["case"], number="dual",
                                           gender=token.get("gender") or "m",
                                           definite=token.get("definite", False)))
        else:
            texts.append(token["word"])
    if texts == [token["word"] for token in sentence["tokens"]]:
        return None
    return _render_words([dict(token, word=word)
                          for token, word in zip(sentence["tokens"], texts)],
                         pattern.tail)


def _dual_wrong(sentence: dict, rng: random.Random) -> str | None:
    pattern = sentence["pattern"]
    if not pattern.dual:
        return None
    target_key = pattern.dual[-1]
    texts = []
    changed = False
    for token in sentence["tokens"]:
        if token.get("key") == target_key and token.get("entry") is not None:
            entry = token["entry"]
            case = "acc" if token.get("case") != "acc" else "nom"
            if isinstance(entry, LX.Noun):
                texts.append(entry.surface(case, number="dual",
                                           definite=token.get("definite", True)))
            else:
                texts.append(entry.surface(case, number="dual",
                                           gender=token.get("gender") or "m",
                                           definite=token.get("definite", False)))
            changed = True
        elif token.get("key") in pattern.dual and token.get("entry") is not None:
            entry = token["entry"]
            if isinstance(entry, LX.Noun):
                texts.append(entry.surface(token["case"], number="dual",
                                           definite=token.get("definite", True)))
            else:
                texts.append(entry.surface(token["case"], number="dual",
                                           gender=token.get("gender") or "m",
                                           definite=token.get("definite", False)))
        else:
            texts.append(token["word"])
    if not changed:
        return None
    return _render_words([dict(token, word=word)
                          for token, word in zip(sentence["tokens"], texts)],
                         pattern.tail)


def _transform_question(sentences: list[dict], rng: random.Random) -> dict | None:
    for sentence in sentences:
        if not sentence["pattern"].dual:
            continue
        dual = _dual_sentence(sentence)
        wrong = _dual_wrong(sentence, rng)
        if not dual or not wrong or dual == wrong or dual == sentence["text"]:
            continue
        options = [dual, sentence["text"], wrong]
        return _mcq(
            f"حَوِّلِ الْجُمْلَةَ «{sentence['text']}» إِلَى الْمُثَنَّى، وَاخْتَرِ الصَّحِيحَ.",
            options, dual,
            f"الْمُثَنَّى يُرْفَعُ بِالْأَلِفِ: {dual}",
            qtype="transform",
        )
    # بديل: اختيار الجملة الصحيحة بعد تغيير حركة الكلمة
    tokens = [token for sentence in sentences for token in sentence["tokens"]]
    for token in tokens:
        if token.get("entry") is None:
            continue
        sentence = next(item for item in sentences if token in item["tokens"])
        if _occurrences(_sentence_text(sentences), token["word"]) != 1:
            continue
        mutations = _mutations(token)
        if len(mutations) < 2:
            continue
        variants = []
        for surface, _ in mutations[:2]:
            variant = _replace_word(sentence["text"], token["word"], surface)
            if variant:
                variants.append(variant)
        if len(variants) < 2:
            continue
        options = [sentence["text"]] + variants
        return _mcq(
            f"اخْتَرِ الْجُمْلَةَ الصَّحِيحَةَ فِي إِعْرَابِ كَلِمَةِ «{token['word']}».",
            options, sentence["text"],
            f"«{token['word']}» {_irob(token)}، ولا يصح تغيير حركة آخره.",
            qtype="transform",
        )
    return None


def _transform_from_error(error: dict, rng: random.Random) -> dict | None:
    token = error["token"]
    sentence = error["sentence"]
    correct_text = _replace_word(sentence["text"], error["wrong"], error["correct"])
    if not correct_text:
        return None
    options = [correct_text]
    for surface in _form_variants(token, {error["correct"], error["wrong"]}):
        variant = _replace_word(correct_text, error["correct"], surface)
        if variant and variant not in options:
            options.append(variant)
        if len(options) >= 3:
            break
    if len(options) < 3 and sentence["text"] not in options:
        options.append(sentence["text"])
    if len(options) < 3:
        return None
    return _mcq(
        "فِي الْقِطْعَةِ خَطَأٌ فِي كَلِمَةِ «" + error["wrong"]
        + "». اخْتَرِ الْجُمْلَةَ الصَّحِيحَةَ.",
        options[:3], correct_text,
        f"الصَّوَابُ «{error['correct']}»؛ {_irob(token)}.",
        qtype="transform",
    )


def _error_passage(sentences: list[dict], lesson: int, rng: random.Random) -> dict | None:
    focus = _focus_tokens(lesson, sentences)
    rng.shuffle(focus)
    rest = [token for token in _all_tokens(sentences) if token not in focus]
    rng.shuffle(rest)
    for token in focus + rest:
        if token.get("entry") is None:
            continue
        if _occurrences(_sentence_text(sentences), token["word"]) != 1:
            continue
        mutations = _mutations(token)
        if not mutations:
            continue
        wrong, _ = mutations[0]
        sentence = next(item for item in sentences if token in item["tokens"])
        old_text = sentence["text"]
        new_text = _replace_word(old_text, token["word"], wrong)
        if not new_text:
            continue
        if wrong in _sentence_text(sentences):
            continue
        correct_word = token["word"]
        token["word"] = wrong
        sentence["text"] = new_text
        return {"token": token, "wrong": wrong, "correct": correct_word,
                "sentence": sentence}
    return None



# ---------------------------------------------------------------------------
# تنويع صياغة الأسئلة (يحافظ على المعنى والإجابة، ويغيّر العبارة فقط)
# ---------------------------------------------------------------------------

_SIGN_NOUN = {"رُفِعَتْ": "رَفْعِ", "نُصِبَتْ": "نَصْبِ", "جُرَّتْ": "جَرِّ", "جُزِمَتْ": "جَزْمِ"}
_VARIANTS = [
    (r"^مَا نَوْعُ كَلِمَةِ «(.+)» فِي الْجُمْلَةِ؟$", [
        "مَا نَوْعُ كَلِمَةِ «{0}» فِي الْجُمْلَةِ؟",
        "«{0}» كَلِمَةٌ مِنْ أَيِّ نَوْعٍ؟",
        "إِلَى أَيِّ قِسْمٍ مِنْ أَقْسَامِ الْكَلَامِ تَنْتَمِي «{0}»؟",
        "صَنِّفِ الْكَلِمَةَ «{0}»: اسْمٌ أَمْ فِعْلٌ أَمْ حَرْفٌ؟",
        "فِي أَيِّ أَقْسَامِ الْكَلَامِ تَدْخُلُ «{0}»؟",
        "حَدِّدْ نَوْعَ «{0}» مِنْ بَيْنِ الْخِيَارَاتِ.",
        "الْكَلِمَةُ «{0}» هِيَ:"]),
    (r"^مَا إِعْرَابُ كَلِمَةِ «(.+)» فِي الْجُمْلَةِ؟$", [
        "مَا إِعْرَابُ كَلِمَةِ «{0}» فِي الْجُمْلَةِ؟",
        "أَيُّ مَوْقِعٍ إِعْرَابِيٍّ تَشْغَلُهُ «{0}»؟",
        "كَيْفَ تُعْرَبُ «{0}» فِي هَذِهِ الْقِطْعَةِ؟",
        "حَدِّدْ مَوْقِعَ «{0}» مِنَ الْإِعْرَابِ.",
        "«{0}» فِي الْقِطْعَةِ تُعْرَبُ:",
        "مَا الْوَظِيفَةُ النَّحْوِيَّةُ لِـ«{0}» هُنَا؟",
        "مَاذَا تُعْرَبُ «{0}» فِي هَذَا الْمَوْضِعِ؟",
        "اخْتَرْ إِعْرَابَ «{0}» الصَّحِيحَ.",
        "الْكَلِمَةُ «{0}» وَظِيفَتُهَا فِي الْجُمْلَةِ:",
        "عَيِّنْ مَوْقِعَ «{0}» الْإِعْرَابِيَّ."]),
    (r"^بِمَ (رُفِعَتْ|نُصِبَتْ|جُرَّتْ|جُزِمَتْ) كَلِمَةُ «(.+)» فِي الْجُمْلَةِ؟$", [
        "بِمَ {0} كَلِمَةُ «{1}» فِي الْجُمْلَةِ؟",
        "مَا عَلَامَةُ {2} «{1}» فِي الْجُمْلَةِ؟",
        "مَا الَّذِي دَلَّ عَلَى {2} «{1}»؟",
        "اخْتَرْ عَلَامَةَ {2} «{1}» الصَّحِيحَةَ.",
        "مَا سَبَبُ {2} «{1}» فِي الْجُمْلَةِ؟",
        "كَيْفَ ظَهَرَتْ عَلَامَةُ {2} «{1}»؟",
        "عَلَامَةُ {2} «{1}» هِيَ:"]),
    (r"^اخْتَرِ الْإِعْرَابَ الصَّحِيحَ لِكَلِمَةِ «(.+)» فِي الْجُمْلَةِ\.$", [
        "اخْتَرِ الْإِعْرَابَ الصَّحِيحَ لِكَلِمَةِ «{0}» فِي الْجُمْلَةِ.",
        "أَيُّ الْإِعْرَابَاتِ الْآتِيَةِ صَحِيحٌ لِكَلِمَةِ «{0}»؟",
        "أَعْرِبْ «{0}» بِاخْتِيَارِ الْإِجَابَةِ الصَّحِيحَةِ.",
        "كَيْفَ تُعْرَبُ «{0}» إِعْرَابًا كَامِلًا؟",
        "أَيُّ إِعْرَابٍ يُنَاسِبُ «{0}» فِي الْجُمْلَةِ؟",
        "اخْتَرِ الصَّوَابَ فِي إِعْرَابِ «{0}».",
        "الْإِعْرَابُ الْكَامِلُ لِكَلِمَةِ «{0}» هُوَ:"]),
    (r"^أَكْمِلِ الْفَرَاغَ بِالْكَلِمَةِ الصَّحِيحَةِ: (.+)$", [
        "أَكْمِلِ الْفَرَاغَ بِالْكَلِمَةِ الصَّحِيحَةِ: {0}",
        "ضَعْ فِي الْفَرَاغِ الْكَلِمَةَ بِحَرَكَتِهَا الصَّحِيحَةِ: {0}",
        "مَا الْكَلِمَةُ الَّتِي تَصِحُّ فِي الْفَرَاغِ؟ {0}",
        "اخْتَرِ مَا يُتِمُّ الْجُمْلَةَ تَمَامًا: {0}",
        "الْكَلِمَةُ الْمُنَاسِبَةُ لِلْفَرَاغِ هِيَ: {0}",
        "أَتْمِمِ الْجُمْلَةَ بِالْكَلِمَةِ الصَّحِيحَةِ ضَبْطًا: {0}",
        "اخْتَرِ الضَّبْطَ الصَّحِيحَ لِلْكَلِمَةِ النَّاقِصَةِ: {0}",
        "أَيُّ الْخِيَارَاتِ يَمْلَأُ الْفَرَاغَ فِي: {0}"]),
    (r"^اضْغَطْ عَلَى الْكَلِمَةِ الَّتِي تَدُلُّ عَلَى «(.+)» فِي الْقِطْعَةِ\.$", [
        "اضْغَطْ عَلَى الْكَلِمَةِ الَّتِي تَدُلُّ عَلَى «{0}» فِي الْقِطْعَةِ.",
        "ابْحَثْ فِي الْقِطْعَةِ عَنِ «{0}» وَاضْغَطْ عَلَيْهِ.",
        "أَيْنَ تَجِدُ «{0}» فِي الْقِطْعَةِ؟ اضْغَطْ عَلَيْهِ.",
        "حَدِّدْ فِي الْقِطْعَةِ الْكَلِمَةَ الَّتِي تُمَثِّلُ «{0}».",
        "أَيُّ كَلِمَةٍ فِي الْقِطْعَةِ تَقُومُ بِدَوْرِ «{0}»؟ اضْغَطْ عَلَيْهَا.",
        "لَوِّنْ بِالضَّغْطِ الْكَلِمَةَ الَّتِي إِعْرَابُهَا «{0}».",
        "اخْتَرْ مِنَ الْقِطْعَةِ كَلِمَةً إِعْرَابُهَا «{0}»."]),
    (r"^فِي الْقِطْعَةِ خَطَأٌ فِي كَلِمَةِ «(.+)»\. اخْتَرِ التَّصْحِيحَ الصَّحِيحَ\.$", [
        "فِي الْقِطْعَةِ خَطَأٌ فِي كَلِمَةِ «{0}». اخْتَرِ التَّصْحِيحَ الصَّحِيحَ.",
        "وَقَعَ خَطَأٌ فِي ضَبْطِ «{0}». مَا الصَّوَابُ؟",
        "كَلِمَةُ «{0}» فِي الْقِطْعَةِ غَيْرُ صَحِيحَةٍ. أَيُّ الْخِيَارَاتِ تُصَحِّحُهَا؟",
        "صَحِّحْ كَلِمَةَ «{0}» الَّتِي وَرَدَتْ خَطَأً.",
        "اكْتَشَفْنَا خَطَأً فِي «{0}»؛ اخْتَرِ الصَّوَابَ."]),
    (r"^اخْتَرِ الْجُمْلَةَ الصَّحِيحَةَ فِي إِعْرَابِ كَلِمَةِ «(.+)»\.$", [
        "اخْتَرِ الْجُمْلَةَ الصَّحِيحَةَ فِي إِعْرَابِ كَلِمَةِ «{0}».",
        "أَيُّ الْعِبَارَاتِ الْآتِيَةِ تُعْرِبُ «{0}» إِعْرَابًا صَحِيحًا؟",
        "اخْتَرِ الْعِبَارَةَ الَّتِي تُصِيبُ فِي إِعْرَابِ «{0}».",
        "أَيُّ الْخِيَارَاتِ الْآتِيَةِ تَصِفُ إِعْرَابَ «{0}» وَصْفًا سَلِيمًا؟"]),
]


GLOBAL_SEEN: set = set()
RELAX = [False]
ALT_LESSONS: set = set()


def _qkey(question: dict) -> tuple:
    import re as _re
    prompt = question.get("prompt", "")
    qtype = question["type"]
    m = _re.search(r"«([^»]+)»", prompt)
    base = m.group(1) if m else prompt
    if qtype == "fill":
        mm = _re.search(r"[^:؟]*___[^:؟]*", prompt)
        base = mm.group(0).strip() if mm else prompt
    opts = question.get("options")
    if opts:
        ans = opts[question["answer"]] if isinstance(question["answer"], int) else question["answer"]
        return (qtype, base, frozenset(opts), ans)
    return (qtype, base, question.get("answer"))


def _vary_prompt(prompt: str, rng: random.Random) -> str:
    import re as _re
    for pattern, templates in _VARIANTS:
        match = _re.match(pattern, prompt)
        if not match:
            continue
        groups = list(match.groups())
        if len(groups) == 2 and groups[0] in _SIGN_NOUN:
            groups.append(_SIGN_NOUN[groups[0]])
        return rng.choice(templates).format(*groups)
    return prompt


def build_questions(lesson: int, level: int, sentences: list[dict],
                    error: dict | None, rng: random.Random) -> list[dict]:
    global RNG
    RNG = rng
    text = _sentence_text(sentences)
    tokens = _all_tokens(sentences)
    focus = _focus_tokens(lesson, sentences)
    pool = focus or _fallback_tokens(sentences)
    mode = "pos" if lesson in POS_MODE_LESSONS else (
        "parse" if lesson in PARSE_MODE_LESSONS else "role")
    plans = {
        1: ["role"],
        2: ["role", "tap"],
        3: ["role", "sign", "tap"],
        4: ["role", "fill", "tap", "transform"],
        5: ["parse", "correct", "fill", "transform", "sign"],
        6: ["parse", "fill", "role", "tap", "sign"],
        7: ["parse", "correct", "transform", "fill", "role", "tap"],
    }[level]
    if lesson >= 31 or lesson in ALT_LESSONS:
        alt = {
            2: [["role", "tap"], ["fill", "tap"], ["role", "fill"]],
            3: [["role", "sign", "tap"], ["fill", "role", "tap"], ["role", "fill", "sign"], ["fill", "sign", "tap"]],
            4: [["role", "fill", "tap", "transform"], ["fill", "role", "fill", "tap"], ["fill", "sign", "role", "transform"]],
            5: [["parse", "correct", "fill", "transform", "sign"], ["parse", "correct", "fill", "fill", "role"], ["fill", "correct", "parse", "transform", "tap"]],
            6: [["parse", "fill", "role", "tap", "sign"], ["fill", "parse", "fill", "role", "sign"], ["parse", "fill", "fill", "tap", "role"]],
            7: [["parse", "correct", "transform", "fill", "role", "tap"], ["parse", "correct", "transform", "fill", "fill", "sign"], ["fill", "correct", "transform", "parse", "tap", "fill"]],
        }
        if level in alt:
            plans = rng.choice(alt[level])
    questions: list[dict] = []
    used: set[int] = set()
    seen: set[tuple] = set()
    local_keys: list = []

    error_token_id = id(error["token"]) if error else None
    error_sentence = error["sentence"] if error else None
    banned = {error_token_id} if error_token_id else set()

    def add(kind: str) -> bool:
        nonlocal questions
        skip = banned
        candidates = [token for token in pool if id(token) not in used
                      and id(token) != error_token_id and id(token) not in skip]
        if not candidates:
            candidates = [token for token in tokens if id(token) not in used
                          and id(token) != error_token_id and id(token) not in skip]
        if not candidates:
            candidates = [token for token in pool if id(token) != error_token_id
                          and id(token) not in skip]
        if not candidates:
            candidates = [token for token in tokens if id(token) != error_token_id
                          and id(token) not in skip]
        rng.shuffle(candidates)
        if kind == "fill" and lesson in ALT_LESSONS:
            have = {id(t) for t in candidates}
            extra = [t for t in tokens if id(t) not in have and id(t) not in used
                     and id(t) != error_token_id and t.get("entry") is not None]
            rng.shuffle(extra)
            candidates = candidates + extra
        for token in candidates:
            question = None
            if kind == "role":
                question = _role_question(token, text, tokens, rng, mode)
            elif kind == "sign":
                question = _sign_question(token, tokens, rng)
            elif kind == "tap":
                question = _tap_question(token, text, rng)
            elif kind == "fill":
                fill_sentences = [sentence for sentence in sentences
                                  if not (error and error["wrong"] in sentence["text"])]
                question = _fill_question(token, fill_sentences, rng)
            elif kind == "parse":
                question = _parse_question(token, tokens, rng)
            elif kind == "correct":
                if error is None:
                    return False
                question = _correct_question(error, rng)
                token = error["token"]
            elif kind == "transform":
                if error is not None:
                    question = _transform_from_error(error, rng)
                if question is None:
                    usable = [sentence for sentence in sentences
                              if not (error and error["wrong"] in sentence["text"])]
                    question = _transform_question(usable, rng)
            if question is None:
                continue
            question["prompt"] = _vary_prompt(question["prompt"], rng)
            if lesson >= 31 and ((_qkey(question) in GLOBAL_SEEN and not (
                    RELAX[0] and question["type"] in ("correct", "transform")))
                                 or _qkey(question) in {k for k in local_keys}):
                continue
            signature = (
                question.get("prompt"),
                tuple(question.get("options") or []),
                question.get("answer") if question["type"] == "tap" else None,
            )
            if signature in seen:
                continue
            seen.add(signature)
            local_keys.append(_qkey(question))
            used.add(id(token))
            questions.append(question)
            return True
        return False

    fallbacks = ["role", "sign", "tap", "fill", "parse", "transform"]
    for kind in plans:
        if add(kind):
            continue
        for fallback in fallbacks:
            if fallback == kind:
                continue
            if add(fallback):
                break
    target = QUESTION_COUNTS[level]
    guard = 0
    while len(questions) < target and guard < 40:
        guard += 1
        added = False
        for fallback in ["role", "sign", "tap", "fill"]:
            if add(fallback):
                added = True
                break
        if not added:
            break
    questions = questions[:target]
    build_questions.last_keys = [_qkey(q) for q in questions]
    return questions


# ---------------------------------------------------------------------------
# بناء القطع
# ---------------------------------------------------------------------------


def focus_patterns(lesson: int) -> list:
    return [pattern for pattern in PATTERNS if lesson in pattern.focus]


def review_patterns(lesson: int) -> list:
    return [pattern for pattern in PATTERNS
            if lesson not in pattern.focus and any(focus < lesson for focus in pattern.focus)]


def agreement_error(tokens: list[dict]) -> bool:
    """مبتدأ مؤنث (ينتهي بتاء مربوطة) يليه فعل مضارع مذكر، أو العكس: مرفوض."""
    for first, second in zip(tokens, tokens[1:]):
        if first.get("role") == "مبتدأ" and second.get("role") == "فعل مضارع":
            bare = "".join(ch for ch in first["word"] if "\u0621" <= ch <= "\u064A")
            fem = bare.endswith("ة") and not bare.endswith("ات")
            lead = second["word"][:1]
            if (fem and lead == "ي") or (not fem and lead == "ت" and not bare.endswith("ات")):
                return True
    return False


def assemble(lesson: int, level: int, rng: random.Random) -> list[dict] | None:
    focus = focus_patterns(lesson)
    review = review_patterns(lesson)
    if not focus:
        raise SystemExit(f"لا إطار للدرس {lesson}")
    count = rng.choice(SHAPES[level])
    patterns = [rng.choice(focus)]
    others = review if (review and level >= 2) else focus
    for _ in range(count - 1):
        available = [pattern for pattern in others if pattern not in patterns]
        if not available:
            available = [pattern for pattern in others if pattern.pid != patterns[-1].pid]
        if not available:
            available = others
        patterns.append(rng.choice(available))
    sentences = []
    seen_texts = set()
    for pattern in patterns:
        built = instantiate(pattern, rng)
        if built is None:
            return None
        key = C.normalized_text(built["text"])
        if key in seen_texts:
            return None
        seen_texts.add(key)
        sentences.append(built)
    low, high = WORDS[level]
    used_words = {token["word"] for sentence in sentences for token in sentence["tokens"]}
    touched: set[int] = set()
    added_count = 0
    guard = 0
    max_adjuncts = len(sentences)
    while (C.word_count(_sentence_text(sentences)) < low and guard < 12
           and added_count < max_adjuncts):
        guard += 1
        if C.word_count(_sentence_text(sentences)) + 1 > high:
            break
        options = [
            adjunct for adjunct in ADJUNCTS
            if all(token["word"] not in used_words for token in adjunct)
        ]
        if not options:
            break
        free = [sentence for sentence in sentences
                if id(sentence) not in touched
                and not any("ظرف" in token["role"] for token in sentence["tokens"])]
        if not free:
            break
        target = rng.choice(free)
        options = [adjunct for adjunct in options
                   if SEM.adjunct_ok(target["tokens"], [token["word"] for token in adjunct])]
        if not options:
            continue
        adjunct = rng.choice(options)
        extra = [dict(token) for token in adjunct]
        words = [token["word"] for token in extra]
        if set(words) & used_words:
            continue
        if C.word_count(_sentence_text(sentences)) + len(words) > high:
            continue
        target["text"] = target["text"][:-1] + " " + " ".join(words) + target["pattern"].tail
        target["tokens"].extend(extra)
        used_words.update(words)
        touched.add(id(target))
        added_count += 1
    for sentence in sentences:
        if agreement_error(sentence["tokens"]):
            return None
    text = _sentence_text(sentences)
    words = C.word_count(text)
    if not low <= words <= high:
        return None
    count_sentences = C.sentence_count(text)
    low, high = SENTENCES[level]
    if not low <= count_sentences <= high:
        return None
    if not _focus_tokens(lesson, sentences):
        return None
    return sentences


def build_level(lesson: int, level: int, existing: set[str],
                rng: random.Random) -> list[dict]:
    passages = []
    attempts = 0
    while len(passages) < C.PASSAGES_PER_LEVEL:
        attempts += 1
        RELAX[0] = attempts > 1200
        if attempts > 4000:
            raise SystemExit(
                f"تعذر إنتاج ١٠ قطع فريدة للدرس {lesson} المستوى {level} "
                f"(نجح {len(passages)})"
            )
        sentences = assemble(lesson, level, rng)
        if sentences is None:
            continue
        error = None
        if level in (5, 7):
            error = _error_passage(sentences, lesson, rng)
            if error is None:
                continue
        text = _sentence_text(sentences)
        key = C.normalized_text(text)
        if key in existing:
            continue
        questions = build_questions(lesson, level, sentences, error, rng)
        if len(questions) != QUESTION_COUNTS[level]:
            continue
        if any(need not in {q["type"] for q in questions}
               for need in C.LEVEL_REQUIRED_TYPES.get(level, ())):
            continue
        if error is not None and "correct" not in {q["type"] for q in questions}:
            continue  # نص فيه خطأ مقصود بلا سؤال تصحيح يظهر كخطأ حقيقي
        for index, question in enumerate(questions, start=1):
            question["id"] = f"q{index}"
        existing.add(key)
        if lesson >= 31:
            GLOBAL_SEEN.update(build_questions.last_keys)
        sequence = len(passages) + 1
        passages.append({
            "id": f"L{lesson:02d}-L{level}-{sequence:04d}",
            "lesson": lesson,
            "level": level,
            "text": text,
            "source": rng.choice(["حياة مدرسية", "أسرة", "طبيعة", "موقف يومي", "حكمة"]),
            "questions": questions,
        })
    return passages


# ---------------------------------------------------------------------------
# محتوى الدروس
# ---------------------------------------------------------------------------


def build_examples(lesson: int, rng: random.Random) -> list[dict]:
    patterns = focus_patterns(lesson)
    examples = []
    seen = set()
    guard = 0
    while len(examples) < C.EXAMPLES_PER_LESSON and guard < 500:
        guard += 1
        pattern = rng.choice(patterns)
        built = instantiate(pattern, rng)
        if built is None:
            continue
        key = C.normalized_text(built["text"])
        if key in seen:
            continue
        seen.add(key)
        examples.append({
            "sentence": built["text"],
            "parsing": [
                {"word": token["word"], "role": token["role"], "sign": token["sign"]}
                for token in built["tokens"]
            ],
        })
    if len(examples) < C.EXAMPLES_PER_LESSON:
        raise SystemExit(f"تعذر بناء أمثلة الدرس {lesson}")
    return examples


def update_lessons(rng: random.Random, only: set[int]) -> int:
    data = json.loads(LESSONS_FILE.read_text(encoding="utf-8"))
    lessons = data["lessons"]
    updated = 0
    for lesson in lessons:
        lesson_id = lesson["id"]
        if lesson_id not in only or lesson_id <= 5:
            continue
        meta = META.get(lesson_id)
        if meta is None:
            raise SystemExit(f"لا شرح للدرس {lesson_id}")
        lesson["ready"] = True
        lesson["explanation"] = meta["explanation"]
        lesson["ruleTable"] = meta["ruleTable"]
        lesson["tip"] = meta["tip"]
        lesson["examples"] = build_examples(lesson_id, rng)
        updated += 1
    data["schema"] = C.SCHEMA_LESSONS
    LESSONS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return updated


# ---------------------------------------------------------------------------
# التوليد
# ---------------------------------------------------------------------------


def parse_ranges(value: str) -> set[int]:
    result: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            result.update(range(int(start), int(end) + 1))
        elif part:
            result.add(int(part))
    return result


def texts_in_file(path: Path) -> set[str]:
    texts: set[str] = set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return texts
    for passage in data.get("passages", []):
        if isinstance(passage, dict) and isinstance(passage.get("text"), str):
            texts.add(C.normalized_text(passage["text"]))
    return texts


def read_existing_texts() -> set[str]:
    texts = set()
    if PASSAGES.exists():
        for path in PASSAGES.glob("L*/level*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            for passage in data.get("passages", []):
                if isinstance(passage, dict) and isinstance(passage.get("text"), str):
                    texts.add(C.normalized_text(passage["text"]))
    return texts


def generate(lessons: set[int], levels: set[int], only_missing: bool,
             dry_run: bool) -> None:
    rng = random.Random(20251117)
    existing = read_existing_texts()
    total_passages = 0
    for lesson in sorted(lessons):
        GLOBAL_SEEN.clear()
        lesson_dir = PASSAGES / f"L{lesson:02d}"
        for level in sorted(levels):
            path = lesson_dir / f"level{level}.json"
            if only_missing and path.exists():
                continue
            if path.exists():
                mine = texts_in_file(path)
                others = set()
                for other_path in PASSAGES.glob("L*/level*.json"):
                    if other_path != path:
                        others |= texts_in_file(other_path)
                existing -= (mine - others)
            passages = build_level(lesson, level, existing, random.Random(
                20251117 + lesson * 101 + level + int(__import__("os").environ.get("NAHW_SEED_OFFSET", "0"))))
            total_passages += len(passages)
            if dry_run:
                print(f"L{lesson:02d} م{level}: {len(passages)} قطعة (تجربة)")
                continue
            lesson_dir.mkdir(parents=True, exist_ok=True)
            payload = {
                "lesson": lesson,
                "level": level,
                "passages": passages,
            }
            path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=1) + "\n",
                encoding="utf-8",
            )
        print(f"L{lesson:02d}: {'جاهز' if not dry_run else 'مخطط'}")

    if not dry_run:
        updated = update_lessons(random.Random(777), lessons)
        print(f"دروس محدّثة في lessons.json: {updated}")
    print(f"قطع مولّدة: {total_passages}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="توليد محتوى منصة النحو من الأُطر والمعجم.")
    parser.add_argument("--lessons", default="1-53", help="نطاق الدروس، مثل 6-10 أو 6,8,11")
    parser.add_argument("--levels", default="1-7", help="المستويات، مثل 1-5")
    parser.add_argument("--dry-run", action="store_true", help="عرض الخطة دون كتابة")
    parser.add_argument("--overwrite", action="store_true",
                        help="إعادة توليد الملفات الموجودة (الافتراضي: تخطيها)")
    args = parser.parse_args(argv)

    lessons = parse_ranges(args.lessons)
    levels = {level for level in parse_ranges(args.levels) if level in C.LEVELS}
    if not levels:
        print("لا مستويات صالحة")
        return 1
    generate(lessons, levels, only_missing=not args.overwrite, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


