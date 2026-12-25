"""
Наглядная фонология — интерактивная IPA-таблица.

Сетка согласных (место × способ) и трапеция гласных. У каждого звука —
поле для буквы (графемы) и кнопка воспроизведения звука МФА.
Введённые буквы синхронизируются с разделами «Гласные»/«Согласные»
(phonology.vowels / phonology.consonants) и обратно.
"""
from __future__ import annotations
import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QGroupBox,
)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtMultimedia import QSoundEffect

from core.base_section import BaseSection
from core.i18n import tr
from core.model import Vowel, Consonant

# ── согласные (лёгочные) ───────────────────────────────────────────────────
_PLACES = [
    ("bilabial", "билаб."), ("labiodental", "губно-зуб."), ("dental", "зубн."),
    ("alveolar", "альвеол."), ("postalveolar", "постальв."), ("retroflex", "ретрофл."),
    ("palatal", "палат."), ("velar", "веляр."), ("uvular", "увуляр."), ("glottal", "глотт."),
]
_MANNERS = [
    ("stop", "Взрывные"), ("nasal", "Носовые"), ("trill", "Дрожащие/одноударные"),
    ("fricative", "Фрикативные"), ("lateral", "Бок. фрикативные"),
    ("approximant", "Аппроксиманты"), ("lateral-approx", "Бок. аппроксиманты"),
]

# (manner_value, [ [символы] × мест ]) — индексы соответствуют _PLACES/_MANNERS
_PULMONIC = [
    ("stop",       [["p","b"],[],[],["t","d"],[],["ʈ","ɖ"],["c","ɟ"],["k","ɡ"],["q","ɢ"],["ʔ"]]),
    ("nasal",      [["m"],["ɱ"],[],["n"],[],["ɳ"],["ɲ"],["ŋ"],["ɴ"],[]]),
    ("trill",      [["ʙ"],["ⱱ"],[],["r","ɾ"],[],["ɽ"],[],[],["ʀ"],[]]),
    ("fricative",  [["ɸ","β"],["f","v"],["θ","ð"],["s","z"],["ʃ","ʒ"],["ʂ","ʐ"],["ç","ʝ"],["x","ɣ"],["χ","ʁ"],["h","ɦ"]]),
    ("lateral",    [[],[],[],["ɬ","ɮ"],[],[],[],[],[],[]]),
    ("approximant",[[],["ʋ"],[],["ɹ"],[],["ɻ"],["j"],["ɰ"],[],[]]),
    ("lateral-approx",[[],[],[],["l"],[],["ɭ"],["ʎ"],["ʟ"],[],[]]),
]

# не-лёгочные: (symbol, place, manner, voiced)
_NONPULMONIC = [
    ("Щелчки", [("ʘ","bilabial","click",False),("ǀ","dental","click",False),
                ("ǃ","alveolar","click",False),("ǂ","palatal","click",False),
                ("ǁ","lateral","click",False)]),
    ("Имплозивы", [("ɓ","bilabial","stop",True),("ɗ","alveolar","stop",True),
                   ("ʄ","palatal","stop",True),("ɠ","velar","stop",True),
                   ("ʛ","uvular","stop",True)]),
    ("Эйективы", [("pʼ","bilabial","stop",False),("tʼ","alveolar","stop",False),
                  ("kʼ","velar","stop",False),("sʼ","alveolar","fricative",False)]),
]

# ── гласные ────────────────────────────────────────────────────────────────
_V_HEIGHTS = [("high", "Верхние"), ("mid", "Средние"), ("low", "Нижние")]
_V_BACK = [("front", "передние"), ("central", "центральные"), ("back", "задние")]
# (height_value, [ [символы] × (front, central, back) ])
_VOWELS = [
    ("high", [["i","y"],["ɨ","ʉ"],["ɯ","u"]]),
    ("high", [["ɪ","ʏ"],[],["ʊ"]]),
    ("mid",  [["e","ø"],["ɘ","ɵ"],["ɤ","o"]]),
    ("mid",  [[],["ə"],[]]),
    ("mid",  [["ɛ","œ"],["ɜ","ɞ"],["ʌ","ɔ"]]),
    ("low",  [["æ"],["ɐ"],[]]),
    ("low",  [["a","ɶ"],[],["ɑ","ɒ"]]),
]
_ROUNDED = {"y","ʏ","ø","œ","ɶ","ʉ","ɵ","ɞ","u","ʊ","o","ɔ","ɒ"}

_TONES = [
    ("Ровный высокий", "˥"),
    ("Ровный средний", "˧"),
    ("Ровный низкий",  "˩"),
    ("Восходящий",     "˧˥"),
    ("Нисходящий",     "˥˩"),
]

