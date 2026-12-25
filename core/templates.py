"""
Базовые языки-шаблоны (Русский, Английский, Китайский).
Каждый шаблон полностью укомплектован: заполнены все разделы — фонология,
морфология, лексикон (словарь Лейпциг-Джакарты), словообразование, синтаксис,
прагматика, письменность, парадигмы и лейпциг-словарь.
"""
from __future__ import annotations
import random

from core.model import (
    Language, Vowel, Consonant, Prosody, Phonotactics, LangType,
    MorphemeTypes, MorphProcess, PartOfSpeech, GramCategory, GramCategoryGroup,
    Syntax, WritingSystem, Word, Affix, CompoundRule, Paradigm, AffixRule,
    Register, Pragmatics,
)
from core.leipzig_words import leipzig_words

_CATS_NONE: list[str] = []
_CATS_NOUN = ["Падеж", "Число", "Род"]
_CATS_PRONOUN = ["Падеж", "Число", "Род", "Лицо"]
_CATS_VERB = ["Время", "Вид", "Наклонение", "Залог", "Лицо", "Число"]
_CATS_ADJ = ["Падеж", "Число", "Род", "Степень сравнения"]
_CATS_ADV = ["Степень сравнения"]
_CATS_NUM = ["Падеж", "Число", "Род"]

_POS = [
    ("noun", "Существительное", "Noun", "content", _CATS_NOUN),
    ("pronoun", "Местоимение", "Pronoun", "content", _CATS_PRONOUN),
    ("verb", "Глагол", "Verb", "content", _CATS_VERB),
    ("adjective", "Прилагательное", "Adjective", "content", _CATS_ADJ),
    ("numeral", "Числительное", "Numeral", "content", _CATS_NUM),
    ("adverb", "Наречие", "Adverb", "content", _CATS_ADV),
    ("preposition", "Предлог", "Preposition", "function", _CATS_NONE),
    ("conjunction", "Союз", "Conjunction", "function", _CATS_NONE),
    ("particle", "Частица", "Particle", "function", _CATS_NONE),
    ("interjection", "Междометие", "Interjection", "function", _CATS_NONE),
]


def _pos():
    return [PartOfSpeech(id=i, name_ru=ru, name_en=en, pos_class=cls,
                         applicable_cats=list(cats))
            for i, ru, en, cls, cats in _POS]


def _gram_groups(spec):
    groups = []
    for name, (ctype, vals) in spec.items():
        values = []
        for v in vals:
            if isinstance(v, tuple):
                g = GramCategory(name=v[0], abbr=v[1] if len(v) > 1 else "")
                if len(v) > 2:
                    third = v[2]
                    if isinstance(third, dict):
                        g.suffixes = third
                    else:
                        g.suffix = third
                values.append(g)
            else:
                values.append(GramCategory(name=v))
        groups.append(GramCategoryGroup(name=name, cat_type=ctype, values=values))
    return groups


def _gen_roots(cons, vowels, n=100, seed=7):
    rnd = random.Random(seed)
    return [rnd.choice(cons) + rnd.choice(vowels) + rnd.choice(cons) for _ in range(n)]


_PRONOUNS = {
    "ru": [("я", "я", "ja"), ("ты", "ты", "tɨ"), ("он", "он", "on"),
           ("она", "она", "ɐˈna"), ("мы", "мы", "mɨ"), ("вы", "вы", "vɨ"),
           ("они", "они", "ɐˈnʲi")],
    "en": [("I", "я", "aɪ"), ("you", "ты", "juː"), ("he", "он", "hiː"),
           ("she", "она", "ʃiː"), ("we", "мы", "wiː"), ("they", "они", "ðeɪ")],
    "zh": [("我", "я", "wǒ"), ("你", "ты", "nǐ"), ("他", "он", "tā"),
           ("她", "она", "tā"), ("我们", "мы", "wǒmen"), ("你们", "вы", "nǐmen"),
           ("他们", "они", "tāmen")],
}


def _pronouns(lang):
    return [Word(conword=con, localword=loc, pos_id="pronoun", pronunciation=pron)
            for con, loc, pron in _PRONOUNS.get(lang, [])]


def _apply_syntax(s: Syntax, **kw):
    for k, v in kw.items():
        setattr(s, k, v)
    return s


