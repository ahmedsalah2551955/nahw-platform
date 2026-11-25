"""lexicon.py — معجم مولّد المحتوى: أسماء وصفات وأدوات اشتقاق صور الإعراب.

كل الكلمات مشكولة. الصور تُشتق من جذع الاسم (مع «أل» أو بدونها)، وعلامات الإعراب
تُبنى من الحالة والعدد والصيغة، فلا تُكتب العلامات يدويًا لكل مثال.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# الصور والعلامات
# ---------------------------------------------------------------------------

DIACRITIC = {"nom": "ُ", "acc": "َ", "gen": "ِ"}
TANWIN = {"nom": "ٌ", "acc": "ً", "gen": "ٍ"}

CASE_SIGN = {
    "nom": {
        "triptote": ("مرفوع وعلامة رفعه الضمة الظاهرة.", "damma", "الضمة"),
        "dual": ("مرفوع وعلامة رفعه الألف لأنه مثنى.", "alif", "الألف"),
        "sound_masc": ("مرفوع وعلامة رفعه الواو لأنه جمع مذكر سالم.", "waw", "الواو"),
        "sound_fem_pl": ("مرفوع وعلامة رفعه الضمة لأنه جمع مؤنث سالم.", "damma", "الضمة"),
        "diptote": ("مرفوع وعلامة رفعه الضمة الظاهرة.", "damma", "الضمة"),
        "maqsur": ("مرفوع وعلامة رفعه الضمة المقدرة على الألف منع من ظهورها التعذر.", "damma", "الضمة"),
    },
    "acc": {
        "triptote": ("منصوب وعلامة نصبه الفتحة الظاهرة.", "fatha", "الفتحة"),
        "dual": ("منصوب وعلامة نصبه الياء لأنه مثنى.", "ya", "الياء"),
        "sound_masc": ("منصوب وعلامة نصبه الياء لأنه جمع مذكر سالم.", "ya", "الياء"),
        "sound_fem_pl": (
            "منصوب وعلامة نصبه الكسرة نيابة عن الفتحة لأنه جمع مؤنث سالم.",
            "kasra",
            "الكسرة",
        ),
        "diptote": ("منصوب وعلامة نصبه الفتحة الظاهرة.", "fatha", "الفتحة"),
        "maqsur": ("منصوب وعلامة نصبه الفتحة المقدرة على الألف منع من ظهورها التعذر.", "fatha", "الفتحة"),
    },
    "gen": {
        "triptote": ("مجرور وعلامة جره الكسرة الظاهرة.", "kasra", "الكسرة"),
        "dual": ("مجرور وعلامة جره الياء لأنه مثنى.", "ya", "الياء"),
        "sound_masc": ("مجرور وعلامة جره الياء لأنه جمع مذكر سالم.", "ya", "الياء"),
        "sound_fem_pl": ("مجرور وعلامة جره الكسرة لأنه جمع مؤنث سالم.", "kasra", "الكسرة"),
        "diptote": (
            "مجرور وعلامة جره الفتحة نيابة عن الكسرة لأنه ممنوع من الصرف.",
            "fatha",
            "الفتحة",
        ),
        "maqsur": ("مجرور وعلامة جره الكسرة المقدرة على الألف منع من ظهورها التعذر.", "kasra", "الكسرة"),
    },
}


def strip_al(base: str) -> str:
    """يحذف «أل» من بداية كلمة مشكولة (مع أو بدون سكون اللام)."""
    if base.startswith("الْ"):
        rest = base[3:]
    elif base.startswith("ال"):
        rest = base[2:]
        # شدة الحرف الأول جاءت من إدغام لام «أل»
        rest = rest.replace("\u0651", "", 1)
    else:
        rest = base
    if rest.startswith("ِ"):
        rest = rest[1:]
    return rest


SUN_LETTERS = set("تثدذرزسشصضطظلن")


def def_prefixed(base: str) -> str:
    """يضيف «أل» مع إدغام لام التعريف في الحروف الشمسية."""
    if base and base[0] in SUN_LETTERS:
        return "ال" + base[0] + "\u0651" + base[1:]
    return "الْ" + base


def _tanwin_acc(stem: str) -> str:
    """تنوين النصب: ألف بعد الفتحة إلا في المنتهي بتاء مربوطة أو ألف. """
    if stem.endswith("ة") or stem.endswith("اء") or stem.endswith("ى"):
        return stem + "ً"
    return stem + "ًا"


# ---------------------------------------------------------------------------
# الأسماء
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Noun:
    key: str
    base: str  # مع «أل» في المفرد، أو جذع الجمع، بلا حركة الإعراب الأخيرة
    gender: str = "m"
    human: bool = True
    form: str = "triptote"  # triptote | diptote | sound_masc | sound_fem_pl
    number: str = "sg"  # sg | pl
    tags: tuple = field(default_factory=tuple)
    indefinite_only: bool = False

    def surface(self, case: str, number: str | None = None, definite: bool = True) -> str:
        number = number or self.number
        base = self.base
        if self.form == "maqsur":
            return base if definite else strip_al(base)[:-2] + "ًى"
        if self.form == "sound_masc":
            stem = base if definite else strip_al(base)
            return stem + ("ُونَ" if case == "nom" else "ِينَ")
        if self.form == "sound_fem_pl":
            stem = base if definite else strip_al(base)
            if definite:
                return stem + ("ُ" if case == "nom" else "ِ")
            return stem + ("ٌ" if case == "nom" else "ٍ")
        if number == "dual":
            stem = base if definite else strip_al(base)
            if stem.endswith("ة"):
                stem = stem[:-1] + "ت"
            return stem + ("َانِ" if case == "nom" else "َيْنِ")
        if definite:
            return base + DIACRITIC[case]
        stem = strip_al(base)
        if self.form == "diptote":
            return stem + ("ُ" if case == "nom" else "َ")
        if case == "nom":
            return stem + "ٌ"
        if case == "gen":
            return stem + "ٍ"
        return _tanwin_acc(stem)

    def sign(self, case: str, number: str | None = None) -> tuple[str, str, str]:
        number = number or self.number
        if self.form == "maqsur":
            return CASE_SIGN[case]["maqsur"]
        form = self.form
        if number == "dual":
            form = "dual"
        elif self.form == "sound_masc" and number == "sg":
            form = "triptote"
        elif self.form == "sound_fem_pl" and number == "sg":
            form = "triptote"
        table = CASE_SIGN[case]
        if form in table:
            return table[form]
        return table["triptote"]


THINGS = [
    Noun("kitab", "الْكِتَاب", tags=("thing",)),
    Noun("qalam", "الْقَلَم", tags=("thing",)),
    Noun("bab", "الْبَاب", tags=("thing",)),
    Noun("dars", "الدَّرْس", tags=("thing",)),
    Noun("haqiba", "الْحَقِيبَة", "f", tags=("thing",)),
    Noun("sa3a", "السَّاعَة", "f", tags=("thing",)),
    Noun("miftah", "الْمِفْتَاح", tags=("thing",)),
    Noun("kursi", "الْكُرْسِيّ", tags=("thing",)),
    Noun("ta3am", "الطَّعَام", tags=("thing",)),
    Noun("thawb", "الثَّوْب", tags=("thing",)),
    Noun("haql", "الْحَقْل", tags=("thing",)),
    Noun("nahr", "النَّهْر", tags=("thing",)),
    Noun("bustan", "الْبُسْتَان", tags=("thing",)),
    Noun("usfur", "الْعُصْفُور", tags=("thing", "animal")),
    Noun("qamar", "الْقَمَر", tags=("thing",)),
    Noun("bayt", "الْبَيْت", tags=("thing",)),
    Noun("maktab", "الْمَكْتَب", tags=("thing",)),
    Noun("sayyara", "السَّيَّارَة", "f", tags=("thing",)),
    Noun("hatif", "الْهَاتِف", tags=("thing",)),
    Noun("shari3", "الشَّارِع", tags=("thing",)),
    Noun("jidar", "الْجِدَار", tags=("thing",)),
    Noun("nafidha", "النَّافِذَة", "f", tags=("thing",)),
    Noun("warda", "الْوَرْدَة", "f", tags=("thing",)),
    Noun("shajara", "الشَّجَرَة", "f", tags=("thing",)),
    Noun("kub", "الْكُوب", tags=("thing",)),
    Noun("sura", "الصُّورَة", "f", tags=("thing",)),
    Noun("risala", "الرِّسَالَة", "f", tags=("thing",)),
    Noun("lawh", "اللَّوْح", tags=("thing",)),
    Noun("fasl", "الْفَصْل", tags=("thing",)),
    Noun("mal3ab", "الْمَلْعَب", tags=("thing",)),
    Noun("waqib", "الْوَاجِب", tags=("thing",)),
    Noun("qissa", "الْقِصَّة", "f", tags=("thing",)),
    Noun("tawila", "الطَّاوِلَة", "f", tags=("thing",)),
    Noun("sabbura", "السَّبُّورَة", "f", tags=("thing",)),
    Noun("daftar", "الدَّفْتَر", tags=("thing",)),
    Noun("kurrasa", "الْكُرَّاسَة", "f", tags=("thing",)),
    Noun("hafila", "الْحَافِلَة", "f", tags=("thing",)),
    Noun("khasub", "الْحَاسُوب", tags=("thing",)),
    Noun("raf", "الرَّفّ", tags=("thing",)),
]

PERSONS = [
    Noun("talib", "الطَّالِب", tags=("person",)),
    Noun("mu3allim", "الْمُعَلِّم", tags=("person",)),
    Noun("walad", "الْوَلَد", tags=("person",)),
    Noun("ab", "الْأَب", tags=("person",)),
    Noun("umm", "الْأُمّ", "f", tags=("person",)),
    Noun("akh", "الْأَخ", tags=("person",)),
    Noun("ukht", "الْأُخْت", "f", tags=("person",)),
    Noun("fallah", "الْفَلَّاح", tags=("person",)),
    Noun("tabib", "الطَّبِيب", tags=("person",)),
    Noun("muhandis", "الْمُهَنْدِس", tags=("person",)),
    Noun("3amil", "الْعَامِل", tags=("person",)),
    Noun("tajir", "التَّاجِر", tags=("person",)),
    Noun("jar", "الْجَار", tags=("person",)),
    Noun("sadiq", "الصَّدِيق", tags=("person",)),
    Noun("musafir", "الْمُسَافِر", tags=("person",)),
    Noun("khabbaz", "الْخَبَّاز", tags=("person",)),
    Noun("najjar", "النَّجَّار", tags=("person",)),
    Noun("qaid", "الْقَائِد", tags=("person",)),
    Noun("baia3", "الْبَائِع", tags=("person",)),
    Noun("haris", "الْحَارِس", tags=("person",)),
    Noun("mumarrida", "الْمُمَرِّضَة", "f", tags=("person",)),
    Noun("mu3allima", "الْمُعَلِّمَة", "f", tags=("person",)),
    Noun("mudarris", "الْمُدَرِّس", tags=("person",)),
    Noun("sayyad", "الصَّيَّاد", tags=("person",)),
    Noun("shurti", "الشُّرْطِيّ", tags=("person",)),
]

PLACES = [
    Noun("madrasa", "الْمَدْرَسَة", "f", tags=("place",)),
    Noun("hadiqa", "الْحَدِيقَة", "f", tags=("place",)),
    Noun("suq", "السُّوق", "f", tags=("place",)),
    Noun("masjid", "الْمَسْجِد", tags=("place",)),
    Noun("madina", "الْمَدِينَة", "f", tags=("place",)),
    Noun("qarya", "الْقَرْيَة", "f", tags=("place",)),
    Noun("maktaba", "الْمَكْتَبَة", "f", tags=("place",)),
    Noun("mustashfa", "الْمُسْتَشْفَى", form="maqsur", tags=("place",)),
    Noun("tariq", "الطَّرِيق", tags=("place",)),
    Noun("fina", "الْفِنَاء", tags=("place",)),
    Noun("maydan", "الْمَيْدَان", tags=("place",)),
    Noun("ghurfa", "الْغُرْفَة", "f", tags=("place",)),
    Noun("mazra3a", "الْمَزْرَعَة", "f", tags=("place",)),
    Noun("mahatta", "الْمَحَطَّة", "f", tags=("place",)),
    Noun("matbakh", "الْمَطْبَخ", tags=("place",)),
    Noun("qa3a", "الْقَاعَة", "f", tags=("place",)),
    Noun("dar", "الدَّار", "f", tags=("place",)),
    Noun("mulhaq", "الْمُلْحَق", tags=("place",)),
]

ABSTRACTS = [
    Noun("3ilm", "الْعِلْم", tags=("abstract",)),
    Noun("3amal", "الْعَمَل", tags=("abstract",)),
    Noun("najah", "النَّجَاح", tags=("abstract",)),
    Noun("sabr", "الصَّبْر", tags=("abstract",)),
    Noun("adab", "الْأَدَب", tags=("abstract",)),
    Noun("nur", "النُّور", tags=("abstract",)),
    Noun("ijtihad", "الِاجْتِهَاد", tags=("abstract",)),
    Noun("ta3awun", "التَّعَاوُن", tags=("abstract",)),
    Noun("amal", "الْأَمَل", tags=("abstract",)),
    Noun("hubb", "الْحُبّ", tags=("abstract",)),
    Noun("fahm", "الْفَهْم", tags=("abstract",)),
    Noun("hiwar", "الْحِوَار", tags=("abstract",)),
    Noun("khuluq", "الْخُلُق", tags=("abstract",)),
    Noun("waqt", "الْوَقْت", tags=("abstract",)),
    Noun("imtihan", "الِامْتِحَان", tags=("abstract",)),
    Noun("tafawwuq", "التَّفَوُّق", tags=("abstract",)),
    Noun("mal", "الْمَال", tags=("abstract",)),
    Noun("jah", "الْجَاه", tags=("abstract",)),
    Noun("lahw", "اللَّهْو", tags=("abstract",)),
    Noun("daraj", "الدَّرَجَات", "f", False, "triptote", "pl", ("abstract",)),
]

ANIMALS = [
    Noun("tair", "الطَّائِر", tags=("thing", "animal")),
    Noun("qitt", "الْقِطّ", tags=("thing", "animal")),
    Noun("hisan", "الْحِصَان", tags=("thing", "animal")),
    Noun("asad", "الْأَسَد", tags=("thing", "animal")),
    Noun("nahla", "النَّحْلَة", "f", tags=("thing", "animal")),
    Noun("farasha", "الْفَرَاشَة", "f", tags=("thing", "animal")),
]

# أسماء بصيغة جمع (جذع الجمع). جمع التكسير يعامل معاملة المفرد في الحركات.
BROKEN_PLURALS = [
    Noun("kutub", "الْكُتُب", "f", False, "triptote", "pl", ("thing",)),
    Noun("aqlam", "الْأَقْلَام", "f", False, "triptote", "pl", ("thing",)),
    Noun("abwab", "الْأَبْوَاب", "f", False, "triptote", "pl", ("thing",)),
    Noun("durus", "الدُّرُوس", "f", False, "triptote", "pl", ("thing",)),
    Noun("tullab", "الطُّلَّاب", "m", True, "triptote", "pl", ("person",)),
    Noun("mu3allimun", "الْمُعَلِّم", "m", True, "sound_masc", "pl", ("person",)),
    Noun("mu3allimat", "الْمُعَلِّمَات", "f", True, "sound_fem_pl", "pl", ("person",)),
    Noun("muhandisun", "الْمُهَنْدِس", "m", True, "sound_masc", "pl", ("person",)),
    Noun("hadaiq", "الْحَدَائِق", "f", False, "triptote", "pl", ("place",)),
    Noun("majarid", "الْمَجَارِد", "f", False, "triptote", "pl", ("thing",)),
    Noun("asdiqa", "الْأَصْدِقَاء", "m", True, "triptote", "pl", ("person",)),
    Noun("zuhur", "الزُّهُور", "f", False, "triptote", "pl", ("thing",)),
    Noun("talibat", "الطَّالِبَات", "f", True, "sound_fem_pl", "pl", ("person",)),
    Noun("mumarridat", "الْمُمَرِّضَات", "f", True, "sound_fem_pl", "pl", ("person",)),
    Noun("fallahun", "الْفَلَّاح", "m", True, "sound_masc", "pl", ("person",)),
    Noun("3amilun", "الْعَامِل", "m", True, "sound_masc", "pl", ("person",)),
    Noun("tujjar", "التُّجَّار", "m", True, "triptote", "pl", ("person",)),
    Noun("atibba", "الْأَطِبَّاء", "m", True, "triptote", "pl", ("person",)),
]

# الأسماء الخمسة: صور صريحة.
FIVE_NOUNS = {
    "أَبُوهُ": ("alif_forms", {
        "nom": ("أَبُوهُ", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "waw", "الواو"),
        "acc": ("أَبَاهُ", "منصوب وعلامة نصبه الألف لأنه من الأسماء الخمسة.", "alif", "الألف"),
        "gen": ("أَبِيهِ", "مجرور وعلامة جره الياء لأنه من الأسماء الخمسة.", "ya", "الياء"),
    }),
    "أَخُوهُ": ("alif_forms", {
        "nom": ("أَخُوهُ", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "waw", "الواو"),
        "acc": ("أَخَاهُ", "منصوب وعلامة نصبه الألف لأنه من الأسماء الخمسة.", "alif", "الألف"),
        "gen": ("أَخِيهِ", "مجرور وعلامة جره الياء لأنه من الأسماء الخمسة.", "ya", "الياء"),
    }),
    "أَبُوكَ": ("alif_forms", {
        "nom": ("أَبُوكَ", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "waw", "الواو"),
        "acc": ("أَبَاكَ", "منصوب وعلامة نصبه الألف لأنه من الأسماء الخمسة.", "alif", "الألف"),
        "gen": ("أَبِيكَ", "مجرور وعلامة جره الياء لأنه من الأسماء الخمسة.", "ya", "الياء"),
    }),
    "أَخُوكَ": ("alif_forms", {
        "nom": ("أَخُوكَ", "مرفوع وعلامة رفعه الواو لأنه من الأسماء الخمسة.", "waw", "الواو"),
        "acc": ("أَخَاكَ", "منصوب وعلامة نصبه الألف لأنه من الأسماء الخمسة.", "alif", "الألف"),
        "gen": ("أَخِيكَ", "مجرور وعلامة جره الياء لأنه من الأسماء الخمسة.", "ya", "الياء"),
    }),
}


# ---------------------------------------------------------------------------
# الصفات
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Adjective:
    key: str
    masc: str
    fem: str
    tags: tuple = field(default_factory=tuple)

    def _base(self, gender: str) -> str:
        return self.masc if gender == "m" else self.fem

    def surface(
        self,
        case: str,
        number: str = "sg",
        gender: str = "m",
        definite: bool = False,
    ) -> str:
        base = self._base(gender)
        if number == "dual":
            if gender == "m":
                stem = base
                return (def_prefixed(stem) if definite else stem) + (
                    "َانِ" if case == "nom" else "َيْنِ")
            stem = base[:-2] if base.endswith("ة") else base
            ending = "َتَانِ" if case == "nom" else "َتَيْنِ"
            return (def_prefixed(stem) if definite else stem) + ending
        if number == "pl":
            if gender == "m":
                stem = base
                return (def_prefixed(stem) if definite else stem) + (
                    "ُونَ" if case == "nom" else "ِينَ")
            stem = base[:-2] if base.endswith("ة") else base
            if definite:
                return def_prefixed(stem) + ("َاتُ" if case == "nom" else "َاتِ")
            return stem + ("َاتٌ" if case == "nom" else "َاتٍ")
        if gender == "m":
            if definite:
                return def_prefixed(base) + DIACRITIC[case]
            if case == "nom":
                return base + "ٌ"
            if case == "gen":
                return base + "ٍ"
            return _tanwin_acc(base)
        # مؤنث مفرد
        if definite:
            return def_prefixed(base) + DIACRITIC[case]
        if case == "nom":
            return base + "ٌ"
        if case == "gen":
            return base + "ٍ"
        return base + "ً"

    def sign(self, case: str, number: str = "sg", gender: str = "m") -> tuple[str, str, str]:
        if number == "dual":
            return CASE_SIGN[case]["dual"]
        if number == "pl":
            if gender == "m":
                return CASE_SIGN[case]["sound_masc"]
            return CASE_SIGN[case]["sound_fem_pl"]
        return CASE_SIGN[case]["triptote"]


THING_ADJS = [
    Adjective("jadid", "جَدِيد", "جَدِيدَة", ("thing", "place")),
    Adjective("qadim", "قَدِيم", "قَدِيمَة", ("thing", "place")),
    Adjective("kabir", "كَبِير", "كَبِيرَة", ("thing", "place", "abstract")),
    Adjective("saghir", "صَغِير", "صَغِيرَة", ("thing", "place")),
    Adjective("jamil", "جَمِيل", "جَمِيلَة", ("thing", "place", "animal")),
    Adjective("nazif", "نَظِيف", "نَظِيفَة", ("thing", "place")),
    Adjective("mufid", "مُفِيد", "مُفِيدَة", ("thing", "abstract")),
    Adjective("sahl", "سَهْل", "سَهْلَة", ("thing", "abstract")),
    Adjective("sa3b", "صَعْب", "صَعْبَة", ("thing", "abstract")),
    Adjective("maftuh", "مَفْتُوح", "مَفْتُوحَة", ("thing",)),
    Adjective("maksur", "مَكْسُور", "مَكْسُورَة", ("thing",)),
    Adjective("wasi3", "وَاسِع", "وَاسِعَة", ("thing", "place")),
    Adjective("qasir", "قَصِير", "قَصِيرَة", ("thing", "place")),
    Adjective("tawil", "طَوِيل", "طَوِيلَة", ("thing", "place")),
    Adjective("lami3", "لَامِع", "لَامِعَة", ("thing",)),
    Adjective("murattab", "مُرَتَّب", "مُرَتَّبَة", ("thing", "place")),
    Adjective("maktub", "مَكْتُوب", "مَكْتُوبَة", ("thing",)),
    Adjective("maqru", "مَقْرُوء", "مَقْرُوءَة", ("thing",)),
    Adjective("mutqan", "مُتْقَن", "مُتْقَنَة", ("thing",)),
]

PERSON_ADJS = [
    Adjective("mujtahid", "مُجْتَهِد", "مُجْتَهِدَة", ("person",)),
    Adjective("nashit", "نَشِيط", "نَشِيطَة", ("person",)),
    Adjective("dhaki", "ذَكِيّ", "ذَكِيَّة", ("person",)),
    Adjective("kasul", "كَسُول", "كَسُولَة", ("person",)),
    Adjective("muhadhdhab", "مُهَذَّب", "مُهَذَّبَة", ("person",)),
    Adjective("sadiq", "صَادِق", "صَادِقَة", ("person",)),
    Adjective("sa3id", "سَعِيد", "سَعِيدَة", ("person",)),
    Adjective("marid", "مَرِيض", "مَرِيضَة", ("person",)),
    Adjective("qawi", "قَوِيّ", "قَوِيَّة", ("person", "abstract")),
    Adjective("rahim", "رَحِيم", "رَحِيمَة", ("person",)),
    Adjective("mut3awin", "مُتَعَاوِن", "مُتَعَاوِنَة", ("person",)),
    Adjective("amin", "أَمِين", "أَمِينَة", ("person",)),
    Adjective("hadir", "حَاضِر", "حَاضِرَة", ("person",)),
    Adjective("fahim", "فَاهِم", "فَاهِمَة", ("person",)),
    Adjective("mutafawwiq", "مُتَفَوِّق", "مُتَفَوِّقَة", ("person",)),
    Adjective("munadhdham", "مُنَظَّم", "مُنَظَّمَة", ("person",)),
    Adjective("ghafil", "غَافِل", "غَافِلَة", ("person",)),
]

PLACE_ADJS = [
    Adjective("wasi3", "وَاسِع", "وَاسِعَة", ("place",)),
    Adjective("nazif", "نَظِيف", "نَظِيفَة", ("place",)),
    Adjective("jamil", "جَمِيل", "جَمِيلَة", ("place",)),
    Adjective("murattab", "مُرَتَّب", "مُرَتَّبَة", ("place",)),
    Adjective("hadi", "هَادِئ", "هَادِئَة", ("place",)),
    Adjective("muzdahim", "مُزْدَحِم", "مُزْدَحِمَة", ("place",)),
    Adjective("qarib", "قَرِيب", "قَرِيبَة", ("place",)),
    Adjective("ba3id", "بَعِيد", "بَعِيدَة", ("place",)),
    Adjective("mudi", "مُضِيء", "مُضِيئَة", ("place",)),
]

ABSTRACT_ADJS = [
    Adjective("3azim", "عَظِيم", "عَظِيمَة", ("abstract",)),
    Adjective("muhimm", "مُهِمّ", "مُهِمَّة", ("abstract",)),
    Adjective("nafi3", "نَافِع", "نَافِعَة", ("abstract",)),
    Adjective("kabir", "كَبِير", "كَبِيرَة", ("abstract",)),
    Adjective("sahl", "سَهْل", "سَهْلَة", ("abstract",)),
    Adjective("wadih", "وَاضِح", "وَاضِحَة", ("abstract",)),
    Adjective("jamil", "جَمِيل", "جَمِيلَة", ("abstract",)),
]

ANIMAL_ADJS = [
    Adjective("jamil", "جَمِيل", "جَمِيلَة", ("animal",)),
    Adjective("saghir", "صَغِير", "صَغِيرَة", ("animal",)),
    Adjective("sari3", "سَرِيع", "سَرِيعَة", ("animal",)),
    Adjective("latif", "لَطِيف", "لَطِيفَة", ("animal",)),
    Adjective("kabir", "كَبِير", "كَبِيرَة", ("animal",)),
]

POOLS = {
    "thing": (THINGS, THING_ADJS),
    "person": (PERSONS, PERSON_ADJS),
    "place": (PLACES, PLACE_ADJS),
    "abstract": (ABSTRACTS, ABSTRACT_ADJS),
    "animal": (ANIMALS, ANIMAL_ADJS),
    "plural": (BROKEN_PLURALS, THING_ADJS),
}

# أسماء منصوبة شائعة للمفعول به.
OBJECT_NOUNS = [
    Noun("dars", "الدَّرْس", tags=("thing",)),
    Noun("kitab", "الْكِتَاب", tags=("thing",)),
    Noun("risala", "الرِّسَالَة", "f", tags=("thing",)),
    Noun("waqib", "الْوَاجِب", tags=("thing",)),
    Noun("sura", "الصُّورَة", "f", tags=("thing",)),
    Noun("bab", "الْبَاب", tags=("thing",)),
    Noun("nafidha", "النَّافِذَة", "f", tags=("thing",)),
    Noun("haqiba", "الْحَقِيبَة", "f", tags=("thing",)),
    Noun("ta3am", "الطَّعَام", tags=("thing",)),
    Noun("maa", "الْمَاء", tags=("thing",)),
    Noun("kub", "الْكُوب", tags=("thing",)),
    Noun("lawh", "اللَّوْح", tags=("thing",)),
    Noun("qissa", "الْقِصَّة", "f", tags=("thing",)),
    Noun("tawila", "الطَّاوِلَة", "f", tags=("thing",)),
    Noun("sabbura", "السَّبُّورَة", "f", tags=("thing",)),
    Noun("daftar", "الدَّفْتَر", tags=("thing",)),
    Noun("kurrasa", "الْكُرَّاسَة", "f", tags=("thing",)),
    Noun("hafila", "الْحَافِلَة", "f", tags=("thing",)),
    Noun("khasub", "الْحَاسُوب", tags=("thing",)),
    Noun("raf", "الرَّفّ", tags=("thing",)),
]


# ---------------------------------------------------------------------------
# أدوات عرض
# ---------------------------------------------------------------------------

TYPE_OPTIONS = ["اسم", "فعل", "حرف"]

POS_EXPLAIN = {
    "اسم": "«{w}» اسم؛ لأنه يقبل «أل» والتنوين والجر، ولا يدل على زمن.",
    "فعل": "«{w}» فعل؛ لأنه يدل على حدث مقترن بزمن، ويقبل علامات الفعل.",
    "حرف": "«{w}» حرف؛ لأنه لا يتم معناه إلا مع غيره، ولا يقبل علامات الاسم ولا الفعل.",
}

SIGN_WORD = {
    "damma": "الضمة",
    "fatha": "الفتحة",
    "kasra": "الكسرة",
    "alif": "الألف",
    "ya": "الياء",
    "waw": "الواو",
    "nun": "ثبوت النون",
    "sukun": "السكون",
    "hadhf": "حذف حرف العلة",
}

SIGN_OPTIONS = {
    "nom": ["الضمة", "الألف", "الواو", "ثبوت النون"],
    "acc": ["الفتحة", "الياء", "الكسرة", "حذف النون"],
    "gen": ["الكسرة", "الياء", "الفتحة"],
    "jazm": ["السكون", "حذف حرف العلة", "حذف النون"],
}