_AUDIO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "assets", "ipa")
_sound_cache: dict[str, QSoundEffect] = {}


def play_ipa(symbol: str) -> bool:
    """Воспроизводит звук МФА из assets/ipa/{symbol}.wav (если файл встроен)."""
    if symbol not in _sound_cache:
        path = os.path.join(_AUDIO_DIR, symbol.replace("/", "_") + ".wav")
        if not os.path.exists(path):
            return False
        eff = QSoundEffect()
        eff.setSource(QUrl.fromLocalFile(path))
        _sound_cache[symbol] = eff
    _sound_cache[symbol].play()
    return True


def _detect_script_type(phonology) -> str:
    """Алфавит / слоговое / логографическое по соответствию звук↔буква."""
    letters: dict[str, list] = {}
    vowel_syms = {v.symbol for v in phonology.vowels}
    cons_syms = {c.symbol for c in phonology.consonants}
    for obj in list(phonology.vowels) + list(phonology.consonants):
        letter = (obj.grapheme or "").strip()
        if not letter:
            continue
        letters.setdefault(letter, []).append(obj.symbol)
    if not letters:
        return ""
    if all(len(syms) == 1 for syms in letters.values()):
        return "alphabetic"
    for syms in letters.values():
        if any(s in vowel_syms for s in syms) and any(s in cons_syms for s in syms):
            return "syllabic"
    return "logographic"


class _SoundCell(QWidget):
    """Одна ячейка: символ IPA + поле буквы + кнопка ▶."""

    def __init__(self, symbol: str, kind: str, features: dict, storage, on_change):
        super().__init__()
        self._symbol = symbol
        self._kind = kind
        self._features = features
        self._s = storage
        self._on_change = on_change

        lay = QHBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(2)

        lbl = QLabel(symbol)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setFixedWidth(26)
        lay.addWidget(lbl)

        self._edit = QLineEdit()
        self._edit.setFixedWidth(30)
        self._edit.setMaxLength(4)
        self._edit.setPlaceholderText("•")
        self._edit.setText(self._current_grapheme())
        self._edit.textChanged.connect(self._write)
        lay.addWidget(self._edit)

        self._btn = QPushButton("▶")
        self._btn.setFixedSize(24, 22)
        has_audio = os.path.exists(
            os.path.join(_AUDIO_DIR, symbol.replace("/", "_") + ".wav"))
        self._btn.setToolTip(tr("ipa_play") if has_audio else tr("ipa_no_audio"))
        self._btn.setEnabled(has_audio)
        self._btn.clicked.connect(lambda: play_ipa(self._symbol))
        lay.addWidget(self._btn)

    def _current_grapheme(self) -> str:
        lst = self._s.lang.phonology.vowels if self._kind == "vowel" else self._s.lang.phonology.consonants
        obj = next((x for x in lst if x.symbol == self._symbol), None)
        return obj.grapheme if obj else ""

    def _write(self, text: str):
        text = text.strip()
        ph = self._s.lang.phonology
        lst = ph.vowels if self._kind == "vowel" else ph.consonants
        obj = next((x for x in lst if x.symbol == self._symbol), None)
        if not text:
            if obj is not None:
                lst.remove(obj)
        else:
            if obj is None:
                obj = (Vowel(symbol=self._symbol, **self._features)
                       if self._kind == "vowel"
                       else Consonant(symbol=self._symbol, **self._features))
                obj.grapheme = text
                lst.append(obj)
            else:
                obj.grapheme = text
        self._s.mark_dirty()
        if self._on_change:
            self._on_change()


