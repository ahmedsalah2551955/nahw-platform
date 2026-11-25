"""patterns_extra.py — أُطر إضافية لتنويع جمل الدروس ١–١٠.

تُضاف إلى PATTERNS عند التوليد (انظر generate_content.py). كل جملة هنا
مفهومة المعنى، ومفرداتها تُختار من المعجم بقيود `only` حتى لا تتنافر.
"""

from __future__ import annotations

from .patterns import (Pattern, adj, amr, choice, harf, lit, mudhaf, noun, obj,
                       past, phrase, pres)

TA = "مبني على الفتح، والتاء حرف تأنيث ساكن لا محل له من الإعراب."
JAZM = "مجزوم وعلامة جزمه السكون."
NASB = "منصوب وعلامة نصبه الفتحة الظاهرة."
SOKUN = "مبني على السكون لا محل له من الإعراب."


def hr(word: str, role: str, key: str = "HARF", sign: str = SOKUN) -> dict:
    return lit(word, role, sign, "حرف", key=key)


def jazm(word: str) -> dict:
    return lit(word, "فعل مضارع", JAZM, "فعل", "jazm", "sukun", key="FI3L")


def nasb(word: str) -> dict:
    return lit(word, "فعل مضارع", NASB, "فعل", "acc", "fatha", key="FI3L")


MEN = ("talib", "mu3allim", "walad", "ab", "akh", "fallah", "tabib", "muhandis", "3amil",
       "tajir", "jar", "sadiq", "musafir", "khabbaz", "najjar", "baia3", "haris", "mudarris",
       "x_tabbakh", "x_rassam", "x_saiq", "x_khayyat", "x_3alim", "x_katib", "x_sha3ir",
       "x_mudir", "x_la3ib", "x_khal", "x_jadd")
WOMEN = ("umm", "ukht", "mumarrida", "mu3allima", "x_tabbakha", "x_khayyata", "x_katiba",
         "x_3alima", "x_mudira", "x_jadda", "x_bint")
PLACES_GO = ("madrasa", "hadiqa", "suq", "masjid", "madina", "qarya", "maktaba", "mazra3a",
             "mahatta", "x_matar", "x_mathaf", "x_masna3", "x_makhbaz", "x_saydaliyya",
             "x_shati", "x_funduq", "x_masrah", "x_jazira")
READ = ("kitab", "qissa", "risala", "x_jarida", "x_majalla", "x_mu3jam", "dars")
HOME_THINGS = ("kitab", "qalam", "daftar", "haqiba", "kub", "x_sahn", "x_ibriq", "x_mi3taf",
               "x_qamis", "x_kharita", "x_mistara", "x_misbah", "x_wisada", "x_tilfaz",
               "x_jaras", "x_khatam", "x_waraqa")
SURFACES = ("tawila", "raf", "kursi", "maktab", "x_khizana", "x_sullam")
ANIM = ("usfur", "tair", "qitt", "hisan", "asad", "nahla", "farasha", "x_jamal", "x_hamama",
        "x_ghazal", "x_arnab", "x_fil", "x_kharuf", "x_baqara", "x_nasr")

SOM = (1, 2, 3, 4, 5, 6, 10, 13, 14)       # أُطر عامة للأقسام والعلامات
PREPS = ("فِي", "عَلَى")


def goes(pid, fi3l_list, fem=False, focus=SOM):
    people = WOMEN if fem else MEN
    return Pattern(pid, (
        choice("FI3L", fi3l_list),
        noun("FA3IL", "فاعل", "nom", "person", gender="f" if fem else "m", only=people),
        hr("إِلَى", "حرف جر"),
        noun("MAJRUR", "اسم مجرور", "gen", "place", only=PLACES_GO),
    ), focus=focus, targets=("FA3IL", "MAJRUR", "FI3L", "HARF"))


def pres_f(w):
    return pres(w)