def make_template(code: str) -> Language:
    if code == "ru":
        return _ru()
    if code == "en":
        return _en()
    if code == "zh":
        return _zh()
    raise ValueError(f"unknown template: {code}")


def _finish(lg, vowels, consonants, order, script, gram_spec, leipzig_lang,
            prosody=None, phonotactics=None, morphemes=None, morph_procs=None,
            word_form=None, syntax_extra=None, pragmatics=None, words=None,
            paradigms=None, extra=None):
    lg.phonology.vowels = vowels
    lg.phonology.consonants = consonants
    lg.phonology.prosody = prosody or Prosody()
    lg.phonology.phonotactics = phonotactics or Phonotactics()
    lg.morphology.lang_type = LangType(primary=order)
    lg.morphology.parts_of_speech = _pos()
    lg.morphology.gram_categories = _gram_groups(gram_spec)
    lg.morphology.morpheme_types = morphemes or MorphemeTypes()
    lg.morphology.morph_processes = morph_procs or []
    lg.syntax = _apply_syntax(Syntax(basic_order=order, alignment="nominative-accusative"),
                              **(syntax_extra or {}))
    lg.writing = WritingSystem(**script)
    if word_form:
        lg.word_formation.affixes = word_form.get("affixes", [])
        lg.word_formation.compound_rules = word_form.get("compounds", [])
        lg.word_formation.notes = word_form.get("notes", "")
    if pragmatics:
        for k, v in pragmatics.items():
            setattr(lg.pragmatics, k, v)
    lg.words = words or []
    lg.paradigms = paradigms or []
    if extra:
        lg.extra.update(extra)
    cons = [c.symbol for c in consonants if c.symbol]
    vow = [v.symbol for v in vowels if v.symbol]
    if cons and vow:
        lg.extra["leipzig"] = {
            "template": "CVC", "syl_min": 1, "syl_max": 1,
            "cons": " ".join(cons), "vowels": " ".join(vow),
            "lang": leipzig_lang, "roots": _gen_roots(cons, vow),
        }
    return lg


