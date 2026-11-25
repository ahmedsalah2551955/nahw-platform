"""lexicon_extra.py — مفردات إضافية لتنويع القطع (الدروس ١–١٠).

تُضاف إلى قوائم lexicon.py عند الاستيراد، فتدخل في فهارس المولّد تلقائيًا.
كل الكلمات مشكولة، وجذوعها بلا حركة الإعراب الأخيرة كما في lexicon.py.
"""

from __future__ import annotations

from . import lexicon as LX

N = LX.Noun
A = LX.Adjective

EXTRA_THINGS = [
    N("x_misbah", "الْمِصْبَاح", tags=("thing",)),
    N("x_wisada", "الْوِسَادَة", "f", tags=("thing",)),
    N("x_sajjada", "السَّجَّادَة", "f", tags=("thing",)),
    N("x_khizana", "الْخِزَانَة", "f", tags=("thing",)),
    N("x_mil3aqa", "الْمِلْعَقَة", "f", tags=("thing",)),
    N("x_sahn", "الصَّحْن", tags=("thing",)),
    N("x_ibriq", "الْإِبْرِيق", tags=("thing",)),
    N("x_mi3taf", "الْمِعْطَف", tags=("thing",)),
    N("x_qamis", "الْقَمِيص", tags=("thing",)),
    N("x_kharita", "الْخَرِيطَة", "f", tags=("thing",)),
    N("x_mistara", "الْمِسْطَرَة", "f", tags=("thing",)),
    N("x_mimhat", "الْمِمْحَاة", "f", tags=("thing",)),
    N("x_miraw", "الْمِرْوَحَة", "f", tags=("thing",)),
    N("x_tilfaz", "التِّلْفَاز", tags=("thing",)),
    N("x_darraja", "الدَّرَّاجَة", "f", tags=("thing",)),
    N("x_qatar", "الْقِطَار", tags=("thing",)),
    N("x_tayyara", "الطَّائِرَة", "f", tags=("thing",)),
    N("x_jarida", "الْجَرِيدَة", "f", tags=("thing",)),
    N("x_majalla", "الْمَجَلَّة", "f", tags=("thing",)),
    N("x_mu3jam", "الْمُعْجَم", tags=("thing",)),
    N("x_khatam", "الْخَاتَم", tags=("thing",)),
    N("x_waraqa", "الْوَرَقَة", "f", tags=("thing",)),
    N("x_sullam", "السُّلَّم", tags=("thing",)),
    N("x_jaras", "الْجَرَس", tags=("thing",)),
    N("x_mizalla", "الْمِظَلَّة", "f", tags=("thing",)),
    N("x_qubba3a", "الْقُبَّعَة", "f", tags=("thing",)),
]
EXTRA_PERSONS = [
    N("x_tabbakh", "الطَّبَّاخ", tags=("person",)),
    N("x_rassam", "الرَّسَّام", tags=("person",)),
    N("x_saiq", "السَّائِق", tags=("person",)),
    N("x_khayyat", "الْخَيَّاط", tags=("person",)),
    N("x_3alim", "الْعَالِم", tags=("person",)),
    N("x_katib", "الْكَاتِب", tags=("person",)),
    N("x_sha3ir", "الشَّاعِر", tags=("person",)),
    N("x_mudir", "الْمُدِير", tags=("person",)),
    N("x_la3ib", "اللَّاعِب", tags=("person",)),
    N("x_dayf", "الضَّيْف", tags=("person",)),
    N("x_jundi", "الْجُنْدِيّ", tags=("person",)),
    N("x_khal", "الْخَال", tags=("person",)),
    N("x_jadd", "الْجَدّ", tags=("person",)),
    N("x_tabbakha", "الطَّبَّاخَة", "f", tags=("person",)),
    N("x_khayyata", "الْخَيَّاطَة", "f", tags=("person",)),
    N("x_katiba", "الْكَاتِبَة", "f", tags=("person",)),
    N("x_3alima", "الْعَالِمَة", "f", tags=("person",)),
    N("x_mudira", "الْمُدِيرَة", "f", tags=("person",)),
    N("x_jadda", "الْجَدَّة", "f", tags=("person",)),
    N("x_bint", "الْبِنْت", "f", tags=("person",)),
]
EXTRA_PLACES = [
    N("x_matar", "الْمَطَار", tags=("place",)),
    N("x_mathaf", "الْمَتْحَف", tags=("place",)),
    N("x_masna3", "الْمَصْنَع", tags=("place",)),
    N("x_makhbaz", "الْمَخْبَز", tags=("place",)),
    N("x_saydaliyya", "الصَّيْدَلِيَّة", "f", tags=("place",)),
    N("x_shati", "الشَّاطِئ", tags=("place",)),
    N("x_jabal", "الْجَبَل", tags=("place",)),
    N("x_ghaba", "الْغَابَة", "f", tags=("place",)),
    N("x_mahkama", "الْمَحْكَمَة", "f", tags=("place",)),
    N("x_funduq", "الْفُنْدُق", tags=("place",)),
    N("x_buhayra", "الْبُحَيْرَة", "f", tags=("place",)),
    N("x_jazira", "الْجَزِيرَة", "f", tags=("place",)),
    N("x_masrah", "الْمَسْرَح", tags=("place",)),
]
EXTRA_ABSTRACTS = [
    N("x_sidq", "الصِّدْق", tags=("abstract",)),
    N("x_amana", "الْأَمَانَة", "f", tags=("abstract",)),
    N("x_karam", "الْكَرَم", tags=("abstract",)),
    N("x_shaja3a", "الشَّجَاعَة", "f", tags=("abstract",)),
    N("x_tasamuh", "التَّسَامُح", tags=("abstract",)),
    N("x_sihha", "الصِّحَّة", "f", tags=("abstract",)),
    N("x_watan", "الْوَطَن", tags=("abstract",)),
    N("x_salam", "السَّلَام", tags=("abstract",)),
    N("x_3adl", "الْعَدْل", tags=("abstract",)),
    N("x_ikhlas", "الْإِخْلَاص", tags=("abstract",)),
    N("x_sadaqa", "الصَّدَاقَة", "f", tags=("abstract",)),
    N("x_dhaka", "الذَّكَاء", tags=("abstract",)),
    N("x_hikma", "الْحِكْمَة", "f", tags=("abstract",)),
    N("x_khayr", "الْخَيْر", tags=("abstract",)),
]
EXTRA_ANIMALS = [
    N("x_jamal", "الْجَمَل", tags=("thing", "animal")),
    N("x_hamama", "الْحَمَامَة", "f", tags=("thing", "animal")),
    N("x_ghazal", "الْغَزَال", tags=("thing", "animal")),
    N("x_arnab", "الْأَرْنَب", tags=("thing", "animal")),
    N("x_fil", "الْفِيل", tags=("thing", "animal")),
    N("x_kharuf", "الْخَرُوف", tags=("thing", "animal")),
    N("x_baqara", "الْبَقَرَة", "f", tags=("thing", "animal")),
    N("x_nasr", "النَّسْر", tags=("thing", "animal")),
]
EXTRA_OBJECTS_UNUSED = [
    N("x_jarida", "الْجَرِيدَة", "f", tags=("thing",)),
    N("x_majalla", "الْمَجَلَّة", "f", tags=("thing",)),
    N("x_mu3jam", "الْمُعْجَم", tags=("thing",)),
    N("x_waraqa", "الْوَرَقَة", "f", tags=("thing",)),
]