EXTRA_PATTERNS = [
    # ---- ذهاب ووصول ------------------------------------------------------
    goes("X01-go-past-m", [past("ذَهَبَ"), past("سَافَرَ"), past("وَصَلَ"), past("عَادَ"), past("رَجَعَ")]),
    goes("X02-go-past-f", [past("ذَهَبَتْ", TA), past("سَافَرَتْ", TA), past("وَصَلَتْ", TA), past("عَادَتْ", TA)], fem=True),
    goes("X03-go-pres-m", [pres("يَذْهَبُ"), pres("يُسَافِرُ"), pres("يَصِلُ"), pres("يَعُودُ"), pres("يَرْجِعُ")]),
    goes("X04-go-pres-f", [pres("تَذْهَبُ"), pres("تُسَافِرُ"), pres("تَصِلُ"), pres("تَعُودُ")], fem=True),
    # ---- جلوس ووقوف --------------------------------------------------------
    Pattern("X05-sit", (
        choice("FI3L", [past("جَلَسَ"), past("وَقَفَ"), past("نَامَ"), past("انْتَظَرَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        phrase("PP", [
            [hr("فِي", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "place", only=PLACES_GO)],
            [hr("عَلَى", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "thing", only=SURFACES)],
        ]),
    ), focus=SOM, targets=("FA3IL", "MAJRUR", "FI3L", "PP")),
    # ---- أكل وشرب ---------------------------------------------------------
    Pattern("X06-drink", (
        choice("FI3L", [pres("يَشْرَبُ"), pres("يُحِبُّ"), pres("يَطْلُبُ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        choice("MAFUL", [obj("الْمَاءَ"), obj("الْحَلِيبَ"), obj("الشَّايَ"), obj("الْعَصِيرَ"), obj("الْقَهْوَةَ")]),
    ), focus=(1, 2, 3, 6, 10, 11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    Pattern("X07-eat", (
        choice("FI3L", [past("أَكَلَ"), past("اشْتَرَى"), past("طَلَبَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        choice("MAFUL", [obj("الْخُبْزَ"), obj("التُّفَّاحَ"), obj("الْعَسَلَ"), obj("الْجُبْنَ"), obj("الْأَرُزَّ")]),
    ), focus=(1, 2, 3, 6, 10, 11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    # ---- قراءة وكتابة --------------------------------------------------------
    Pattern("X08-read-m", (
        choice("FI3L", [pres("يَقْرَأُ"), pres("يُطَالِعُ"), pres("يَفْتَحُ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=READ),
    ), focus=SOM + (11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    Pattern("X09-write-f", (
        choice("FI3L", [past("كَتَبَتْ", TA), past("قَرَأَتْ", TA), past("رَاجَعَتْ", TA)]),
        noun("FA3IL", "فاعل", "nom", "person", gender="f", only=WOMEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=READ),
    ), focus=SOM + (11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    Pattern("X10-write-m", (
        choice("FI3L", [past("كَتَبَ"), past("قَرَأَ"), past("رَاجَعَ"), past("فَتَحَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=READ),
    ), focus=SOM + (11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    # ---- نظافة وترتيب -------------------------------------------------------------
    Pattern("X11-clean", (
        choice("FI3L", [pres("يُنَظِّفُ"), pres("يُرَتِّبُ"), pres("يُصْلِحُ"), pres("يَحْمِلُ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=HOME_THINGS),
    ), focus=(1, 6, 10, 11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    Pattern("X12-clean-f", (
        choice("FI3L", [pres("تُنَظِّفُ"), pres("تُرَتِّبُ"), pres("تَحْمِلُ"), pres("تَغْسِلُ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="f", only=WOMEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=HOME_THINGS),
    ), focus=(1, 6, 10, 11, 20), targets=("FA3IL", "MAFUL", "FI3L")),
    # ---- جملة اسمية: مبتدأ + شبه جملة ------------------------------------------
    Pattern("X13-thing-on", (
        noun("MUBTADA", "مبتدأ", "nom", "thing", only=HOME_THINGS),
        phrase("PP", [
            [hr("عَلَى", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "thing", only=SURFACES)],
            [hr("فِي", "حرف جر"), noun("MAJRUR", "اسم مجرور", "gen", "thing", only=("haqiba", "x_khizana", "bayt", "fasl", "ghurfa"))],
        ]),
    ), focus=(1, 2, 4, 5, 10, 14, 30), targets=("MUBTADA", "MAJRUR", "PP")),
    Pattern("X14-animal", (
        noun("MUBTADA", "مبتدأ", "nom", "animal", only=ANIM),
        adj("KHABAR", "خبر", "nom", "animal", gender="agree:MUBTADA"),
    ), focus=(1, 2, 5, 10, 13, 14), targets=("MUBTADA", "KHABAR")),
    Pattern("X15-animal-verb", (
        noun("MUBTADA", "مبتدأ", "nom", "animal", only=ANIM),
        choice("FI3L", [pres("يَجْرِي"), pres("يَأْكُلُ"), pres("يَنَامُ"), pres("يَقِفُ")]),
    ), focus=(2, 5, 14), targets=("MUBTADA", "FI3L")),
    Pattern("X16-person-adj", (
        noun("MUBTADA", "مبتدأ", "nom", "person", only=MEN + WOMEN),
        adj("KHABAR", "خبر", "nom", "person", gender="agree:MUBTADA",
            only=("x_shuja3", "x_karim", "x_mukhlis", "x_3aqil", "x_muaddab", "x_hakim",
                  "x_nabil", "x_sabur", "mujtahid", "nashit", "dhaki")),
    ), focus=(1, 2, 5, 13, 14), targets=("MUBTADA", "KHABAR")),
    Pattern("X17-idafa-b", (
        mudhaf("MUDHAF", "مبتدأ", "nom", "thing", only=("haqiba", "kitab", "daftar", "bab", "miftah", "qalam")),
        noun("MUDHAF_ILAYH", "مضاف إليه", "gen", "person", only=MEN + WOMEN),
        adj("KHABAR", "خبر", "nom", "thing", gender="agree:MUDHAF",
            only=("jadid", "qadim", "x_thaqil", "x_khafif", "x_aniq", "x_thamin", "kabir", "saghir")),
    ), focus=(2, 5, 14, 29), targets=("MUDHAF_ILAYH", "KHABAR")),
    # ---- حروف ونفي واستفهام وعطف ------------------------------------------------------
    Pattern("X18-lam", (
        phrase("NEG", [
            [hr("لَمْ", "حرف نفي وجزم"), jazm("يَحْضُرْ")],
            [hr("لَمْ", "حرف نفي وجزم"), jazm("يَتَأَخَّرْ")],
            [hr("لَمْ", "حرف نفي وجزم"), jazm("يَنْسَ")],
            [hr("لَمْ", "حرف نفي وجزم"), jazm("يَغِبْ")],
        ]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    ), focus=(1, 3, 4, 10, 44), targets=("FA3IL", "HARF", "FI3L")),
    Pattern("X19-lan", (
        phrase("NEG", [
            [hr("لَنْ", "حرف نصب ونفي", "HARF", "مبني على السكون لا محل له من الإعراب."), nasb("يَنْجَحَ")],
            [hr("لَنْ", "حرف نصب ونفي", "HARF", "مبني على السكون لا محل له من الإعراب."), nasb("يَتَوَقَّفَ")],
            [hr("لَنْ", "حرف نصب ونفي", "HARF", "مبني على السكون لا محل له من الإعراب."), nasb("يَيْأَسَ")],
        ]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    ), focus=(4, 10), targets=("FA3IL", "HARF", "FI3L")),
    Pattern("X20-hal", (
        hr("هَلْ", "حرف استفهام"),
        choice("FI3L", [past("وَصَلَ"), past("حَضَرَ"), past("نَجَحَ"), past("عَادَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    ), focus=(1, 3, 4, 47), targets=("FA3IL", "HARF", "FI3L"), tail="؟"),
    Pattern("X21-hal-f", (
        hr("هَلْ", "حرف استفهام"),
        choice("FI3L", [past("وَصَلَتْ", TA), past("حَضَرَتْ", TA), past("نَجَحَتْ", TA), past("عَادَتْ", TA)]),
        noun("FA3IL", "فاعل", "nom", "person", gender="f", only=WOMEN),
    ), focus=(3, 4, 47), targets=("FA3IL", "HARF", "FI3L"), tail="؟"),
    Pattern("X22-thumma", (
        phrase("SEQ", [
            [pres("يَدْرُسُ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
             hr("ثُمَّ", "حرف عطف"), lit("يَلْعَبُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma")],
            [pres("يَعْمَلُ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
             hr("ثُمَّ", "حرف عطف"), lit("يَرْتَاحُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma")],
            [pres("يَقْرَأُ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
             hr("ثُمَّ", "حرف عطف"), lit("يَكْتُبُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma")],
            [pres("يَأْكُلُ"), noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
             hr("ثُمَّ", "حرف عطف"), lit("يَنَامُ", "فعل مضارع", "مرفوع وعلامة رفعه الضمة الظاهرة.", "فعل", "nom", "damma")],
        ]),
    ), focus=(1, 3, 4, 5, 6, 10), targets=("FA3IL", "HARF")),
    Pattern("X23-qad", (
        hr("قَدْ", "حرف تحقيق"),
        choice("FI3L", [past("نَجَحَ"), past("وَصَلَ"), past("حَضَرَ"), past("نَامَ"), past("عَادَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    ), focus=(1, 3, 4, 6), targets=("FA3IL", "HARF", "FI3L")),
    Pattern("X24-sawfa", (
        hr("سَوْفَ", "حرف استقبال", "HARF", "مبني على الفتح لا محل له من الإعراب."),
        choice("FI3L", [pres("يُسَافِرُ"), pres("يَصِلُ"), pres("يَعُودُ"), pres("يَزُورُ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
    ), focus=(1, 3, 4, 6), targets=("FA3IL", "HARF", "FI3L")),
    Pattern("X25-ta-fa3il", (
        choice("FI3L", [lit("كَتَبْتُ", "فعل ماض", "مبني على السكون لاتصاله بتاء الفاعل، والتاء ضمير متصل في محل رفع فاعل.", "فعل"),
                        lit("قَرَأْتُ", "فعل ماض", "مبني على السكون لاتصاله بتاء الفاعل، والتاء ضمير متصل في محل رفع فاعل.", "فعل"),
                        lit("رَسَمْتُ", "فعل ماض", "مبني على السكون لاتصاله بتاء الفاعل، والتاء ضمير متصل في محل رفع فاعل.", "فعل")]),
        noun("MAFUL", "مفعول به", "acc", "thing", only=("risala", "qissa", "dars", "sura", "x_kharita")),
    ), focus=(3, 6, 8, 9), targets=("FI3L", "MAFUL")),
    Pattern("X26-nida", (
        hr("يَا", "حرف نداء"),
        choice("MUNANDA", [
            lit("أَحْمَدُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
            lit("سَامِي", "منادى", "مبني على الضم المقدر في محل نصب لأنه علم مفرد.", "اسم"),
            lit("خَالِدُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
            lit("مَرْيَمُ", "منادى", "مبني على الضم في محل نصب لأنه علم مفرد.", "اسم"),
        ]),
        phrase("AMR", [
            [amr("اجْتَهِدْ")], [amr("اهْدَأْ")], [amr("اسْمَعْ")], [amr("انْتَبِهْ")],
        ]),
    ), focus=(2, 4, 8, 9, 27), targets=("MUNANDA", "HARF")),
    # ---- جملة اسمية فعلية ----------------------------------------------------------------
    Pattern("X27-jumla-khabar", (
        noun("MUBTADA", "مبتدأ", "nom", "person", gender="m", only=MEN),
        choice("FI3L", [pres("يَجْتَهِدُ"), pres("يَعْمَلُ"), pres("يَنْجَحُ"), pres("يَتَعَلَّمُ"), pres("يَسْمَعُ")]),
    ), focus=(5, 14), targets=("MUBTADA", "FI3L")),
    Pattern("X28-jumla-khabar-f", (
        noun("MUBTADA", "مبتدأ", "nom", "person", gender="f", only=WOMEN),
        choice("FI3L", [pres("تَجْتَهِدُ"), pres("تَعْمَلُ"), pres("تَنْجَحُ"), pres("تَتَعَلَّمُ"), pres("تَسْمَعُ")]),
    ), focus=(5, 14), targets=("MUBTADA", "FI3L")),
    Pattern("X29-place-adj", (
        noun("MUBTADA", "مبتدأ", "nom", "place", only=PLACES_GO),
        adj("KHABAR", "خبر", "nom", "place", gender="agree:MUBTADA"),
    ), focus=(1, 2, 5, 13, 14), targets=("MUBTADA", "KHABAR")),
    Pattern("X30-abstract-adj", (
        noun("MUBTADA", "مبتدأ", "nom", "abstract",
             only=("x_sidq", "x_amana", "x_karam", "x_shaja3a", "x_tasamuh", "x_sihha", "x_watan",
                   "x_salam", "x_3adl", "x_ikhlas", "x_sadaqa", "x_dhaka", "x_hikma", "x_khayr",
                   "3ilm", "sabr", "adab", "ijtihad", "ta3awun", "amal")),
        adj("KHABAR", "خبر", "nom", "abstract", gender="agree:MUBTADA",
            only=("muhimm", "3azim", "nafi3", "wadih", "x_thamin_a", "x_jalil")),
    ), focus=(2, 5, 13, 14), targets=("MUBTADA", "KHABAR")),
    # ---- مثنى وجمع ----------------------------------------------------------------------
    Pattern("X31-dual-place", (
        noun("MUBTADA", "مبتدأ", "nom", "person", number="dual", gender="m",
             only=("talib", "mu3allim", "walad", "fallah", "tabib", "muhandis", "tajir", "jar", "sadiq", "3amil")),
        hr("فِي", "حرف جر"),
        noun("MAJRUR", "اسم مجرور", "gen", "place", only=PLACES_GO),
    ), focus=(5, 7, 31, 32), targets=("MUBTADA", "MAJRUR")),
    Pattern("X32-dual-verb", (
        choice("FI3L", [past("حَضَرَ"), past("نَجَحَ"), past("وَصَلَ"), past("عَادَ")]),
        noun("FA3IL", "فاعل", "nom", "person", number="dual", gender="m",
             only=("talib", "mu3allim", "walad", "fallah", "tabib", "muhandis", "tajir", "jar", "sadiq", "3amil")),
    ), focus=(6, 7, 11, 31, 32), targets=("FA3IL", "FI3L")),
    Pattern("X33-plural-m-place", (
        noun("MUBTADA", "مبتدأ", "nom", "person", number="pl", gender="m",
             only=("mu3allimun", "muhandisun", "tullab", "fallahun", "3amilun", "tujjar", "asdiqa", "atibba")),
        hr("فِي", "حرف جر"),
        noun("MAJRUR", "اسم مجرور", "gen", "place", only=PLACES_GO),
    ), focus=(5, 7, 31, 33), targets=("MUBTADA", "MAJRUR")),
    Pattern("X34-plural-f-verb", (
        choice("FI3L", [past("حَضَرَتْ", TA), past("نَجَحَتْ", TA), past("وَصَلَتْ", TA)]),
        noun("FA3IL", "فاعل", "nom", "person", number="pl", gender="f",
             only=("mu3allimat", "talibat", "mumarridat")),
    ), focus=(6, 7, 11, 31, 34), targets=("FA3IL", "FI3L")),
    Pattern("X35-plural-m-verb", (
        choice("FI3L", [pres("يَعْمَلُ"), pres("يَحْضُرُ"), pres("يَنْجَحُ"), pres("يَصِلُ")]),
        noun("FA3IL", "فاعل", "nom", "person", number="pl", gender="m",
             only=("mu3allimun", "muhandisun", "tullab", "fallahun", "3amilun", "tujjar", "asdiqa", "atibba")),
    ), focus=(6, 7, 11, 31, 33), targets=("FA3IL", "FI3L")),
    Pattern("X36-plural-things", (
        noun("MUBTADA", "مبتدأ", "nom", "plural", number="pl", only=("kutub", "aqlam", "abwab", "durus", "zuhur", "hadaiq")),
        hr("عَلَى", "حرف جر"),
        noun("MAJRUR", "اسم مجرور", "gen", "thing", only=SURFACES),
    ), focus=(5, 7, 14), targets=("MUBTADA", "MAJRUR")),
    # ---- إعراب وبناء (٨–٩) ------------------------------------------------------------
    Pattern("X37-hadhihi", (
        lit("هَذِهِ", "اسم إشارة", "مبني على الكسر في محل رفع مبتدأ.", "اسم", key="ISHARA"),
        noun("KHABAR", "خبر", "nom", "thing", definite=False, gender="f",
             only=("haqiba", "sa3a", "risala", "qissa", "sura", "nafidha", "tawila", "x_khizana", "x_wisada", "x_darraja", "x_jarida", "x_majalla")),
        adj("NAT", "نعت", "nom", "thing", gender="f", definite=False,
            only=("jadid", "kabir", "saghir", "jamil", "x_aniq", "x_thaqil", "x_khafif", "x_3atiq")),
    ), focus=(8, 9), targets=("ISHARA", "KHABAR")),
    Pattern("X38-huwa", (
        choice("DAMIR", [
            lit("هُوَ", "ضمير منفصل", "مبني على الفتح في محل رفع مبتدأ.", "اسم"),
        ]),
        noun("KHABAR", "خبر", "nom", "person", definite=False, gender="m",
             only=("talib", "mu3allim", "muhandis", "fallah", "tabib", "x_katib", "x_rassam", "x_3alim")),
        adj("NAT", "نعت", "nom", "person", gender="m", only=("mujtahid", "nashit", "x_karim", "x_shuja3", "x_hakim")),
    ), focus=(8, 9), targets=("DAMIR", "KHABAR")),
    Pattern("X39-hiya", (
        lit("هِيَ", "ضمير منفصل", "مبني على الفتح في محل رفع مبتدأ.", "اسم", key="DAMIR"),
        noun("KHABAR", "خبر", "nom", "person", definite=False, gender="f",
             only=("mu3allima", "mumarrida", "x_katiba", "x_3alima", "x_mudira", "x_khayyata")),
        adj("NAT", "نعت", "nom", "person", gender="f", only=("mujtahid", "nashit", "x_karim", "x_shuja3", "x_hakim")),
    ), focus=(8, 9), targets=("DAMIR", "KHABAR")),
    Pattern("X40-mabni-verb", (
        choice("FI3L", [past("كَتَبَ"), past("قَرَأَ"), past("فَتَحَ"), past("رَسَمَ"), past("حَمَلَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=READ),
    ), focus=(8, 9, 10), targets=("FI3L", "FA3IL", "MAFUL")),
    Pattern("X41-marfu3-verb", (
        choice("FI3L", [pres("يَكْتُبُ"), pres("يَقْرَأُ"), pres("يَفْتَحُ"), pres("يَرْسُمُ"), pres("يَحْمِلُ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=READ),
    ), focus=(8, 9, 10), targets=("FI3L", "FA3IL", "MAFUL")),
    Pattern("X42-ma3rab-noun-place", (
        noun("MUBTADA", "مبتدأ", "nom", "thing", only=HOME_THINGS),
        hr("فِي", "حرف جر"),
        noun("MAJRUR", "اسم مجرور", "gen", "place", only=("ghurfa", "bayt", "fasl", "matbakh", "qa3a", "mulhaq")),
    ), focus=(8, 9, 10), targets=("MUBTADA", "MAJRUR")),
    # ---- علامات الإعراب الأصلية (١٠) -----------------------------------------------------
    Pattern("X43-lam-maful", (
        hr("لَمْ", "حرف نفي وجزم"),
        choice("FI3L", [jazm("يَكْتُبْ"), jazm("يَفْتَحْ"), jazm("يَقْرَأْ"), jazm("يُغْلِقْ"), jazm("يَحْمِلْ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=("dars", "risala", "qissa", "waqib", "bab", "nafidha", "x_jarida")),
    ), focus=(10, 44), targets=("FI3L", "FA3IL", "MAFUL")),
    Pattern("X44-lan-maful", (
        hr("لَنْ", "حرف نصب ونفي", "HARF"),
        choice("FI3L", [nasb("يَكْتُبَ"), nasb("يَفْتَحَ"), nasb("يَقْرَأَ"), nasb("يَحْمِلَ")]),
        noun("FA3IL", "فاعل", "nom", "person", gender="m", only=MEN),
        noun("MAFUL", "مفعول به", "acc", "thing", only=("dars", "risala", "qissa", "waqib", "bab", "x_jarida")),
    ), focus=(10,), targets=("FI3L", "FA3IL", "MAFUL")),
    Pattern("X45-three-cases", (
        noun("MUBTADA", "مبتدأ", "nom", "person", only=MEN),
        choice("FI3L", [pres("يَشْتَرِي"), pres("يَبِيعُ"), pres("يَحْمِلُ")]),
        noun("MAFUL", "مفعول به", "acc", "thing", only=("kitab", "qalam", "daftar", "haqiba", "x_mi3taf", "x_qamis")),
        hr("مِنَ", "حرف جر"),
        noun("MAJRUR", "اسم مجرور", "gen", "place", only=("suq", "maktaba", "madina", "x_makhbaz")),
    ), focus=(10,), targets=("MUBTADA", "MAFUL", "MAJRUR")),
]