# ────────────────────────────────────────────────────────────────────────────
def _ru():
    vowels = [
        Vowel(symbol="a", height="low", backness="central", grapheme="а"),
        Vowel(symbol="e", height="mid", backness="front", grapheme="е"),
        Vowel(symbol="i", height="high", backness="front", grapheme="и"),
        Vowel(symbol="o", height="mid", backness="back", grapheme="о"),
        Vowel(symbol="u", height="high", backness="back", grapheme="у"),
        Vowel(symbol="ɨ", height="high", backness="central", grapheme="ы"),
    ]
    consonants = [Consonant(symbol=c, place=p, manner=m, voiced=v, grapheme=g) for c, p, m, v, g in [
        ("p","bilabial","stop",False,"п"),("b","bilabial","stop",True,"б"),
        ("t","alveolar","stop",False,"т"),("d","alveolar","stop",True,"д"),
        ("k","velar","stop",False,"к"),("ɡ","velar","stop",True,"г"),
        ("m","bilabial","nasal",True,"м"),("n","alveolar","nasal",True,"н"),
        ("f","labiodental","fricative",False,"ф"),("v","labiodental","fricative",True,"в"),
        ("s","alveolar","fricative",False,"с"),("z","alveolar","fricative",True,"з"),
        ("x","velar","fricative",False,"х"),("r","alveolar","trill",True,"р"),
        ("l","alveolar","lateral",True,"л"),("j","palatal","approximant",True,"й"),
    ]]
    gram = {
        "Падеж": ("case", [
            ("Им.","nom", {"noun":"", "pronoun":"", "adjective":""}),
            ("Род.","gen", {"noun":"-а", "pronoun":"-я", "adjective":"-ого"}),
            ("Дат.","dat", {"noun":"-у", "pronoun":"-е", "adjective":"-ому"}),
            ("Вин.","acc", {"noun":"-у", "pronoun":"-я", "adjective":"-ого"}),
            ("Тв.","ins", {"noun":"-ом", "pronoun":"-ой", "adjective":"-ым"}),
            ("Пр.","prep", {"noun":"-е", "pronoun":"-е", "adjective":"-ом"}),
        ]),
        "Число": ("number", [("Ед.","sg",""),("Мн.","pl","ют")]),
        "Род": ("gender", [("Муж.","m"),("Жен.","f"),("Ср.","n")]),
        "Лицо": ("person", [("1","1","ю"),("2","2","ешь"),("3","3","ет")]),
        "Время": ("tense", [("Наст.","pres",""),("Прош.","past","л"),("Буд.","fut","будет ")]),
        "Вид": ("aspect", [("Соверш.","perf"),("Несоверш.","impf")]),
        "Наклонение": ("mood", [("Изъяв.","ind"),("Повел.","imp")]),
        "Залог": ("voice", [("Действ.","act"),("Страд.","pass")]),
        "Степень сравнения": ("comparison", [("Положит.","pos",""),("Сравнит.","comp","-ее"),("Превосх.","sup","-ейший")]),
    }
    lg = Language(name="Русский (шаблон)", local_language="Русский",
                  description="Флективный язык, кириллица, свободный порядок слов.",
                  version="1.0")
    _finish(lg, vowels, consonants, "SVO",
        dict(script_type="alphabetic", direction="ltr",
             alphabet="а б в г д е ё ж з и й к л м н о п р с т у ф х ц ч ш щ ъ ы ь э ю я",
             has_diacritics=True, diacritics_notes="й, ё; мягкий/твёрдый знак",
             punctuation_notes="как в русском", numeral_system="arabic",
             orthography_notes="фонетико-морфологический принцип"),
        gram, "ru",
        prosody=Prosody(stress_type="dynamic", stress_position="free", tone_count=0,
                        length_phonemic=False, notes="разноместное ударение"),
        phonotactics=Phonotactics(syllable_template="(C)(C)V(C)(C)", max_onset=4, max_coda=2,
                                  vowel_harmony=False, forbidden_clusters=["дт","тд","зж"], notes=""),
        morphemes=MorphemeTypes(has_prefixes=True, has_suffixes=True, has_infixes=False,
                                has_circumfixes=False, has_transfixes=False, has_clitics=True,
                                reduplication="none"),
        morph_procs=[
            MorphProcess(process_type="palatalization", condition="перед йотом/гласными переднего ряда", rule="ск → щ"),
            MorphProcess(process_type="palatalization", condition="перед йотом/гласными переднего ряда", rule="ст → щ"),
            MorphProcess(process_type="palatalization", condition="перед йотом/гласными переднего ряда", rule="д → ж"),
            MorphProcess(process_type="palatalization", condition="перед йотом/гласными переднего ряда", rule="т → ч"),
            MorphProcess(process_type="palatalization", condition="перед йотом/гласными переднего ряда", rule="з → ж"),
            MorphProcess(process_type="palatalization", condition="перед йотом/гласными переднего ряда", rule="с → ш"),
            MorphProcess(process_type="palatalization", condition="перед гласными переднего ряда", rule="к → ч"),
            MorphProcess(process_type="palatalization", condition="перед гласными переднего ряда", rule="г → ж"),
            MorphProcess(process_type="palatalization", condition="перед гласными переднего ряда", rule="х → ш"),
            MorphProcess(process_type="lenition", condition="в безударной позиции", rule="о → а"),
            MorphProcess(process_type="ablaut", condition="под ударением", rule="е → ё"),
        ],
        word_form=dict(
            affixes=[Affix(form="-ость", affix_type="suffix", meaning="абстрактное существительное"),
                     Affix(form="пере-", affix_type="prefix", meaning="повторное действие")],
            compounds=[CompoundRule(pattern="N+N→N", description="словосложение с интерфиксом -о-")],
            notes="богатое словообразование"),
        syntax_extra=dict(head_direction="mixed", adj_position="before", gen_position="after",
                          adposition_type="preposition", question_formation="intonation",
                          negation_type="particle", relative_clause="post-nominal"),
        pragmatics=dict(deixis_personal="3 лица, ты/вы", evidentiality="none", politeness_levels=2,
                        registers=[Register(name="Формальный", description="вы/официально")],
                        discourse_markers=["ну", "вот"]),
        words=leipzig_words("ru") + _pronouns("ru"),
        paradigms=[Paradigm(pos_id="noun", rules=[
            AffixRule(form_name="nom.sg", affix="", affix_type="suffix"),
            AffixRule(form_name="gen.sg", affix="-а", affix_type="suffix")])],
        extra=dict(
            agr=dict(vs=True, vo=False, an=True, dn=True, rc=True),
        ))
    return lg


