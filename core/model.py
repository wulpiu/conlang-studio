"""
Модель данных ConLang Studio.
Каждый раздел чеклиста — отдельный датакласс.
Всё сериализуется в/из dict для JSON.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any


# ── утилита ──────────────────────────────────────────────────────────────────
def _dc(d: dict, cls):
    """Создать датакласс из словаря, игнорируя лишние ключи."""
    known = {k for k in cls.__dataclass_fields__}
    return cls(**{k: v for k, v in d.items() if k in known})


# ═══════════════════════════════════════════════════════════════════════════
# 1. ФОНЕТИКА И ФОНОЛОГИЯ
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Vowel:
    symbol: str = ""          # а, e, i, ...
    height: str = ""          # high / mid / low
    backness: str = ""        # front / central / back
    rounded: bool = False
    nasal: bool = False
    long: bool = False
    grapheme: str = ""        # буква/буквы, которыми записывается звук
    notes: str = ""

@dataclass
class Consonant:
    symbol: str = ""
    place: str = ""           # bilabial / alveolar / velar / ...
    manner: str = ""          # stop / fricative / affricate / nasal / ...
    voiced: bool = True
    aspirated: bool = False
    palatalized: bool = False
    labialized: bool = False
    ejective: bool = False
    grapheme: str = ""        # буква/буквы, которыми записывается звук
    notes: str = ""

@dataclass
class Prosody:
    stress_type: str = ""         # dynamic / pitch / tone / none
    stress_position: str = ""     # fixed-initial / fixed-final / penult / free
    tone_count: int = 0           # 0 = нет тонов
    tone_names: list = field(default_factory=list)   # ["ровный","восходящий",...]
    length_phonemic: bool = False  # долгота как фонема
    notes: str = ""

@dataclass
class Phonotactics:
    syllable_template: str = "CV"   # напр. (C)(C)V(C)(C)
    max_onset: int = 1
    max_coda: int = 1
    vowel_harmony: bool = False
    harmony_type: str = ""          # vowel / consonant
    forbidden_clusters: list = field(default_factory=list)
    notes: str = ""

@dataclass
class PhonemeRule:
    """Правило транскрипции: символы → IPA/произношение."""
    chars: str = ""
    pronun: str = ""
    priority: int = 0

@dataclass
class Phonology:
    vowels: list[Vowel] = field(default_factory=list)
    consonants: list[Consonant] = field(default_factory=list)
    prosody: Prosody = field(default_factory=Prosody)
    phonotactics: Phonotactics = field(default_factory=Phonotactics)
    phoneme_rules: list[PhonemeRule] = field(default_factory=list)
    tone_graphemes: dict = field(default_factory=dict)   # название тона → знак/буква

    def generate_pronunciation(self, word: str) -> str:
        result = word
        for r in sorted(self.phoneme_rules, key=lambda x: -x.priority):
            result = result.replace(r.chars, r.pronun)
        return result


# ═══════════════════════════════════════════════════════════════════════════
# 2. МОРФОЛОГИЯ
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class LangType:
    primary: str = ""    # analytic / agglutinative / fusional / polysynthetic / isolating
    notes: str = ""

@dataclass
class MorphemeTypes:
    has_prefixes: bool = False
    has_suffixes: bool = False
    has_infixes: bool = False
    has_circumfixes: bool = False
    has_transfixes: bool = False
    has_clitics: bool = False
    reduplication: str = ""   # none / full / partial
    notes: str = ""

@dataclass
class MorphProcess:
    """Одно фонологическое правило вида «если [условие], то [правило]». """
    process_type: str = ""  # palatalization / lenition / assimilation / ... (см. список типов)
    condition: str = ""     # условие: «перед i, e», «в безударной позиции», «в конце слова»
    rule: str = ""          # правило: «k → tʃ», «p → b», «о → а»

@dataclass
class GramCategory:
    """Одно значение грамматической категории, напр. падеж 'Именительный'.
    suffix — общая морфема (fallback). suffixes — морфемы по частям речи (pos_id → морфема)."""
    name: str = ""
    abbr: str = ""    # им., вин., NOM, ACC ...
    suffix: str = ""  # общая морфема, напр. -а, -ы, -л (пусто = нулевое окончание)
    suffixes: dict[str, str] = field(default_factory=dict)  # pos_id → морфема
    notes: str = ""

@dataclass
class GramCategoryGroup:
    """Группа: например 'Падеж' содержит список GramCategory."""
    name: str = ""          # Падеж / Case
    cat_type: str = ""      # case / gender / number / tense / aspect / mood / voice / ...
    values: list[GramCategory] = field(default_factory=list)
    notes: str = ""
@dataclass
class PartOfSpeech:
    id: str = ""
    name_ru: str = ""
    name_en: str = ""
    pos_class: str = ""    # content / function
    notes: str = ""
    applicable_cats: list[str] = field(default_factory=list)

    def display(self, lang: str) -> str:
        return self.name_ru if lang == "ru" else self.name_en

# ═══════════════════════════════════════════════════════════════════════════
# Типы аффиксов и движок их применения
# Классификация по позиции и способу (см. статью «Аффикс» в Википедии).
# ═══════════════════════════════════════════════════════════════════════════

AFFIX_TYPES = [
    "prefix",      # приставка — перед корнем
    "suffix",      # суффикс — после корня
    "postfix",     # постфикс — после корня/окончания
    "infix",       # инфикс — внутри корня
    "interfix",    # интерфикс — соединительный элемент (сложные слова)
    "circumfix",   # циркумфикс (конфикс) — обрамляет корень с двух сторон
    "duplifix",    # дуплификс — редупликация (удвоение) части корня
    "transfix",    # трансфикс — прерывистый аффикс внутри прерывистого корня
    "simulfix",    # симульфикс — замена сегмента корня (mouse→mice)
    "disfix",      # дисфикс — выпадение сегмента корня
    "suprafix",    # супрафикс — суперсегментный (ударение/тон)
]

# Подсказки к каждому типу (что вводить в поле «Аффикс»)
AFFIX_HINTS = {
    "prefix":    "Приставка: просто буквы, напр. про- или pro",
    "suffix":    "Суффикс: просто буквы, напр. -а или -ta",
    "postfix":   "Постфикс: буквы после корня, напр. -ся",
    "infix":     "Инфикс: буквы + позиция вставки (колонка «Позиция»), напр. -um- после 1 буквы",
    "interfix":  "Интерфикс: соединительная гласная/морфема, напр. -о- (связывает корни)",
    "circumfix": "Циркумфикс: часть1...часть2, напр. ge...t → ge-корень-t",
    "duplifix":  "Дуплификс (редупликация): full | first:N | last:N, напр. first:1",
    "transfix":  "Трансфикс: чередование длины корня и букв, напр. 1-а-1-а-1 (корень ktb → katab)",
    "simulfix":  "Симульфикс (чередование): старое>новое, напр. a>e (man→men)",
    "disfix":    "Дисфикс (усечение): first:N | last:N | N:M, напр. last:1",
    "suprafix":  "Супрафикс: индекс гласной под ударение, напр. 1",
}


def apply_affix(root: str, affix: str, affix_type: str, infix_pos: int = 1) -> str:
    """Применяет аффикс заданного типа к корню (слову)."""
    if not root:
        return root
    a = (affix or "").strip()

    if affix_type == "prefix":
        return a + root
    if affix_type in ("suffix", "postfix"):
        return root + a
    if affix_type == "infix":
        pos = max(0, min(int(infix_pos), len(root)))
        return root[:pos] + a + root[pos:]
    if affix_type == "interfix":
        # в контексте одного корня присоединяется в конец (связка со следующей морфемой)
        return root + a
    if affix_type == "circumfix":
        if "..." in a:
            pre, post = a.split("...", 1)
            return pre + root + post
        # без разделителя — всё идёт перед корнем
        return a + root
    if affix_type == "duplifix":
        return _apply_duplifix(root, a)
    if affix_type == "transfix":
        return _apply_transfix(root, a)
    if affix_type == "simulfix":
        return _apply_simulfix(root, a)
    if affix_type == "disfix":
        return _apply_disfix(root, a)
    if affix_type == "suprafix":
        return _apply_suprafix(root, a)
    # неизвестный тип — не меняем корень
    return root


def _apply_duplifix(root: str, spec: str) -> str:
    spec = spec.strip().lower()
    if not spec or spec == "full":
        return root + root
    if spec.startswith("first:"):
        n = _to_int(spec.split(":", 1)[1], 1)
        return root + root[:n]
    if spec.startswith("last:"):
        n = _to_int(spec.split(":", 1)[1], 1)
        return root + root[-n:]
    # произвольный срез N:M
    if ":" in spec:
        left, right = spec.split(":", 1)
        lo = _to_int(left, 0)
        hi = _to_int(right, len(root)) if right != "" else len(root)
        return root + root[lo:hi]
    return root + root


def _apply_transfix(root: str, spec: str) -> str:
    """Трансфикс: чередование «длина_корня-буквы-длина_корня-буквы-...».

    Пример: для корня ktb и огласовки a-a указываем «1-а-1-а-1»
    (корень разбивается на k|t|b, между ними вставляются «а»).
    """
    tokens = [t.strip() for t in spec.split("-") if t.strip() != ""]
    if not tokens:
        return root
    out = []
    pos = 0
    expect_root = True
    for tok in tokens:
        if expect_root:
            n = _to_int(tok, 0)
            out.append(root[pos:pos + n])
            pos += n
            expect_root = False
        else:
            out.append(tok)
            expect_root = True
    out.append(root[pos:])
    return "".join(out)


def _apply_simulfix(root: str, spec: str) -> str:
    """Симульфикс: замена «старое>новое» во всех вхождениях."""
    for sep in (">", "→", "/"):
        if sep in spec:
            old, new = spec.split(sep, 1)
            return root.replace(old, new)
    return root


def _apply_disfix(root: str, spec: str) -> str:
    spec = spec.strip().lower()
    if spec.startswith("first:"):
        n = _to_int(spec.split(":", 1)[1], 0)
        return root[n:]
    if spec.startswith("last:"):
        n = _to_int(spec.split(":", 1)[1], 0)
        return root[:-n] if n else root
    if ":" in spec:
        left, right = spec.split(":", 1)
        lo = _to_int(left, 0)
        hi = _to_int(right, len(root)) if right != "" else len(root)
        return root[:lo] + root[hi:]
    # просто число = удалить N последних букв
    n = _to_int(spec, 0)
    return root[:-n] if n else root


def _apply_suprafix(root: str, spec: str) -> str:
    """Супрафикс: ставит знак ударения (комбинируемый акут) на гласную по индексу."""
    idx = _to_int(spec.strip(), 0)
    vowels = [i for i, ch in enumerate(root) if ch.lower() in "aeiouyаеёиоуыэюя"]
    if not vowels:
        return root
    idx = max(0, min(idx, len(vowels) - 1))
    pos = vowels[idx]
    return root[:pos + 1] + "\u0301" + root[pos + 1:]


def _to_int(s: str, default: int) -> int:
    try:
        return int(str(s).strip())
    except (TypeError, ValueError):
        return default


@dataclass
class AffixRule:
    """Одна форма парадигмы: название формы + аффикс."""
    form_name: str = ""       # напр. "Наст.вр. 1л.ед.ч."
    affix: str = ""           # напр. "-у" или "про-"
    affix_type: str = "suffix"  # тип аффикса (см. AFFIX_TYPES)
    infix_pos: int = 1        # позиция инфикса (после N-го символа)
    gram_tags: str = ""       # теги через запятую: "pres,1sg"
    example: str = ""         # пример готовой формы

    def apply(self, root: str) -> str:
        """Применяет аффикс к корню."""
        return apply_affix(root, self.affix, self.affix_type, self.infix_pos)

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d): return _dc(d, cls)


@dataclass
class Paradigm:
    """Парадигма для одной части речи."""
    pos_id: str = ""
    rules: list[AffixRule] = field(default_factory=list)

    def to_dict(self):
        return {"pos_id": self.pos_id,
                "rules": [r.to_dict() for r in self.rules]}

    @classmethod
    def from_dict(cls, d):
        p = cls(pos_id=d.get("pos_id",""))
        p.rules = [AffixRule.from_dict(r) for r in d.get("rules",[])]
        return p

@dataclass
class Morphology:
    lang_type: LangType = field(default_factory=LangType)
    morpheme_types: MorphemeTypes = field(default_factory=MorphemeTypes)
    morph_processes: list[MorphProcess] = field(default_factory=list)
    parts_of_speech: list[PartOfSpeech] = field(default_factory=list)
    gram_categories: list[GramCategoryGroup] = field(default_factory=list)

    def pos_by_id(self, pos_id: str) -> PartOfSpeech | None:
        return next((p for p in self.parts_of_speech if p.id == pos_id), None)

    def cats_for_type(self, cat_type: str) -> list[GramCategoryGroup]:
        return [c for c in self.gram_categories if c.cat_type == cat_type]


# ═══════════════════════════════════════════════════════════════════════════
# 3. ЛЕКСИКОН
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Word:
    conword: str = ""
    localword: str = ""
    pos_id: str = ""
    definition: str = ""
    pronunciation: str = ""
    override_pronun: bool = False
    gram_values: dict[str, str] = field(default_factory=dict)  # cat_name → value_name
    gender: str = ""       # m / f / n / "" (род существительного)
    animacy: str = ""      # anim / inanim / "" (одушевлённость)
    etymology: str = ""
    notes: str = ""


# ═══════════════════════════════════════════════════════════════════════════
# 4. СЛОВООБРАЗОВАНИЕ
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Affix:
    form: str = ""
    affix_type: str = ""   # prefix / suffix / infix / circumfix
    meaning: str = ""
    applies_to: str = ""   # pos_id или "all"
    notes: str = ""

@dataclass
class CompoundRule:
    pattern: str = ""      # напр. N+N→N
    description: str = ""
    example: str = ""

@dataclass
class WordFormation:
    affixes: list[Affix] = field(default_factory=list)
    compound_rules: list[CompoundRule] = field(default_factory=list)
    conversion_notes: str = ""
    abbreviation_notes: str = ""
    notes: str = ""


# ═══════════════════════════════════════════════════════════════════════════
# 5. СИНТАКСИС
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Syntax:
    basic_order: str = ""        # SOV / SVO / VSO / VOS / OVS / OSV / free
    alignment: str = ""          # nominative-accusative / ergative-absolutive / active-stative / split
    split_ergativity: str = ""   # описание сплит-эргативности если есть
    head_direction: str = ""     # head-initial / head-final / mixed
    adj_position: str = ""       # before / after
    gen_position: str = ""       # before / after
    adposition_type: str = ""    # preposition / postposition / both
    question_formation: str = "" # particle / intonation / inversion / mixed
    negation_type: str = ""      # particle / morpheme / double-negation
    relative_clause: str = ""    # pre-nominal / post-nominal / nominalization
    agreement_notes: str = ""
    notes: str = ""


# ═══════════════════════════════════════════════════════════════════════════
# 6. ПРАГМАТИКА И ДИСКУРС
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Register:
    name: str = ""
    description: str = ""

@dataclass
class Pragmatics:
    deixis_spatial: str = ""    # описание: сколько степеней, какие
    deixis_temporal: str = ""
    deixis_personal: str = ""
    topic_marking: str = ""     # как маркируется тема
    focus_marking: str = ""     # как маркируется рема/фокус
    evidentiality: str = ""     # none / in-verb / particle / ...
    politeness_levels: int = 0
    registers: list[Register] = field(default_factory=list)
    discourse_markers: list[str] = field(default_factory=list)
    notes: str = ""


# ═══════════════════════════════════════════════════════════════════════════
# 7. ПИСЬМЕННОСТЬ
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class WritingSystem:
    script_type: str = ""     # alphabetic / syllabic / consonantal / logographic / mixed
    direction: str = ""       # ltr / rtl / ttb / boustrophedon
    alphabet: str = ""        # символы через пробел в нужном порядке
    has_diacritics: bool = False
    diacritics_notes: str = ""
    punctuation_notes: str = ""
    numeral_system: str = ""  # arabic / roman / custom
    orthography_notes: str = ""


# ═══════════════════════════════════════════════════════════════════════════
# 8. КОРНЕВОЙ ОБЪЕКТ
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Language:
    # Мета
    name: str = "Новый язык"
    local_language: str = "Русский"
    author: str = ""
    description: str = ""
    version: str = "1.0"

    # Разделы
    phonology: Phonology = field(default_factory=Phonology)
    morphology: Morphology = field(default_factory=Morphology)
    words: list[Word] = field(default_factory=list)
    word_formation: WordFormation = field(default_factory=WordFormation)
    syntax: Syntax = field(default_factory=Syntax)
    pragmatics: Pragmatics = field(default_factory=Pragmatics)
    writing: WritingSystem = field(default_factory=WritingSystem)

    # Настройки лексикона
    word_unique: bool = True
    pos_mandatory: bool = True
    def_mandatory: bool = False
    extra: dict = field(default_factory=dict)
    paradigms: list[Paradigm] = field(default_factory=list)

    # ── сериализация ─────────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> Language:
        lang = cls(
            name=d.get("name", "Новый язык"),
            local_language=d.get("local_language", "Русский"),
            author=d.get("author", ""),
            description=d.get("description", ""),
            version=d.get("version", "1.0"),
            word_unique=d.get("word_unique", True),
            pos_mandatory=d.get("pos_mandatory", True),
            def_mandatory=d.get("def_mandatory", False),
        )
        lang.extra = d.get("extra", {})
        lang.paradigms = [Paradigm.from_dict(p) for p in d.get("paradigms", [])]

        # Фонология
        ph = d.get("phonology", {})
        lang.phonology = Phonology(
            vowels=[_dc(v, Vowel) for v in ph.get("vowels", [])],
            consonants=[_dc(c, Consonant) for c in ph.get("consonants", [])],
            prosody=_dc(ph.get("prosody", {}), Prosody),
            phonotactics=_dc(ph.get("phonotactics", {}), Phonotactics),
            phoneme_rules=[_dc(r, PhonemeRule) for r in ph.get("phoneme_rules", [])],
            tone_graphemes=ph.get("tone_graphemes", {}),
        )

        # Морфология
        mo = d.get("morphology", {})
        morph = Morphology(
            lang_type=_dc(mo.get("lang_type", {}), LangType),
            morpheme_types=_dc(mo.get("morpheme_types", {}), MorphemeTypes),
            morph_processes=[_dc(p, MorphProcess) for p in mo.get("morph_processes", [])],
        )
        for p in mo.get("parts_of_speech", []):
            morph.parts_of_speech.append(_dc(p, PartOfSpeech))
        for g in mo.get("gram_categories", []):
            grp = _dc(g, GramCategoryGroup)
            grp.values = [_dc(v, GramCategory) for v in g.get("values", [])]
            morph.gram_categories.append(grp)
        lang.morphology = morph

        # Слова
        lang.words = [_dc(w, Word) for w in d.get("words", [])]

        # Словообразование
        wf = d.get("word_formation", {})
        lang.word_formation = WordFormation(
            affixes=[_dc(a, Affix) for a in wf.get("affixes", [])],
            compound_rules=[_dc(r, CompoundRule) for r in wf.get("compound_rules", [])],
            conversion_notes=wf.get("conversion_notes", ""),
            abbreviation_notes=wf.get("abbreviation_notes", ""),
            notes=wf.get("notes", ""),
        )

        # Синтаксис
        lang.syntax = _dc(d.get("syntax", {}), Syntax)

        # Прагматика
        pr = d.get("pragmatics", {})
        prag = _dc(pr, Pragmatics)
        prag.registers = [_dc(r, Register) for r in pr.get("registers", [])]
        prag.discourse_markers = pr.get("discourse_markers", [])
        lang.pragmatics = prag

        # Письменность
        lang.writing = _dc(d.get("writing", {}), WritingSystem)

        return lang
