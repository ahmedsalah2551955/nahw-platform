"""patterns_extra2.py — أُطر إضافية لتنويع جمل الدروس ١١–٣٠.

تُضاف إلى PATTERNS عند التوليد (انظر generate_content.py). الأُطر الحرفية
(phrase) تقرن الفعل بما يناسبه حتى لا تتنافر المعاني.
"""

from __future__ import annotations

from .patterns import (Pattern, adj, amr, choice, harf, jar_noun, la_noun,
                       lit, mudhaf, noun, obj, past, past_ta, phrase, pres)
from .patterns_extra import (ANIM, HOME_THINGS, MEN, PLACES_GO, READ, SOKUN,
                             SURFACES, TA, WOMEN, hr)

NOM_SIGN = "مرفوع وعلامة رفعه الضمة الظاهرة."
ACC_SIGN = "منصوب وعلامة نصبه الفتحة الظاهرة."
GEN_SIGN = "مجرور وعلامة جره الكسرة الظاهرة."
FATH_MABNI = "مبني على الفتح لا محل له من الإعراب."
TATA = "مبني على السكون لاتصاله بتاء الفاعل، والتاء ضمير متصل في محل رفع فاعل."


def nomk(word: str, role: str, key: str) -> dict:
    return lit(word, role, NOM_SIGN, "اسم", "nom", "damma", key=key)


def acck(word: str, role: str, key: str) -> dict:
    return lit(word, role, ACC_SIGN, "اسم", "acc", "fatha", key=key)


def genk(word: str, role: str, key: str) -> dict:
    return lit(word, role, GEN_SIGN, "اسم", "gen", "kasra", key=key)


MAJHUL = "فعل ماض مبني للمجهول"
MAJHUL_F = "فعل ماض مبني للمجهول"

P2 = []