def _en():
    vowels = [Vowel(symbol=s, height=h, backness=b, grapheme=g) for s, h, b, g in [
        ("i","high","front","i"),("ɪ","high","front","i"),("e","mid","front","e"),
        ("æ","low","front","a"),("ə","mid","central","a"),("ʌ","mid","back","u"),
        ("u","high","back","u"),("ʊ","high","back","u"),("ɔ","mid","back","o"),
        ("ɑ","low","back","a")]]
    consonants = [Consonant(symbol=c, place=p, manner=m, voiced=v, grapheme=g) for c, p, m, v, g in [
        ("p","bilabial","stop",False,"p"),("b","bilabial","stop",True,"b"),
        ("t","alveolar","stop",False,"t"),("d","alveolar","stop",True,"d"),
        ("k","velar","stop",False,"k"),("ɡ","velar","stop",True,"g"),
        ("m","bilabial","nasal",True,"m"),("n","alveolar","nasal",True,"n"),("ŋ","velar","nasal",True,"ng"),
        ("f","labiodental","fricative",False,"f"),("v","labiodental","fricative",True,"v"),
        ("θ","dental","fricative",False,"th"),("ð","dental","fricative",True,"th"),
        ("s","alveolar","fricative",False,"s"),("z","alveolar","fricative",True,"z"),
        ("ʃ","postalveolar","fricative",False,"sh"),("ʒ","postalveolar","fricative",True,"zh"),
        ("h","glottal","fricative",False,"h"),("r","alveolar","trill",True,"r"),
        ("l","alveolar","lateral",True,"l"),("j","palatal","approximant",True,"y"),
        ("w","velar","approximant",True,"w")]]
    gram = {
        "Число": ("number", [("Ед.","sg"),("Мн.","pl")]),
        "Падеж": ("case", [("Общ.","com"),("Притяж.","gen")]),
        "Лицо": ("person", [("1","1"),("2","2"),("3","3")]),
        "Время": ("tense", [("Наст.","pres"),("Прош.","past"),("Буд.","fut")]),
        "Вид": ("aspect", [("Простой","simple"),("Прогрессив","prog"),("Соверш.","perf")]),
        "Наклонение": ("mood", [("Изъяв.","ind"),("Повел.","imp"),("Сослаг.","subj")]),
        "Залог": ("voice", [("Действ.","act"),("Страд.","pass")]),
    }
    lg = Language(name="English (шаблон)", local_language="English",
                  description="Аналитический язык, латиница, SVO.", version="1.0")
    _finish(lg, vowels, consonants, "SVO",
        dict(script_type="alphabetic", direction="ltr",
             alphabet="a b c d e f g h i j k l m n o p q r s t u v w x y z",
             has_diacritics=False, diacritics_notes="", punctuation_notes="западная пунктуация",
             numeral_system="arabic", orthography_notes="историческая орфография"),
        gram, "en",
        prosody=Prosody(stress_type="dynamic", stress_position="free", tone_count=0),
        phonotactics=Phonotactics(syllable_template="(C)(C)(C)V(C)(C)(C)", max_onset=3, max_coda=4,
                                  vowel_harmony=False, forbidden_clusters=["ŋl"]),
        morphemes=MorphemeTypes(has_prefixes=True, has_suffixes=True, has_infixes=False,
                                has_clitics=True, reduplication="none"),
        morph_procs=[MorphProcess(process_type="ablaut", condition="при образовании мн. числа", rule="uː → iː")],
        word_form=dict(
            affixes=[Affix(form="-ness", affix_type="suffix", meaning="абстрактное существительное"),
                     Affix(form="un-", affix_type="prefix", meaning="отрицание")],
            compounds=[CompoundRule(pattern="N+N→N", description="blackbird")],
            notes="словообразование конверсией"),
        syntax_extra=dict(head_direction="head-initial", adj_position="before", gen_position="before",
                          adposition_type="preposition", question_formation="inversion",
                          negation_type="particle", relative_clause="post-nominal"),
        pragmatics=dict(deixis_personal="2 лица", evidentiality="none", politeness_levels=1,
                        registers=[Register(name="Formal", description="polite")],
                        discourse_markers=["well", "so"]),
        words=leipzig_words("en") + _pronouns("en"),
        paradigms=[Paradigm(pos_id="noun", rules=[
            AffixRule(form_name="sg", affix="", affix_type="suffix"),
            AffixRule(form_name="pl", affix="-s", affix_type="suffix")])],
        extra=dict(
            agr=dict(vs=True, vo=False, an=False, dn=True, rc=False),
        ))
    return lg