EXTRA_THING_ADJS = [
    A("x_aniq", "أَنِيق", "أَنِيقَة", ("thing",)),
    A("x_thaqil", "ثَقِيل", "ثَقِيلَة", ("thing",)),
    A("x_khafif", "خَفِيف", "خَفِيفَة", ("thing",)),
    A("x_3atiq", "عَتِيق", "عَتِيقَة", ("thing",)),
    A("x_mulawwan", "مُلَوَّن", "مُلَوَّنَة", ("thing",)),
    A("x_murih", "مُرِيح", "مُرِيحَة", ("thing",)),
    A("x_thamin", "ثَمِين", "ثَمِينَة", ("thing",)),
]
EXTRA_PERSON_ADJS = [
    A("x_shuja3", "شُجَاع", "شُجَاعَة", ("person",)),
    A("x_karim", "كَرِيم", "كَرِيمَة", ("person",)),
    A("x_mukhlis", "مُخْلِص", "مُخْلِصَة", ("person",)),
    A("x_3aqil", "عَاقِل", "عَاقِلَة", ("person",)),
    A("x_muaddab", "مُؤَدَّب", "مُؤَدَّبَة", ("person",)),
    A("x_hakim", "حَكِيم", "حَكِيمَة", ("person",)),
    A("x_nabil", "نَبِيل", "نَبِيلَة", ("person",)),
    A("x_sabur", "صَبُور", "صَبُورَة", ("person",)),
]
EXTRA_PLACE_ADJS = [
    A("x_mashhur", "مَشْهُور", "مَشْهُورَة", ("place",)),
    A("x_3ariq", "عَرِيق", "عَرِيقَة", ("place",)),
]
EXTRA_ANIMAL_ADJS = [
    A("x_qawi", "قَوِيّ", "قَوِيَّة", ("animal",)),
    A("x_wadi3", "وَدِيع", "وَدِيعَة", ("animal",)),
]
EXTRA_ABSTRACT_ADJS = [
    A("x_thamin_a", "ثَمِين", "ثَمِينَة", ("abstract",)),
    A("x_jalil", "جَلِيل", "جَلِيلَة", ("abstract",)),
]


def install() -> None:
    LX.THINGS.extend(EXTRA_THINGS)
    LX.PERSONS.extend(EXTRA_PERSONS)
    LX.PLACES.extend(EXTRA_PLACES)
    LX.ABSTRACTS.extend(EXTRA_ABSTRACTS)
    LX.ANIMALS.extend(EXTRA_ANIMALS)
    pass
    LX.THING_ADJS.extend(EXTRA_THING_ADJS)
    LX.PERSON_ADJS.extend(EXTRA_PERSON_ADJS)
    LX.PLACE_ADJS.extend(EXTRA_PLACE_ADJS)
    LX.ANIMAL_ADJS.extend(EXTRA_ANIMAL_ADJS)
    LX.ABSTRACT_ADJS.extend(EXTRA_ABSTRACT_ADJS)


install()