# ---- ١١ الفاعل -----------------------------------------------------------
P2.append(Pattern("Y01-fail-ghayr-3aqil", (
    phrase("JUMLA", [
        [lit("رَنَّ", "فعل ماض", FATH_MABNI, "فعل"), nomk("الْجَرَسُ", "فاعل", "FA3IL")],
        [lit("أَضَاءَ", "فعل ماض", FATH_MABNI, "فعل"), nomk("الْمِصْبَاحُ", "فاعل", "FA3IL")],
        [lit("سَقَطَ", "فعل ماض", FATH_MABNI, "فعل"), nomk("الْجِدَارُ", "فاعل", "FA3IL")],
        [lit("دَقَّتْ", "فعل ماض", TA, "فعل"), nomk("السَّاعَةُ", "فاعل", "FA3IL")],
        [lit("أَشْرَقَتْ", "فعل ماض", TA, "فعل"), nomk("الشَّمْسُ", "فاعل", "FA3IL")],
        [lit("صَهَلَ", "فعل ماض", FATH_MABNI, "فعل"), nomk("الْحِصَانُ", "فاعل", "FA3IL")],
        [lit("زَقْزَقَ", "فعل ماض", FATH_MABNI, "فعل"), nomk("الْعُصْفُورُ", "فاعل", "FA3IL")],
        [lit("فَاضَ", "فعل ماض", FATH_MABNI, "فعل"), nomk("النَّهْرُ", "فاعل", "FA3IL")],
        [lit("أَثْمَرَتْ", "فعل ماض", TA, "فعل"), nomk("الشَّجَرَةُ", "فاعل", "FA3IL")],
        [lit("سَقَطَتْ", "فعل ماض", TA, "فعل"), nomk("الْوَرْدَةُ", "فاعل", "FA3IL")],
        [lit("طَارَ", "فعل ماض", FATH_MABNI, "فعل"), nomk("الْعُصْفُورُ", "فاعل", "FA3IL")],
        [lit("وَقَفَتْ", "فعل ماض", TA, "فعل"), nomk("الْحَمَامَةُ", "فاعل", "FA3IL")],
    ]),
), focus=(11,), targets=("FA3IL",)))
P2.append(Pattern("Y02-fail-nakira", (
    phrase("JUMLA", [
        [past("قَرَأَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الْكِتَابَ", "مفعول به", "MAFUL")],
        [past("قَرَأَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الْجَرِيدَةَ", "مفعول به", "MAFUL")],
        [past("فَتَحَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الْحَقِيبَةَ", "مفعول به", "MAFUL")],
        [past("فَتَحَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الْبَابَ", "مفعول به", "MAFUL")],
        [past("حَمَلَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الْحَقِيبَةَ", "مفعول به", "MAFUL")],
        [past("رَسَمَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الصُّورَةَ", "مفعول به", "MAFUL")],
        [past("حَفِظَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الدَّرْسَ", "مفعول به", "MAFUL")],
        [past("كَتَبَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الرِّسَالَةَ", "مفعول به", "MAFUL")],
        [past("غَسَلَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("الثَّوْبَ", "مفعول به", "MAFUL")],
        [past("أَكَلَ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", definite=False, only=("musafir", "talib", "tajir", "jar", "sadiq", "x_dayf", "tabib", "najjar")), acck("التُّفَّاحَةَ", "مفعول به", "MAFUL")],
    ]),
), focus=(11, 20), targets=("FA3IL", "MAFUL", "FI3L")))

# ---- ١٢ نائب الفاعل -------------------------------------------------------
P2.append(Pattern("Y03-passive-things", (
    phrase("JUMLA", [
        [lit("غُسِلَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الثَّوْبُ", "نائب فاعل", "NAIB")],
        [lit("رُتِّبَتْ", MAJHUL_F, TA, "فعل"), nomk("الْغُرْفَةُ", "نائب فاعل", "NAIB")],
        [lit("زُرِعَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْحَقْلُ", "نائب فاعل", "NAIB")],
        [lit("حُفِظَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْوَاجِبُ", "نائب فاعل", "NAIB")],
        [lit("فُتِحَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْبَابُ", "نائب فاعل", "NAIB")],
        [lit("أُغْلِقَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْبَابُ", "نائب فاعل", "NAIB")],
        [lit("قُرِئَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الدَّرْسُ", "نائب فاعل", "NAIB")],
        [lit("شُرِحَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الدَّرْسُ", "نائب فاعل", "NAIB")],
        [lit("وُزِّعَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الطَّعَامُ", "نائب فاعل", "NAIB")],
        [lit("غُلِّفَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْكِتَابُ", "نائب فاعل", "NAIB")],
        [lit("طُبِخَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الطَّعَامُ", "نائب فاعل", "NAIB")],
        [lit("غُسِلَتْ", MAJHUL_F, TA, "فعل"), nomk("السَّيَّارَةُ", "نائب فاعل", "NAIB")],
        [lit("فُتِحَتْ", MAJHUL_F, TA, "فعل"), nomk("النَّافِذَةُ", "نائب فاعل", "NAIB")],
        [lit("طُبِعَتْ", MAJHUL_F, TA, "فعل"), nomk("الْجَرِيدَةُ", "نائب فاعل", "NAIB")],
        [lit("حُفِظَتْ", MAJHUL_F, TA, "فعل"), nomk("الْقِصَّةُ", "نائب فاعل", "NAIB")],
        [lit("نُظِّمَتْ", MAJHUL_F, TA, "فعل"), nomk("الرِّحْلَةُ", "نائب فاعل", "NAIB")],
    ]),
), focus=(12,), targets=("NAIB",)))
P2.append(Pattern("Y04-passive-mudari3", (
    phrase("JUMLA", [
        [lit("يُحْتَرَمُ", "فعل مضارع مبني للمجهول", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
         nomk("الْمُعَلِّمُ", "نائب فاعل", "NAIB")],
        [lit("تُحْتَرَمُ", "فعل مضارع مبني للمجهول", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
         nomk("الْمُعَلِّمَةُ", "نائب فاعل", "NAIB")],
        [lit("يُشْكَرُ", "فعل مضارع مبني للمجهول", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
         nomk("الْفَلَّاحُ", "نائب فاعل", "NAIB")],
        [lit("يُقَدَّرُ", "فعل مضارع مبني للمجهول", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
         nomk("الْمُجْتَهِدُ", "نائب فاعل", "NAIB")],
        [lit("تُقَدَّرُ", "فعل مضارع مبني للمجهول", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
         nomk("الْمُخْلِصَةُ", "نائب فاعل", "NAIB")],
        [lit("يُسَاعَدُ", "فعل مضارع مبني للمجهول", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma"),
         nomk("الْمَرِيضُ", "نائب فاعل", "NAIB")],
    ]),
), focus=(12,), targets=("NAIB",)))
P2.append(Pattern("Y05-passive-place", (
    phrase("JUMLA", [
        [lit("بُنِيَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْمَسْجِدُ", "نائب فاعل", "NAIB")],
        [lit("أُنْشِئَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْمَصْنَعُ", "نائب فاعل", "NAIB")],
        [lit("جُدِّدَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْمَسْرَحُ", "نائب فاعل", "NAIB")],
        [lit("جُمِّلَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْمَيْدَانُ", "نائب فاعل", "NAIB")],
        [lit("بُنِيَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْمُسْتَشْفَى", "نائب فاعل", "NAIB")],
        [lit("أُنْشِئَ", MAJHUL, FATH_MABNI, "فعل"), nomk("الْمَطَارُ", "نائب فاعل", "NAIB")],
        [lit("بُنِيَتْ", MAJHUL_F, TA, "فعل"), nomk("الْمَدْرَسَةُ", "نائب فاعل", "NAIB")],
        [lit("أُنْشِئَتْ", MAJHUL_F, TA, "فعل"), nomk("الْمَكْتَبَةُ", "نائب فاعل", "NAIB")],
        [lit("جُدِّدَتْ", MAJHUL_F, TA, "فعل"), nomk("الْحَدِيقَةُ", "نائب فاعل", "NAIB")],
        [lit("جُمِّلَتْ", MAJHUL_F, TA, "فعل"), nomk("الْقَرْيَةُ", "نائب فاعل", "NAIB")],
        [lit("بُنِيَتْ", MAJHUL_F, TA, "فعل"), nomk("الْمَحَطَّةُ", "نائب فاعل", "NAIB")],
        [lit("جُمِّلَتْ", MAJHUL_F, TA, "فعل"), nomk("الْمَدِينَةُ", "نائب فاعل", "NAIB")],
    ]),
), focus=(12,), targets=("NAIB",)))

# ---- ١٣ المبتدأ -----------------------------------------------------------
P2.append(Pattern("Y06-mubtada-3alam", (
    phrase("JUMLA", [
        [nomk("أَحْمَدُ", "مبتدأ", "MUBTADA"), lit("مُجْتَهِدٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("خَالِدُ", "مبتدأ", "MUBTADA"), lit("كَرِيمٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("مُحَمَّدُ", "مبتدأ", "MUBTADA"), lit("صَبُورٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("عَلِيُّ", "مبتدأ", "MUBTADA"), lit("شُجَاعٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("يُوسُفُ", "مبتدأ", "MUBTADA"), lit("مُخْلِصٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("سَامِي", "مبتدأ", "MUBTADA"), lit("ذَكِيٌّ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("فَاطِمَةُ", "مبتدأ", "MUBTADA"), lit("نَشِيطَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("مَرْيَمُ", "مبتدأ", "MUBTADA"), lit("مُؤَدَّبَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("سَارَةُ", "مبتدأ", "MUBTADA"), lit("مُجْتَهِدَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("زَيْنَبُ", "مبتدأ", "MUBTADA"), lit("عَاقِلَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
    ]),
), focus=(13, 14), targets=("MUBTADA",)))
P2.append(Pattern("Y07-mubtada-jam3", (
    phrase("JUMLA", [
        [nomk("الْكُتُبُ", "مبتدأ", "MUBTADA"), lit("مُفِيدَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("الدُّرُوسُ", "مبتدأ", "MUBTADA"), lit("سَهْلَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("الْحَدَائِقُ", "مبتدأ", "MUBTADA"), lit("جَمِيلَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("الزُّهُورُ", "مبتدأ", "MUBTADA"), lit("مُلَوَّنَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("الْأَبْوَابُ", "مبتدأ", "MUBTADA"), lit("مَفْتُوحَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("الْمَكْتَبَاتُ", "مبتدأ", "MUBTADA"), lit("هَادِئَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("الطُّلَّابُ", "مبتدأ", "MUBTADA"), lit("مُجْتَهِدُونَ", "خبر", "مرفوع وعلامة رفعه الواو لأنه جمع مذكر سالم.", "اسم", "nom", "waw")],
        [nomk("الْمُعَلِّمُونَ", "مبتدأ", "MUBTADA"), lit("مُخْلِصُونَ", "خبر", "مرفوع وعلامة رفعه الواو لأنه جمع مذكر سالم.", "اسم", "nom", "waw")],
    ]),
), focus=(13, 14), targets=("MUBTADA",)))

# ---- ١٥ كان وأخواتها ------------------------------------------------------
P2.append(Pattern("Y08-asbaha-ikhawat", (
    choice("FI3L_NAQIS", [
        past("أَصْبَحَ"), past("أَمْسَى"), past("صَارَ"), past("ظَلَّ"),
    ]),
    noun("ISM_KANA", "اسم كان", "nom", "person", gender="m", only=MEN),
    adj("KHABAR_KANA", "خبر كان", "acc", "person", gender="agree:ISM_KANA",
        only=("mujtahid", "nashit", "x_shuja3", "x_karim", "sa3id", "mutafawwiq", "amin", "x_hakim")),
), focus=(15,), targets=("ISM_KANA", "KHABAR_KANA")))
P2.append(Pattern("Y09-kana-fem", (
    lit("كَانَتِ", "فعل ماض ناقص", TA, "فعل"),
    noun("ISM_KANA", "اسم كان", "nom", "person", gender="f", only=WOMEN),
    adj("KHABAR_KANA", "خبر كان", "acc", "person", gender="agree:ISM_KANA",
        only=("mujtahid", "nashit", "sa3id", "amin", "x_mukhlis", "x_muaddab")),
), focus=(15,), targets=("ISM_KANA", "KHABAR_KANA")))
P2.append(Pattern("Y10-laysa", (
    lit("لَيْسَ", "فعل ماض ناقص", FATH_MABNI, "فعل"),
    noun("ISM_KANA", "اسم ليس", "nom", "person", gender="m", only=MEN),
    adj("KHABAR_KANA", "خبر ليس", "acc", "person", gender="agree:ISM_KANA",
        only=("kasul", "ghafil", "marid", "sa3id")),
), focus=(15,), targets=("ISM_KANA", "KHABAR_KANA")))
P2.append(Pattern("Y11-mazala", (
    choice("FI3L_NAQIS", [
        lit("مَا زَالَ", "فعل ماض ناقص", FATH_MABNI, "فعل"),
        lit("مَا دَامَ", "فعل ماض ناقص", FATH_MABNI, "فعل"),
        lit("مَا بَرِحَ", "فعل ماض ناقص", FATH_MABNI, "فعل"),
    ]),
    noun("ISM_KANA", "اسم ما زال", "nom", "person", gender="m", only=MEN),
    adj("KHABAR_KANA", "خبر ما زال", "acc", "person", gender="agree:ISM_KANA",
        only=("mujtahid", "nashit", "x_mukhlis", "amin", "mutafawwiq")),
), focus=(15,), targets=("ISM_KANA", "KHABAR_KANA")))
P2.append(Pattern("Y12-kana-thing", (
    past("كَانَ"),
    noun("ISM_KANA", "اسم كان", "nom", "thing", gender="m",
         only=("kitab", "dars", "x_mu3jam", "kub", "waqib")),
    adj("KHABAR_KANA", "خبر كان", "acc", "thing", gender="agree:ISM_KANA",
        only=("mufid", "jamil", "sahl", "sa3b", "jadid", "qadim", "x_thamin", "kabir")),
), focus=(15,), targets=("ISM_KANA", "KHABAR_KANA")))

# ---- ١٦ كاد وأخواتها -------------------------------------------------------
P2.append(Pattern("Y13-kadat", (
    lit("كَادَتِ", "فعل ماض ناقص من أفعال المقاربة", TA, "فعل"),
    noun("ISM_KADA", "اسم كاد", "nom", "person", gender="f", only=WOMEN),
    choice("KHABAR_KADA", [
        pres("تَصِلُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
        pres("تَنْجَحُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
        pres("تَفُوزُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
        pres("تَتَأَخَّرُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد."),
    ]),
), focus=(16,), targets=("ISM_KADA",)))
P2.append(Pattern("Y14-awshaka", (
    past("أَوْشَكَ"),
    noun("ISM_KADA", "اسم أوشك", "nom", "person", gender="m", only=MEN),
    choice("KHABAR_KADA", [
        pres("يَصِلُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر أوشك."),
        pres("يَنْجَحُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر أوشك."),
        pres("يَفُوزُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر أوشك."),
        pres("يَتَخَلَّفُ", sign="مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر أوشك."),
    ]),
), focus=(16,), targets=("ISM_KADA",)))
P2.append(Pattern("Y15-kada-thing", (
    phrase("JUMLA", [
        [lit("كَادَ", "فعل ماض ناقص من أفعال المقاربة", FATH_MABNI, "فعل"),
         nomk("الْقِطَارُ", "اسم كاد", "ISM_KADA"),
         lit("يَتَحَرَّكُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد.", "فعل", "nom", "damma")],
        [lit("كَادَتْ", "فعل ماض ناقص من أفعال المقاربة", TA, "فعل"),
         nomk("الشَّجَرَةُ", "اسم كاد", "ISM_KADA"),
         lit("تَسْقُطُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد.", "فعل", "nom", "damma")],
        [lit("كَادَ", "فعل ماض ناقص من أفعال المقاربة", FATH_MABNI, "فعل"),
         nomk("الْمَطَرُ", "اسم كاد", "ISM_KADA"),
         lit("يَتَوَقَّفُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد.", "فعل", "nom", "damma")],
        [lit("أَوْشَكَ", "فعل ماض ناقص من أفعال المقاربة", FATH_MABNI, "فعل"),
         nomk("الْحَفْلُ", "اسم أوشك", "ISM_KADA"),
         lit("يَبْدَأُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر أوشك.", "فعل", "nom", "damma")],
        [lit("كَادَتْ", "فعل ماض ناقص من أفعال المقاربة", TA, "فعل"),
         nomk("السَّاعَةُ", "اسم كاد", "ISM_KADA"),
         lit("تَدُقُّ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد.", "فعل", "nom", "damma")],
        [lit("كَادَ", "فعل ماض ناقص من أفعال المقاربة", FATH_MABNI, "فعل"),
         nomk("الْحِصَانُ", "اسم كاد", "ISM_KADA"),
         lit("يَسْبِقُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب خبر كاد.", "فعل", "nom", "damma")],
    ]),
), focus=(16,), targets=("ISM_KADA",)))

# ---- ١٧ إن وأخواتها --------------------------------------------------------
INNA_SIGN = "حرف توكيد ونصب، مبني على الفتح لا محل له من الإعراب."
P2.append(Pattern("Y16-la3alla", (
    lit("لَعَلَّ", "حرف ترجٍّ ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
    noun("ISM_INNA", "اسم لعل", "acc", "person", gender="m", only=MEN),
    adj("KHABAR_INNA", "خبر لعل", "nom", "person", gender="agree:ISM_INNA",
        only=("mutafawwiq", "mujtahid", "nashit", "hadir", "sa3id", "fahim")),
), focus=(17,), targets=("ISM_INNA", "KHABAR_INNA")))
P2.append(Pattern("Y17-layta", (
    lit("لَيْتَ", "حرف أمنية ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
    noun("ISM_INNA", "اسم ليت", "acc", "abstract",
         only=("3ilm", "waqt", "sabr", "ta3awun", "x_sihha", "x_khayr", "najah", "amal")),
    adj("KHABAR_INNA", "خبر ليت", "nom", "abstract", gender="agree:ISM_INNA",
        only=("sahl", "muhimm", "nafi3", "wadih", "x_jalil")),
), focus=(17,), targets=("ISM_INNA", "KHABAR_INNA")))
P2.append(Pattern("Y18-kaanna", (
    lit("كَأَنَّ", "حرف تشبيه ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
    noun("ISM_INNA", "اسم كأن", "acc", "thing",
         only=("qamar", "warda", "shajara", "nahr", "x_misbah", "bustan", "mal3ab", "sura")),
    adj("KHABAR_INNA", "خبر كأن", "nom", "thing", gender="agree:ISM_INNA",
        only=("jamil", "lami3", "kabir", "saghir", "x_aniq", "nazif")),
), focus=(17,), targets=("ISM_INNA", "KHABAR_INNA")))
P2.append(Pattern("Y19-lakinna", (
    lit("لَكِنَّ", "حرف استدراك ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
    noun("ISM_INNA", "اسم لكن", "acc", "person", gender="m", only=MEN),
    adj("KHABAR_INNA", "خبر لكن", "nom", "person", gender="agree:ISM_INNA",
        only=("mujtahid", "nashit", "amin", "x_mukhlis", "dhaki")),
), focus=(17,), targets=("ISM_INNA", "KHABAR_INNA")))
P2.append(Pattern("Y20-inna-f", (
    lit("إِنَّ", "حرف توكيد ونصب", "مبني على الفتح لا محل له من الإعراب.", "حرف"),
    noun("ISM_INNA", "اسم إن", "acc", "person", gender="f", only=WOMEN),
    adj("KHABAR_INNA", "خبر إن", "nom", "person", gender="agree:ISM_INNA",
        only=("mujtahid", "nashit", "mutafawwiq", "x_mukhlis", "dhaki", "amin")),
), focus=(17,), targets=("ISM_INNA", "KHABAR_INNA")))

# ---- ١٨ لا النافية للجنس ----------------------------------------------------
P2.append(Pattern("Y21-la-f", (
    lit("لَا", "حرف نفي للجنس", "مبني على السكون لا محل له من الإعراب.", "حرف"),
    la_noun("ISM_LA", only=("mu3allima", "mumarrida", "x_katiba", "x_3alima", "x_mudira", "x_bint")),
    adj("KHABAR_LA", "خبر لا", "nom", "person", gender="f",
        only=("kasul", "ghafil", "nashit", "mujtahid")),
), focus=(18,), targets=("ISM_LA", "KHABAR_LA")))
P2.append(Pattern("Y22-la-mudaf", (
    lit("لَا", "حرف نفي للجنس", "مبني على السكون لا محل له من الإعراب.", "حرف"),
    la_noun("ISM_LA", only=("talib", "fallah", "tajir", "tabib", "najjar", "baia3")),
    genk("الْعِلْمِ", "مضاف إليه", "MUDHAF_ILAYH"),
    adj("KHABAR_LA", "خبر لا", "nom", "person", gender="m",
        only=("kasul", "ghafil", "nashit", "mujtahid")),
), focus=(18,), targets=("ISM_LA", "KHABAR_LA")))
P2.append(Pattern("Y23-la-shibh", (
    lit("لَا", "حرف نفي للجنس", "مبني على السكون لا محل له من الإعراب.", "حرف"),
    la_noun("ISM_LA", only=("talib", "walad", "mu3allim", "3amil", "haris", "jar")),
    hr("فِي", "حرف جر"),
    noun("MAJRUR", "اسم مجرور", "gen", "place", only=("ghurfa", "matbakh", "qa3a", "fina", "dar", "mulhaq")),
), focus=(18,), targets=("ISM_LA",)))

# ---- ١٩ ظن وأخواتها --------------------------------------------------------
P2.append(Pattern("Y24-dhanna-3rd", (
    choice("FI3L_QALB", [past("ظَنَّ"), past("حَسِبَ"), past("زَعَمَ"), past("اعْتَقَدَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    noun("MAFUL_AWAL", "مفعول به أول", "acc", "thing",
         only=("dars", "qissa", "kitab", "waqib", "risala", "x_majalla")),
    adj("MAFUL_THANI", "مفعول به ثان", "acc", "thing", gender="agree:MAFUL_AWAL",
        only=("sahl", "sa3b", "mufid", "jamil", "murattab", "mutqan")),
), focus=(19,), targets=("MAFUL_AWAL", "MAFUL_THANI")))
P2.append(Pattern("Y25-hasibtu", (
    choice("FI3L_QALB", [
        past_ta("حَسِبْتُ"), past_ta("خِلْتُ"), past_ta("زَعَمْتُ"),
        past_ta("اعْتَقَدْتُ"), past_ta("وَجَدْتُ"),
    ]),
    noun("MAFUL_AWAL", "مفعول به أول", "acc", "thing",
         only=("dars", "qissa", "kitab", "haqiba", "x_jarida", "x_tilfaz")),
    adj("MAFUL_THANI", "مفعول به ثان", "acc", "thing", gender="agree:MAFUL_AWAL",
        only=("sahl", "sa3b", "mufid", "jamil", "maktub", "maqru")),
), focus=(19,), targets=("MAFUL_AWAL", "MAFUL_THANI")))
P2.append(Pattern("Y26-dhannat-f", (
    choice("FI3L_QALB", [
        lit("ظَنَّتِ", "فعل ماض", TA, "فعل"),
        lit("حَسِبَتِ", "فعل ماض", TA, "فعل"),
        lit("اعْتَقَدَتِ", "فعل ماض", TA, "فعل"),
    ]),
    noun("FA3IL", "فاعل", "nom", "person", gender="f", only=WOMEN),
    noun("MAFUL_AWAL", "مفعول به أول", "acc", "person", gender="m",
         only=("talib", "walad", "musafir", "jar", "sadiq", "x_dayf")),
    adj("MAFUL_THANI", "مفعول به ثان", "acc", "person", gender="agree:MAFUL_AWAL",
        only=("dhaki", "mujtahid", "amin", "x_shuja3", "x_mukhlis", "nashit")),
), focus=(19,), targets=("MAFUL_AWAL", "MAFUL_THANI")))

# ---- ٢٠ المفعول به ----------------------------------------------------------
P2.append(Pattern("Y27-maful-abstract", (
    choice("FI3L", [pres("يُحِبُّ"), pres("يُقَدِّرُ"), pres("يَحْتَرِمُ"), pres("يَنْشُرُ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    noun("MAFUL", "مفعول به", "acc", "abstract",
         only=("3ilm", "waqt", "adab", "ta3awun", "x_sidq", "x_amana", "x_khayr", "khuluq")),
), focus=(11, 20), targets=("FA3IL", "MAFUL", "FI3L")))
P2.append(Pattern("Y28-maful-place", (
    choice("FI3L", [past("زَارَ"), pres("يَزُورُ"), past("قَصَدَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    noun("MAFUL", "مفعول به", "acc", "place",
         only=("madina", "qarya", "x_mathaf", "x_ghaba", "x_jazira", "x_shati")),
), focus=(11, 20), targets=("FA3IL", "MAFUL", "FI3L")))

# ---- ٢١ المفعول المطلق -------------------------------------------------------
P2.append(Pattern("Y29-mutlaq-3rd", (
    phrase("MASDAR_SENTENCE", [
        [past("نَجَحَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("نَجَاحًا", "مفعول مطلق")],
        [past("اجْتَهَدَ"), nomk("الْمُهَنْدِسُ", "فاعل", "FA3IL"), obj("اجْتِهَادًا", "مفعول مطلق")],
        [past("شَكَرَ"), nomk("الْوَلَدُ", "فاعل", "FA3IL"), obj("شُكْرًا", "مفعول مطلق")],
        [past("عَمِلَ"), nomk("الْفَلَّاحُ", "فاعل", "FA3IL"), obj("عَمَلًا", "مفعول مطلق")],
        [past("سَعَى"), nomk("التَّاجِرُ", "فاعل", "FA3IL"), obj("سَعْيًا", "مفعول مطلق")],
        [past("صَبَرَ"), nomk("الْمُسَافِرُ", "فاعل", "FA3IL"), obj("صَبْرًا", "مفعول مطلق")],
        [past("جَرَى"), nomk("اللَّاعِبُ", "فاعل", "FA3IL"), obj("جَرْيًا", "مفعول مطلق")],
        [past("ضَحِكَ"), nomk("الْوَلَدُ", "فاعل", "FA3IL"), obj("ضَحِكًا", "مفعول مطلق")],
        [past("فَرِحَ"), nomk("الضَّيْفُ", "فاعل", "FA3IL"), obj("فَرَحًا", "مفعول مطلق")],
        [past("تَقَدَّمَ"), nomk("الْجُنْدِيُّ", "فاعل", "FA3IL"), obj("تَقَدُّمًا", "مفعول مطلق")],
    ]),
), focus=(21,), targets=("MASDAR_SENTENCE",)))
P2.append(Pattern("Y30-mutlaq-f", (
    phrase("MASDAR_SENTENCE", [
        [lit("فَهِمَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُعَلِّمَةُ", "فاعل", "FA3IL"), obj("الدَّرْسَ"), obj("فَهْمًا", "مفعول مطلق")],
        [lit("حَفِظَتِ", "فعل ماض", TA, "فعل"), nomk("الطَّالِبَةُ", "فاعل", "FA3IL"), obj("الْقِصَّةَ"), obj("حِفْظًا", "مفعول مطلق")],
        [lit("قَرَأَتْ", "فعل ماض", TA, "فعل"), nomk("الْأُخْتُ", "فاعل", "FA3IL"), obj("الْكِتَابَ"), obj("قِرَاءَةً", "مفعول مطلق")],
        [lit("كَتَبَتِ", "فعل ماض", TA, "فعل"), nomk("الْكَاتِبَةُ", "فاعل", "FA3IL"), obj("الرِّسَالَةَ"), obj("كِتَابَةً", "مفعول مطلق")],
        [lit("رَسَمَتِ", "فعل ماض", TA, "فعل"), nomk("الْبِنْتُ", "فاعل", "FA3IL"), obj("الصُّورَةَ"), obj("رَسْمًا", "مفعول مطلق")],
        [lit("نَظَّفَتِ", "فعل ماض", TA, "فعل"), nomk("الْأُمُّ", "فاعل", "FA3IL"), obj("الْغُرْفَةَ"), obj("تَنْظِيفًا", "مفعول مطلق")],
        [lit("حَلَّتِ", "فعل ماض", TA, "فعل"), nomk("الطَّالِبَةُ", "فاعل", "FA3IL"), obj("الْمَسْأَلَةَ"), obj("حَلًّا", "مفعول مطلق")],
        [lit("رَاجَعَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُعَلِّمَةُ", "فاعل", "FA3IL"), obj("الدَّرْسَ"), obj("مُرَاجَعَةً", "مفعول مطلق")],
    ]),
), focus=(21,), targets=("MASDAR_SENTENCE",)))

# ---- ٢٢ المفعول لأجله --------------------------------------------------------
P2.append(Pattern("Y31-ajlih-3rd", (
    phrase("LI_AJLIH", [
        [past("سَهِرَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("طَلَبًا", "مفعول لأجله"), harf("لِلْعِلْمِ")],
        [past("دَرَسَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("طَمَعًا", "مفعول لأجله"), harf("فِي"), jar_noun("النَّجَاحِ")],
        [past("عَمِلَ"), nomk("الْعَامِلُ", "فاعل", "FA3IL"), obj("إِخْلَاصًا", "مفعول لأجله"), harf("لِلْوَطَنِ")],
        [past("قَرَأَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("حُبًّا", "مفعول لأجله"), harf("لِلْمَعْرِفَةِ")],
        [past("زَارَ"), nomk("الضَّيْفُ", "فاعل", "FA3IL"), obj("تَقْدِيرًا", "مفعول لأجله"), harf("لِلْأَدِيبِ")],
        [past("سَعَى"), nomk("التَّاجِرُ", "فاعل", "FA3IL"), obj("سَعْيًا", "مفعول لأجله"), harf("لِلرِّزْقِ")],
        [past("تَدَرَّبَ"), nomk("اللَّاعِبُ", "فاعل", "FA3IL"), obj("حِرْصًا", "مفعول لأجله"), harf("عَلَى"), jar_noun("الْفَوْزِ")],
        [past("قَامَ"), nomk("الطُّلَّابُ", "فاعل", "FA3IL"), obj("إِجْلَالًا", "مفعول لأجله"), harf("لِلْعَلَمِ")],
    ]),
), focus=(22,), targets=("LI_AJLIH",)))
P2.append(Pattern("Y32-ajlih-f", (
    phrase("LI_AJLIH", [
        [lit("سَهِرَتِ", "فعل ماض", TA, "فعل"), nomk("الطَّالِبَةُ", "فاعل", "FA3IL"), obj("طَلَبًا", "مفعول لأجله"), harf("لِلْعِلْمِ")],
        [lit("اجْتَهَدَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُمَرِّضَةُ", "فاعل", "FA3IL"), obj("إِخْلَاصًا", "مفعول لأجله"), harf("فِي"), jar_noun("الْعَمَلِ")],
        [lit("قَرَأَتِ", "فعل ماض", TA, "فعل"), nomk("الْكَاتِبَةُ", "فاعل", "FA3IL"), obj("حُبًّا", "مفعول لأجله"), harf("لِلْأَدَبِ")],
        [lit("سَعَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُعَلِّمَةُ", "فاعل", "FA3IL"), obj("رَغْبَةً", "مفعول لأجله"), harf("فِي"), jar_noun("التَّفَوُّقِ")],
        [lit("صَبَرَتِ", "فعل ماض", TA, "فعل"), nomk("الْأُمُّ", "فاعل", "FA3IL"), obj("حِرْصًا", "مفعول لأجله"), harf("عَلَى"), jar_noun("الْأَبْنَاءِ")],
        [lit("تَدَرَّبَتِ", "فعل ماض", TA, "فعل"), nomk("اللَّاعِبَةُ", "فاعل", "FA3IL"), obj("طَمَعًا", "مفعول لأجله"), harf("فِي"), jar_noun("الْفَوْزِ")],
    ]),
), focus=(22,), targets=("LI_AJLIH",)))

# ---- ٢٣ المفعول فيه ----------------------------------------------------------
P2.append(Pattern("Y33-zarf-3rd", (
    choice("FI3L", [past("سَافَرَ"), past("عَادَ"), past("خَرَجَ"), past("وَصَلَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    choice("ZARF_ZAMAN", [
        obj("صَبَاحًا", "مفعول فيه (ظرف زمان)"),
        obj("مَسَاءً", "مفعول فيه (ظرف زمان)"),
        obj("ظُهْرًا", "مفعول فيه (ظرف زمان)"),
        obj("عَصْرًا", "مفعول فيه (ظرف زمان)"),
        obj("فَجْرًا", "مفعول فيه (ظرف زمان)"),
        obj("مُبَكِّرًا", "مفعول فيه (ظرف زمان)"),
    ]),
), focus=(23,), targets=("ZARF_ZAMAN",)))
P2.append(Pattern("Y34-zarf-makan-set", (
    choice("FI3L", [past("جَلَسَ"), past("وَقَفَ"), past("انْتَظَرَ"), past("لَعِبَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    choice("ZARF_MAKAN", [
        lit("أَمَامَ", "مفعول فيه (ظرف مكان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha"),
        lit("خَلْفَ", "مفعول فيه (ظرف مكان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha"),
        lit("وَرَاءَ", "مفعول فيه (ظرف مكان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha"),
        lit("عِنْدَ", "مفعول فيه (ظرف مكان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha"),
    ]),
    noun("MUDHAF_ILAYH", "مضاف إليه", "gen", "place",
         only=("madrasa", "masjid", "maktaba", "mustashfa", "mahatta", "x_funduq", "x_masrah", "x_mathaf")),
), focus=(23,), targets=("ZARF_MAKAN", "MUDHAF_ILAYH")))
P2.append(Pattern("Y35-zarf-yawm", (
    phrase("JUMLA", [
        [past("وَصَلَ"), nomk("الْمُسَافِرُ", "فاعل", "FA3IL"),
         lit("يَوْمَ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha", key="ZARF_ZAMAN"),
         genk("الْجُمُعَةِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("عَادَ"), nomk("التَّاجِرُ", "فاعل", "FA3IL"),
         lit("يَوْمَ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha", key="ZARF_ZAMAN"),
         genk("السَّبْتِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("سَافَرَ"), nomk("الطَّبِيبُ", "فاعل", "FA3IL"),
         lit("يَوْمَ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha", key="ZARF_ZAMAN"),
         genk("الْأَحَدِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("حَضَرَ"), nomk("الْمُعَلِّمُ", "فاعل", "FA3IL"),
         lit("يَوْمَ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha", key="ZARF_ZAMAN"),
         genk("الْخَمِيسِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("عَادَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُمَرِّضَةُ", "فاعل", "FA3IL"),
         lit("يَوْمَ", "مفعول فيه (ظرف زمان)", "منصوب وعلامة نصبه الفتحة الظاهرة، وهو مضاف.", "اسم", "acc", "fatha", key="ZARF_ZAMAN"),
         genk("الْأَرْبِعَاءِ", "مضاف إليه", "MUDHAF_ILAYH")],
    ]),
), focus=(23,), targets=("ZARF_ZAMAN",)))

# ---- ٢٤ الحال ---------------------------------------------------------------
P2.append(Pattern("Y36-hal-verbs", (
    choice("FI3L", [past("عَادَ"), past("خَرَجَ"), past("دَخَلَ"), past("سَافَرَ"), past("وَصَلَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    choice("HAL", [
        acck("مُسْرِعًا", "حال", "HAL"), obj("فَرِحًا", "حال"), obj("حَزِينًا", "حال"),
        obj("ضَاحِكًا", "حال"), obj("مُبْتَسِمًا", "حال"), obj("نَشِيطًا", "حال"),
        obj("مُتْعَبًا", "حال"), obj("مُتَحَمِّسًا", "حال"), obj("سَعِيدًا", "حال"),
        obj("هَادِئًا", "حال"),
    ]),
), focus=(24,), targets=("HAL",)))
P2.append(Pattern("Y37-hal-f", (
    choice("FI3L", [
        lit("عَادَتِ", "فعل ماض", TA, "فعل"),
        lit("خَرَجَتِ", "فعل ماض", TA, "فعل"),
        lit("دَخَلَتِ", "فعل ماض", TA, "فعل"),
        lit("وَصَلَتِ", "فعل ماض", TA, "فعل"),
    ]),
    noun("FA3IL", "فاعل", "nom", "person", gender="f", only=WOMEN),
    choice("HAL", [
        obj("فَرِحَةً", "حال"), obj("مُبْتَسِمَةً", "حال"), obj("نَشِيطَةً", "حال"),
        obj("مُتْعَبَةً", "حال"), obj("سَعِيدَةً", "حال"), obj("ضَاحِكَةً", "حال"),
        obj("مُتَحَمِّسَةً", "حال"), obj("هَادِئَةً", "حال"),
    ]),
), focus=(24,), targets=("HAL",)))
P2.append(Pattern("Y38-hal-maful", (
    phrase("JUMLA", [
        [past("شَرِبَ"), nomk("الْوَلَدُ", "فاعل", "FA3IL"), obj("الْمَاءَ"), acck("بَارِدًا", "حال", "HAL")],
        [past("أَكَلَ"), nomk("الْوَلَدُ", "فاعل", "FA3IL"), obj("الطَّعَامَ"), acck("سَاخِنًا", "حال", "HAL")],
        [past("حَمَلَ"), nomk("التَّاجِرُ", "فاعل", "FA3IL"), obj("الْحَقِيبَةَ"), acck("ثَقِيلَةً", "حال", "HAL")],
        [past("قَرَأَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("الْكِتَابَ"), acck("مُتَأَنِّيًا", "حال", "HAL")],
        [lit("شَرِبَتِ", "فعل ماض", TA, "فعل"), nomk("الْبِنْتُ", "فاعل", "FA3IL"), obj("الْحَلِيبَ"), acck("دَافِئًا", "حال", "HAL")],
        [past("فَتَحَ"), nomk("الْحَارِسُ", "فاعل", "FA3IL"), obj("الْبَابَ"), acck("مُسْرِعًا", "حال", "HAL")],
        [past("رَسَمَ"), nomk("الرَّسَّامُ", "فاعل", "FA3IL"), obj("الصُّورَةَ"), acck("بَارِعًا", "حال", "HAL")],
        [past("قَدَّمَ"), nomk("الْمُعَلِّمُ", "فاعل", "FA3IL"), obj("الدَّرْسَ"), acck("وَاضِحًا", "حال", "HAL")],
    ]),
), focus=(24,), targets=("HAL",)))
P2.append(Pattern("Y39-hal-jumla", (
    phrase("JUMLA", [
        [past("جَاءَ"), nomk("الْوَلَدُ", "فاعل", "FA3IL"),
         lit("يَضْحَكُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب حال.", "فعل", "nom", "damma")],
        [past("عَادَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"),
         lit("يَرْتَاحُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب حال.", "فعل", "nom", "damma")],
        [past("خَرَجَ"), nomk("التَّاجِرُ", "فاعل", "FA3IL"),
         lit("يُسْرِعُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب حال.", "فعل", "nom", "damma")],
        [lit("دَخَلَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُعَلِّمَةُ", "فاعل", "FA3IL"),
         lit("تَتَكَلَّمُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب حال.", "فعل", "nom", "damma")],
        [past("جَلَسَ"), nomk("الْمُسَافِرُ", "فاعل", "FA3IL"),
         lit("يَسْتَرِيحُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة، والجملة الفعلية في محل نصب حال.", "فعل", "nom", "damma")],
    ]),
), focus=(24,), targets=("HAL",)))

# ---- ٢٥ التمييز --------------------------------------------------------------
P2.append(Pattern("Y40-tamyiz-dhat", (
    phrase("TAMYIZ", [
        [past("ازْدَادَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("عِلْمًا", "تمييز")],
        [past("ازْدَادَ"), nomk("الْعِلْمُ", "فاعل", "FA3IL"), obj("انْتِشَارًا", "تمييز")],
        [past("ازْدَادَ"), nomk("الْوَطَنُ", "فاعل", "FA3IL"), obj("تَقَدُّمًا", "تمييز")],
        [past("ازْدَادَ"), nomk("الْفَلَّاحُ", "فاعل", "FA3IL"), obj("غِلَالًا", "تمييز")],
        [past("ازْدَادَ"), nomk("الْمُعَلِّمُ", "فاعل", "FA3IL"), obj("خِبْرَةً", "تمييز")],
        [past("ازْدَادَ"), nomk("التَّاجِرُ", "فاعل", "FA3IL"), obj("مَالًا", "تمييز")],
        [past("ازْدَادَ"), nomk("اللَّاعِبُ", "فاعل", "FA3IL"), obj("قُوَّةً", "تمييز")],
        [lit("ازْدَادَتِ", "فعل ماض", TA, "فعل"), nomk("الْمَدِينَةُ", "فاعل", "FA3IL"), obj("جَمَالًا", "تمييز")],
    ]),
), focus=(25,), targets=("TAMYIZ",)))
P2.append(Pattern("Y41-tamyiz-f", (
    phrase("TAMYIZ", [
        [lit("اشْتَرَتِ", "فعل ماض", TA, "فعل"), nomk("الْأُمُّ", "فاعل", "FA3IL"), obj("رِطْلًا", "تمييز"), obj("جُبْنًا", "تمييز")],
        [lit("اشْتَرَتِ", "فعل ماض", TA, "فعل"), nomk("الْأُمُّ", "فاعل", "FA3IL"), obj("لِتْرًا", "تمييز"), obj("زَيْتًا", "تمييز")],
        [lit("اشْتَرَتِ", "فعل ماض", TA, "فعل"), nomk("الْجَدَّةُ", "فاعل", "FA3IL"), obj("ذِرَاعًا", "تمييز"), obj("قُمَاشًا", "تمييز")],
        [lit("مَلَأَتِ", "فعل ماض", TA, "فعل"), nomk("الطَّبَّاخَةُ", "فاعل", "FA3IL"), obj("لِتْرًا", "تمييز"), obj("مَاءً", "تمييز")],
        [lit("وَزَنَتِ", "فعل ماض", TA, "فعل"), nomk("الْبَائِعَةُ", "فاعل", "FA3IL"), obj("رِطْلًا", "تمييز"), obj("لَحْمًا", "تمييز")],
        [lit("كَالَتِ", "فعل ماض", TA, "فعل"), nomk("الْجَدَّةُ", "فاعل", "FA3IL"), obj("صَاعًا", "تمييز"), obj("أَرُزًّا", "تمييز")],
        [lit("جَنَتِ", "فعل ماض", TA, "فعل"), nomk("الْفَلَّاحَةُ", "فاعل", "FA3IL"), obj("سَلَّةً", "تمييز"), obj("تِينًا", "تمييز")],
    ]),
), focus=(25,), targets=("TAMYIZ",)))

# ---- ٢٦ المستثنى بإلا ----------------------------------------------------------
P2.append(Pattern("Y42-istithna-marfu3", (
    phrase("JUMLA", [
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         past("حَضَرَ"), hr("إِلَّا", "حرف استثناء"),
         lit("خَالِدٌ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه فاعل بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         past("نَجَحَ"), hr("إِلَّا", "حرف استثناء"),
         lit("مُجْتَهِدٌ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه فاعل بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         past("فَازَ"), hr("إِلَّا", "حرف استثناء"),
         lit("أَحْمَدُ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه فاعل بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         past("حَضَرَ"), hr("إِلَّا", "حرف استثناء"),
         lit("الْمُعَلِّمُ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه فاعل بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         lit("وَصَلَتِ", "فعل ماض", TA, "فعل"), hr("إِلَّا", "حرف استثناء"),
         lit("مَرْيَمُ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه فاعل بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         past("سَافَرَ"), hr("إِلَّا", "حرف استثناء"),
         lit("الْمُدِيرُ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه فاعل بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
    ]),
), focus=(26,), targets=("MUSTATHNA",)))
P2.append(Pattern("Y43-istithna-mansub", (
    hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
    choice("FI3L", [past_ta("قَرَأْتُ"), past_ta("كَتَبْتُ"), past_ta("حَفِظْتُ"), past_ta("فَهِمْتُ")]),
    hr("إِلَّا", "حرف استثناء"),
    noun("MUSTATHNA", "مستثنى", "acc", "thing",
         only=("qissa", "dars", "risala", "kitab", "x_jarida", "waqib")),
), focus=(26,), targets=("MUSTATHNA",)))
P2.append(Pattern("Y44-istithna-shibh", (
    phrase("JUMLA", [
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         hr("فِي", "حرف جر"), jar_noun("الْفَصْلِ"), hr("إِلَّا", "حرف استثناء"),
         lit("طَالِبٌ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه مبتدأ بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         hr("فِي", "حرف جر"), jar_noun("الْحَدِيقَةِ"), hr("إِلَّا", "حرف استثناء"),
         lit("زَائِرٌ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه مبتدأ بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         hr("فِي", "حرف جر"), jar_noun("الْمَكْتَبَةِ"), hr("إِلَّا", "حرف استثناء"),
         lit("قَارِئٌ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه مبتدأ بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
        [hr("مَا", "حرف نفي", "HARF", "مبني على السكون لا محل له من الإعراب."),
         hr("فِي", "حرف جر"), jar_noun("الْمَحْطَّةِ"), hr("إِلَّا", "حرف استثناء"),
         lit("مُسَافِرٌ", "مستثنى", "مرفوع وعلامة رفعه الضمة الظاهرة؛ لأنه مبتدأ بعد الاستثناء في الكلام المنفي.", "اسم", "nom", "damma", key="MUSTATHNA")],
    ]),
), focus=(26,), targets=("MUSTATHNA",)))

# ---- ٢٧ المنادى ---------------------------------------------------------------
MUNANDA_3ALAM = "مبني على الضم في محل نصب لأنه علم مفرد."
P2.append(Pattern("Y45-nida-mudaf", (
    hr("يَا", "حرف نداء"),
    phrase("MUNANDA", [
        [lit("طَالِبَ", "منادى", "منصوب وعلامة نصبه الفتحة الظاهرة لأنه مضاف.", "اسم", "acc", "fatha"), genk("الْعِلْمِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("صَاحِبَ", "منادى", "منصوب وعلامة نصبه الفتحة الظاهرة لأنه مضاف.", "اسم", "acc", "fatha"), genk("الْحَقِّ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("صَاحِبَ", "منادى", "منصوب وعلامة نصبه الفتحة الظاهرة لأنه مضاف.", "اسم", "acc", "fatha"), genk("الْكَرَمِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("طَالِبَ", "منادى", "منصوب وعلامة نصبه الفتحة الظاهرة لأنه مضاف.", "اسم", "acc", "fatha"), genk("الْمَعْرِفَةِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("بَانِيَ", "منادى", "منصوب وعلامة نصبه الفتحة الظاهرة لأنه مضاف.", "اسم", "acc", "fatha"), genk("الْمَجْدِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("حَارِسَ", "منادى", "منصوب وعلامة نصبه الفتحة الظاهرة لأنه مضاف.", "اسم", "acc", "fatha"), genk("الْوَطَنِ", "مضاف إليه", "MUDHAF_ILAYH")],
    ]),
    phrase("AMR", [[amr("اجْتَهِدْ")], [amr("اثْبُتْ")], [amr("اسْعَ")], [amr("انْهَضْ")]]),
), focus=(27,), targets=("MUNANDA", "HARF")))
P2.append(Pattern("Y46-nida-f", (
    hr("يَا", "حرف نداء"),
    choice("MUNANDA", [
        lit("فَاطِمَةُ", "منادى", MUNANDA_3ALAM, "اسم"),
        lit("مَرْيَمُ", "منادى", MUNANDA_3ALAM, "اسم"),
        lit("سَارَةُ", "منادى", MUNANDA_3ALAM, "اسم"),
        lit("زَيْنَبُ", "منادى", MUNANDA_3ALAM, "اسم"),
    ]),
    phrase("AMR", [[amr("اجْتَهِدِي")], [amr("اسْمَعِي")], [amr("انْتَبِهِي")], [amr("اهْدَئِي")]]),
), focus=(27,), targets=("MUNANDA", "HARF")))
P2.append(Pattern("Y47-nida-muthanna", (
    hr("يَا", "حرف نداء"),
    choice("MUNANDA", [
        lit("طَالِبَانِ", "منادى", "مبني على الألف في محل نصب لأنه مثنى.", "اسم"),
        lit("مُعَلِّمَانِ", "منادى", "مبني على الألف في محل نصب لأنه مثنى.", "اسم"),
        lit("مُهَنْدِسَانِ", "منادى", "مبني على الألف في محل نصب لأنه مثنى.", "اسم"),
        lit("طَبِيبَانِ", "منادى", "مبني على الألف في محل نصب لأنه مثنى.", "اسم"),
    ]),
    phrase("AMR", [[amr("اجْتَهِدَا")], [amr("انْتَبِهَا")], [amr("تَعَاوَنَا")]]),
), focus=(27,), targets=("MUNANDA", "HARF")))

# ---- ٢٨ المفعول معه -------------------------------------------------------------
P2.append(Pattern("Y48-ma3ah", (
    phrase("JUMLA", [
        [past("سَافَرَ"), nomk("أَحْمَدُ", "فاعل", "FA3IL"), obj("وَالِدَهُ", "مفعول معه")],
        [past("سَافَرَ"), nomk("خَالِدُ", "فاعل", "FA3IL"), obj("وَصَدِيقَهُ", "مفعول معه")],
        [lit("سَافَرَتِ", "فعل ماض", TA, "فعل"), nomk("مَرْيَمُ", "فاعل", "FA3IL"), obj("وَأُخْتَهَا", "مفعول معه")],
        [past("عَادَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), obj("وَزَمِيلَهُ", "مفعول معه")],
        [past("خَرَجَ"), nomk("التَّاجِرُ", "فاعل", "FA3IL"), obj("وَشَرِيكَهُ", "مفعول معه")],
        [past("وَصَلَ"), nomk("الضَّيْفُ", "فاعل", "FA3IL"), obj("وَابْنَهُ", "مفعول معه")],
        [lit("خَرَجَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُعَلِّمَةُ", "فاعل", "FA3IL"), obj("وَطُلَّابَهَا", "مفعول معه")],
        [past("نَزَلَ"), nomk("الْمَطَرُ", "فاعل", "FA3IL"), obj("وَالْبَرْقَ", "مفعول معه")],
    ]),
), focus=(28,), targets=("JUMLA", "FA3IL")))

# ---- ٢٩ الجر بالإضافة ------------------------------------------------------------
P2.append(Pattern("Y49-idafa-mubtada", (
    phrase("JUMLA", [
        [nomk("بَابُ", "مبتدأ", "MUDHAF"), genk("الْفَصْلِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("مَفْتُوحٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("مِفْتَاحُ", "مبتدأ", "MUDHAF"), genk("الْبَيْتِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("مَفْقُودٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("لَوْحُ", "مبتدأ", "MUDHAF"), genk("الْفَصْلِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("جَدِيدٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("صُورَةُ", "مبتدأ", "MUDHAF"), genk("الْقِصَّةِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("جَمِيلَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("غِلَافُ", "مبتدأ", "MUDHAF"), genk("الْكِتَابِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("مُلَوَّنٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("حَقِيبَةُ", "مبتدأ", "MUDHAF"), genk("الطَّالِبِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("ثَقِيلَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("سَاعَةُ", "مبتدأ", "MUDHAF"), genk("الْحَائِطِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("دَقِيقَةٌ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
        [nomk("سُورُ", "مبتدأ", "MUDHAF"), genk("الْمَدْرَسَةِ", "مضاف إليه", "MUDHAF_ILAYH"), lit("عَالٍ", "خبر", NOM_SIGN, "اسم", "nom", "damma")],
    ]),
), focus=(29,), targets=("MUDHAF_ILAYH",)))
P2.append(Pattern("Y50-idafa-jar", (
    phrase("JUMLA", [
        [past("ذَهَبَ"), nomk("أَحْمَدُ", "فاعل", "FA3IL"), hr("إِلَى", "حرف جر"),
         genk("مَدْرَسَةِ", "اسم مجرور", "MAJRUR"), genk("خَالِدٍ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("سَارَ"), nomk("الْمُسَافِرُ", "فاعل", "FA3IL"), hr("إِلَى", "حرف جر"),
         genk("بَيْتِ", "اسم مجرور", "MAJRUR"), genk("جَارِهِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("جَلَسَ"), nomk("الطَّالِبُ", "فاعل", "FA3IL"), hr("فِي", "حرف جر"),
         genk("مَكْتَبَةِ", "اسم مجرور", "MAJRUR"), genk("الْمَدْرَسَةِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("عَمِلَ"), nomk("الْفَلَّاحُ", "فاعل", "FA3IL"), hr("فِي", "حرف جر"),
         genk("مَزْرَعَةِ", "اسم مجرور", "MAJRUR"), genk("أَبِيهِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("عَادَ"), nomk("الطَّبِيبُ", "فاعل", "FA3IL"), hr("إِلَى", "حرف جر"),
         genk("مُسْتَشْفَى", "اسم مجرور", "MAJRUR"), genk("الْمَدِينَةِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [lit("دَخَلَتِ", "فعل ماض", TA, "فعل"), nomk("الْمُعَلِّمَةُ", "فاعل", "FA3IL"), hr("إِلَى", "حرف جر"),
         genk("فَصْلِ", "اسم مجرور", "MAJRUR"), genk("طُلَّابِهَا", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("تَمَشَّى"), nomk("الضَّيْفُ", "فاعل", "FA3IL"), hr("فِي", "حرف جر"),
         genk("حَدِيقَةِ", "اسم مجرور", "MAJRUR"), genk("الْفُنْدُقِ", "مضاف إليه", "MUDHAF_ILAYH")],
        [past("وَصَلَ"), nomk("الْقِطَارُ", "فاعل", "FA3IL"), hr("إِلَى", "حرف جر"),
         genk("مَحَطَّةِ", "اسم مجرور", "MAJRUR"), genk("الْقَرْيَةِ", "مضاف إليه", "MUDHAF_ILAYH")],
    ]),
), focus=(29, 30), targets=("MUDHAF_ILAYH", "MAJRUR")))

# ---- ٣٠ الجر بحرف الجر ---------------------------------------------------------
P2.append(Pattern("Y51-harf-min", (
    choice("FI3L", [past("خَرَجَ"), past("عَادَ"), past("انْطَلَقَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    hr("مِنَ", "حرف جر"),
    noun("MAJRUR", "اسم مجرور", "gen", "place", only=PLACES_GO),
), focus=(30,), targets=("MAJRUR", "FI3L")))
P2.append(Pattern("Y52-harf-3an", (
    past("سَأَلَ"),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    hr("عَنِ", "حرف جر"),
    noun("MAJRUR", "اسم مجرور", "gen", "thing",
         only=("dars", "waqib", "qissa", "kitab", "x_jarida", "risala")),
), focus=(30,), targets=("MAJRUR", "FI3L")))
P2.append(Pattern("Y53-harf-hatta", (
    phrase("JUMLA", [
        [past("سَارَ"), nomk("الْقِطَارُ", "فاعل", "FA3IL"), hr("حَتَّى", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "place", only=("mahatta", "madina", "x_matar", "qarya", "x_shati"))],
        [lit("سَارَتِ", "فعل ماض", TA, "فعل"), nomk("السَّيَّارَةُ", "فاعل", "FA3IL"), hr("حَتَّى", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "place", only=("mahatta", "madina", "x_matar", "qarya", "x_shati"))],
        [lit("سَارَتِ", "فعل ماض", TA, "فعل"), nomk("الْحَافِلَةُ", "فاعل", "FA3IL"), hr("حَتَّى", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "place", only=("mahatta", "madina", "x_matar", "qarya", "x_shati"))],
    ]),
), focus=(30,), targets=("MAJRUR", "FA3IL")))
P2.append(Pattern("Y54-harf-3ala", (
    choice("FI3L", [past("جَلَسَ"), past("وَقَفَ"), past("صَعِدَ")]),
    noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    hr("عَلَى", "حرف جر"),
    noun("MAJRUR", "اسم مجرور", "gen", "thing", only=("kursi", "tawila", "x_sullam", "maktab")),
), focus=(30,), targets=("MAJRUR", "FI3L")))
P2.append(Pattern("Y55-harf-li", (
    noun("MUBTADA", "مبتدأ", "nom", "thing", only=HOME_THINGS),
    choice("KHABAR_LI", [
        lit("لِأَحْمَدَ", "حرف جر", "مبني على الكسر لا محل له من الإعراب، والجار والمجرور في محل رفع خبر.", "حرف"),
        lit("لِخَالِدٍ", "حرف جر", "مبني على الكسر لا محل له من الإعراب، والجار والمجرور في محل رفع خبر.", "حرف"),
        lit("لِمُحَمَّدٍ", "حرف جر", "مبني على الكسر لا محل له من الإعراب، والجار والمجرور في محل رفع خبر.", "حرف"),
        lit("لِسَارَةَ", "حرف جر", "مبني على الكسر لا محل له من الإعراب، والجار والمجرور في محل رفع خبر.", "حرف"),
        lit("لِفَاطِمَةَ", "حرف جر", "مبني على الكسر لا محل له من الإعراب، والجار والمجرور في محل رفع خبر.", "حرف"),
    ]),
), focus=(30,), targets=("KHABAR_LI", "MUBTADA")))

EXTRA2_PATTERNS = P2