def _zh():
    vowels = [Vowel(symbol=s, height=h, backness=b, rounded=r, grapheme=g) for s, h, b, r, g in [
        ("i","high","front",False,"i"),("u","high","back",True,"u"),("y","high","front",True,"ü"),
        ("ə","mid","central",False,"e"),("a","low","central",False,"a")]]
    consonants = [Consonant(symbol=c, place=p, manner=m, voiced=v, grapheme=g) for c, p, m, v, g in [
        ("pʰ","bilabial","stop",False,"p"),("p","bilabial","stop",False,"b"),
        ("tʰ","alveolar","stop",False,"t"),("t","alveolar","stop",False,"d"),
        ("kʰ","velar","stop",False,"k"),("k","velar","stop",False,"g"),
        ("m","bilabial","nasal",True,"m"),("n","alveolar","nasal",True,"n"),("ŋ","velar","nasal",True,"ng"),
        ("f","labiodental","fricative",False,"f"),("s","alveolar","fricative",False,"s"),
        ("ʂ","retroflex","fricative",False,"sh"),("ɕ","palatal","fricative",False,"x"),
        ("x","velar","fricative",False,"h"),("l","alveolar","lateral",True,"l"),
        ("ʈʂ","retroflex","stop",False,"zh"),("tɕ","palatal","stop",False,"j")]]
    gram = {
        "Число": ("number", [("Ед.","sg"),("Мн.","pl")]),
        "Вид": ("aspect", [("Соверш.","perf"),("Несоверш.","impf"),("Опыт","exp"),("Дуратив","dur")]),
        "Наклонение": ("mood", [("Индикатив","ind"),("Императив","imp"),("Субъюнктив","subj")]),
        "Залог": ("voice", [("Действ.","act"),("Страд.","pass")]),
    }
    lg = Language(name="Китайский (шаблон)", local_language="中文",
                  description="Изолирующий тоновый язык, логографическое письмо, SVO.",
                  version="1.0")
    _finish(lg, vowels, consonants, "SVO",
        dict(script_type="logographic", direction="ltr", alphabet="", has_diacritics=False,
             diacritics_notes="", punctuation_notes="китайская пунктуация «。」",
             numeral_system="arabic", orthography_notes="иероглиф = морфема/слог"),
        gram, "zh",
        prosody=Prosody(stress_type="tone", stress_position="fixed-initial", tone_count=4,
                        tone_names=["ровный","восходящий","нисх.-восх.","нисходящий"],
                        length_phonemic=False),
        phonotactics=Phonotactics(syllable_template="C(G)V(N)", max_onset=2, max_coda=1,
                                  vowel_harmony=False, forbidden_clusters=[], notes="слог = иероглиф"),
        morphemes=MorphemeTypes(has_prefixes=False, has_suffixes=True, has_infixes=False,
                                has_clitics=True, reduplication="full"),
        morph_procs=[],
        word_form=dict(
            affixes=[Affix(form="-们", affix_type="suffix", meaning="множественное число (люди)")],
            compounds=[CompoundRule(pattern="N+N→N", description="словосложение")],
            notes="сложные слова из морфем"),
        syntax_extra=dict(head_direction="head-final", adj_position="before", gen_position="before",
                          adposition_type="postposition", question_formation="particle",
                          negation_type="particle", relative_clause="pre-nominal"),
        pragmatics=dict(deixis_personal="много местоимений", evidentiality="particle",
                        politeness_levels=3, registers=[Register(name="正式", description="формальный")],
                        discourse_markers=["嗯", "呢"]),
        words=leipzig_words("zh") + _pronouns("zh"),
        paradigms=[],
        extra=dict(
            agr=dict(vs=False, vo=False, an=False, dn=False, rc=False),
        ))
    return lg


TEMPLATES = [
    ("ru", "Русский"),
    ("en", "English"),
    ("zh", "Китайский (中文)"),
]