class IpaChartSection(BaseSection):

    def build_ui(self):
        self._cells: list[_SoundCell] = []
        self._tone_edits: dict[str, QLineEdit] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(10)

        lay.addWidget(self._build_cons_group())
        lay.addWidget(self._build_nonpulmonic_group())
        lay.addWidget(self._build_vowel_group())
        lay.addWidget(self._build_tone_group())
        lay.addStretch()
        scroll.setWidget(inner)
        root.addWidget(scroll, 1)

        footer = QHBoxLayout()
        footer.addWidget(QLabel(tr("ipa_script_type")))
        self._script_lbl = QLabel()
        self._script_lbl.setStyleSheet("font-weight:bold;")
        footer.addWidget(self._script_lbl)
        footer.addStretch()
        root.addLayout(footer)

    # ── построение ────────────────────────────────────────────────────────
    def _cell_widget(self, symbols, kind, features):
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(1, 1, 1, 1)
        lay.setSpacing(1)
        for sym in symbols:
            cell = _SoundCell(sym, kind, features, self._s, self._update_script)
            self._cells.append(cell)
            lay.addWidget(cell)
        return w

    def _build_cons_group(self):
        grp = QGroupBox(tr("ipa_consonants"))
        g = QGridLayout(grp)
        g.setSpacing(2)
        for j, (_, lbl) in enumerate(_PLACES):
            l = QLabel(lbl)
            l.setStyleSheet("font-size:9px; color:gray;")
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            g.addWidget(l, 0, j + 1)
        for i, (manner, cells) in enumerate(_PULMONIC):
            ml = QLabel(dict(_MANNERS)[manner])
            ml.setStyleSheet("font-size:10px;")
            g.addWidget(ml, i + 1, 0)
            for j, syms in enumerate(cells):
                if syms:
                    feats = {"place": _PLACES[j][0], "manner": manner,
                             "voiced": syms[0] not in {"p","t","ʈ","c","k","q","ʔ",
                                                       "ɸ","f","θ","s","ʃ","ʂ","ç","x","χ","h","ɬ"}}
                    g.addWidget(self._cell_widget(syms, "consonant", feats), i + 1, j + 1)
        return grp

    def _build_nonpulmonic_group(self):
        grp = QGroupBox(tr("ipa_nonpulmonic"))
        g = QVBoxLayout(grp)
        g.setSpacing(4)
        for name, entries in _NONPULMONIC:
            row = QHBoxLayout()
            lbl = QLabel(name)
            lbl.setStyleSheet("font-size:10px;")
            lbl.setFixedWidth(90)
            row.addWidget(lbl)
            for (sym, place, manner, voiced) in entries:
                cell = _SoundCell(sym, "consonant",
                                  {"place": place, "manner": manner, "voiced": voiced},
                                  self._s, self._update_script)
                self._cells.append(cell)
                row.addWidget(cell)
            row.addStretch()
            g.addLayout(row)
        return grp

    def _build_vowel_group(self):
        grp = QGroupBox(tr("ipa_vowels"))
        g = QGridLayout(grp)
        g.setSpacing(2)
        for j, (_, lbl) in enumerate(_V_BACK):
            l = QLabel(lbl)
            l.setStyleSheet("font-size:9px; color:gray;")
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            g.addWidget(l, 0, j + 1)
        for i, (height, cells) in enumerate(_VOWELS):
            hl = QLabel(dict(_V_HEIGHTS)[height])
            hl.setStyleSheet("font-size:10px;")
            g.addWidget(hl, i + 1, 0)
            for j, syms in enumerate(cells):
                if syms:
                    feats = {"height": height, "backness": _V_BACK[j][0],
                             "rounded": syms[0] in _ROUNDED}
                    g.addWidget(self._cell_widget(syms, "vowel", feats), i + 1, j + 1)
        return grp

    def _build_tone_group(self):
        grp = QGroupBox(tr("ipa_tones"))
        g = QVBoxLayout(grp)
        g.setSpacing(3)
        for name, contour in _TONES:
            row = QHBoxLayout()
            lbl = QLabel(f"{name}  {contour}")
            lbl.setFixedWidth(150)
            row.addWidget(lbl)
            edit = QLineEdit()
            edit.setFixedWidth(60)
            edit.setMaxLength(8)
            edit.setText(self._s.lang.phonology.tone_graphemes.get(name, ""))
            edit.textChanged.connect(lambda t, n=name: self._tone_write(n, t))
            self._tone_edits[name] = edit
            row.addWidget(edit)
            row.addStretch()
            g.addLayout(row)
        return grp

    def _tone_write(self, name, text):
        self._s.lang.phonology.tone_graphemes[name] = text.strip()
        self._s.mark_dirty()

    def _update_script(self):
        t = _detect_script_type(self._s.lang.phonology)
        labels = {"alphabetic": tr("ipa_script_alpha"), "syllabic": tr("ipa_script_syll"),
                  "logographic": tr("ipa_script_logo"), "": tr("ipa_script_none")}
        self._script_lbl.setText(labels.get(t, t))
        if t:
            self._s.lang.writing.script_type = t

    # ── BaseSection API ──────────────────────────────────────────────────
    def load(self):
        for c in self._cells:
            c._edit.blockSignals(True)
            c._edit.setText(c._current_grapheme())
            c._edit.blockSignals(False)
        for name, edit in self._tone_edits.items():
            edit.blockSignals(True)
            edit.setText(self._s.lang.phonology.tone_graphemes.get(name, ""))
            edit.blockSignals(False)
        self._update_script()

    def save(self):
        pass  # изменения пишутся сразу в модель

    def retranslate(self):
        self._update_script()
