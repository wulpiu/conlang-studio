"""
Генератор корней по списку Лейпциг-Джакарты (100 базовых слов).
Пользователь задаёт шаблон слога (CVC, CV, (C)V(C)...), диапазон слогов,
инвентарь согласных и гласных — получает готовую таблицу корней.
"""
import random
import re
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QFormLayout, QSplitter,
    QWidget, QLabel, QLineEdit, QSpinBox, QCheckBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QApplication,
)
from PyQt6.QtCore import Qt
from core.base_section import BaseSection
from core.model import Word
from core.i18n import tr, get_lang


# ── Список Лейпциг-Джакарты (100 слов) ───────────────────────────────────
LJ_LIST = [
    ("1",  "рука",        "hand"),
    ("2",  "левый",       "left"),
    ("3",  "правый",      "right"),
    ("4",  "нога",        "foot/leg"),
    ("5",  "колено",      "knee"),
    ("6",  "идти пешком", "walk"),
    ("7",  "дорога",      "road"),
    ("8",  "прийти",      "come"),
    ("9",  "лежать",      "lie"),
    ("10", "сидеть",      "sit"),
    ("11", "стоять",      "stand"),
    ("12", "человек",     "person"),
    ("13", "мужчина",     "man"),
    ("14", "женщина",     "woman"),
    ("15", "ребёнок",     "child"),
    ("16", "муж",         "husband"),
    ("17", "жена",        "wife"),
    ("18", "мать",        "mother"),
    ("19", "отец",        "father"),
    ("20", "дом",         "house"),
    ("21", "живот",       "belly"),
    ("22", "шея",         "neck"),
    ("23", "грудь",       "breast"),
    ("24", "сердце",      "heart"),
    ("25", "печень",      "liver"),
    ("26", "пить",        "drink"),
    ("27", "есть",        "eat"),
    ("28", "кусать",      "bite"),
    ("29", "видеть",      "see"),
    ("30", "слышать",     "hear"),
    ("31", "знать",       "know"),
    ("32", "спать",       "sleep"),
    ("33", "умирать",     "die"),
    ("34", "убивать",     "kill"),
    ("35", "плавать",     "swim"),
    ("36", "летать",      "fly"),
    ("37", "идти",        "walk/go"),
    ("38", "приходить",   "come"),
    ("39", "лежать",      "lie down"),
    ("40", "солнце",      "sun"),
    ("41", "луна",        "moon"),
    ("42", "звезда",      "star"),
    ("43", "вода",        "water"),
    ("44", "дождь",       "rain"),
    ("45", "камень",      "stone"),
    ("46", "песок",       "sand"),
    ("47", "земля",       "earth"),
    ("48", "облако",      "cloud"),
    ("49", "дым",         "smoke"),
    ("50", "огонь",       "fire"),
    ("51", "пепел",       "ash"),
    ("52", "гореть",      "burn"),
    ("53", "дорога",      "path"),
    ("54", "гора",        "mountain"),
    ("55", "красный",     "red"),
    ("56", "зелёный",     "green"),
    ("57", "жёлтый",      "yellow"),
    ("58", "белый",       "white"),
    ("59", "чёрный",      "black"),
    ("60", "ночь",        "night"),
    ("61", "горячий",     "hot"),
    ("62", "холодный",    "cold"),
    ("63", "полный",      "full"),
    ("64", "новый",       "new"),
    ("65", "хороший",     "good"),
    ("66", "круглый",     "round"),
    ("67", "сухой",       "dry"),
    ("68", "имя",         "name"),
    ("69", "говорить",    "say"),
    ("70", "петь",        "sing"),
    ("71", "играть",      "play"),
    ("72", "плавать",     "float"),
    ("73", "течь",        "flow"),
    ("74", "замерзать",   "freeze"),
    ("75", "набухать",    "swell"),
    ("76", "солнце",      "sun (2)"),
    ("77", "дерево",      "tree"),
    ("78", "палка",       "stick"),
    ("79", "фрукт",       "fruit"),
    ("80", "семя",        "seed"),
    ("81", "лист",        "leaf"),
    ("82", "корень",      "root"),
    ("83", "кора",        "bark"),
    ("84", "цветок",      "flower"),
    ("85", "трава",       "grass"),
    ("86", "верёвка",     "rope"),
    ("87", "кожа",        "skin"),
    ("88", "мясо",        "meat"),
    ("89", "кровь",       "blood"),
    ("90", "кость",       "bone"),
    ("91", "жир",         "fat"),
    ("92", "яйцо",        "egg"),
    ("93", "рог",         "horn"),
    ("94", "хвост",       "tail"),
    ("95", "перо",        "feather"),
    ("96", "волос",       "hair"),
    ("97", "голова",      "head"),
    ("98", "ухо",         "ear"),
    ("99", "глаз",        "eye"),
    ("100","нос",         "nose"),
]

# Китайские глоссы (в порядке номеров 1..100)
_LJ_ZH_LIST = ["手","左","右","脚","膝","走路","路","来","躺","坐","站","人","男人",
    "女人","孩子","丈夫","妻子","母亲","父亲","房子","肚子","脖子","胸","心","肝",
    "喝","吃","咬","看","听","知道","睡","死","杀","游泳","飞","走","来","躺下",
    "太阳","月亮","星星","水","雨","石头","沙子","土","云","烟","火","灰","烧",
    "小路","山","红","绿","黄","白","黑","夜","热","冷","满","新","好","圆","干",
    "名字","说","唱","玩","浮","流","结冰","肿","太阳","树","棍子","水果","种子",
    "叶子","根","树皮","花","草","绳子","皮肤","肉","血","骨头","脂肪","蛋","角",
    "尾巴","羽毛","头发","头","耳朵","眼睛","鼻子"]
LJ_ZH = {i + 1: zh for i, zh in enumerate(_LJ_ZH_LIST)}

_MEANINGS = {
    "ru": {int(num): ru for num, ru, _en in LJ_LIST},
    "en": {int(num): en for num, _ru, en in LJ_LIST},
    "zh": LJ_ZH,
}


def _meaning(num, lang: str) -> str:
    return (_MEANINGS.get(lang) or _MEANINGS["en"]).get(int(num), "")


_DEFAULT_CONS = "p t k b d g m n s f v r l"
_DEFAULT_VOWELS = "a e i o u"


def _parse_template(template: str):
    """
    Разбирает шаблон типа "(C)VC" или "CVC" или "CV" в список позиций.
    Неизвестные символы (запятые, пробелы и т.д.) пропускаются.
    Возвращает список (char_type, optional).
    """
    positions = []
    t = template.strip().upper()
    i = 0
    while i < len(t):
        ch = t[i]
        if ch == '(':
            # ищем закрывающую скобку
            j = t.find(')', i)
            if j == -1:
                i += 1
                continue
            inner = t[i+1:j]
            for c in inner:
                if c in ('C', 'V'):
                    positions.append((c, True))
            i = j + 1
        elif ch in ('C', 'V'):
            positions.append((ch, False))
            i += 1
        else:
            # пробел, запятая, любой другой символ — пропускаем
            i += 1
    return positions


def _gen_syllable(positions, consonants, vowels):
    result = []
    for ch_type, optional in positions:
        if optional and random.random() < 0.4:
            continue
        pool = consonants if ch_type == 'C' else vowels
        if pool:
            result.append(random.choice(pool))
    return "".join(result)


def _gen_root(template, syl_min, syl_max, consonants, vowels, forbidden=None):
    # Поддержка нескольких шаблонов через запятую: "CVC, CV"
    raw_templates = [t.strip() for t in template.split(',') if t.strip()]
    if not raw_templates:
        return "?"
    parsed = [_parse_template(t) for t in raw_templates]
    parsed = [p for p in parsed if p]  # убираем пустые
    if not parsed:
        return "?"
    forbidden = [fc for fc in (forbidden or []) if fc]
    for _ in range(40):
        n = random.randint(syl_min, max(syl_min, syl_max))
        syllables = []
        for _ in range(n):
            pos = random.choice(parsed)  # каждый слог — случайный из шаблонов
            syllables.append(_gen_syllable(pos, consonants, vowels))
        root = "".join(syllables)
        if not any(fc in root for fc in forbidden):
            return root
    return root


class LeipzigSection(BaseSection):

    def build_ui(self):
        root = QVBoxLayout(self); root.setContentsMargins(8,8,8,8); root.setSpacing(6)

        # ── Панель настроек ──────────────────────────────────────────────
        cfg = QWidget(); cf = QFormLayout(cfg)
        cf.setContentsMargins(8,4,8,4); cf.setSpacing(6)

        self._template = QLineEdit("CVC")
        self._template.setPlaceholderText(tr("lj_template_ph"))

        syl_row = QWidget(); sr = QHBoxLayout(syl_row); sr.setContentsMargins(0,0,0,0)
        self._syl_min = QSpinBox(); self._syl_min.setRange(1,5); self._syl_min.setValue(1)
        self._syl_max = QSpinBox(); self._syl_max.setRange(1,5); self._syl_max.setValue(2)
        sr.addWidget(self._syl_min); sr.addWidget(QLabel("—")); sr.addWidget(self._syl_max)
        sr.addStretch()

        self._cons   = QLineEdit(_DEFAULT_CONS)
        self._vowels = QLineEdit(_DEFAULT_VOWELS)
        self._use_inv = QCheckBox(tr("lj_use_inventory"))
        self._use_inv.toggled.connect(self._on_use_inv)

        self._l_tmpl = QLabel(); self._l_syl = QLabel()
        self._l_cons = QLabel(); self._l_vow = QLabel()
        cf.addRow(self._l_tmpl, self._template)
        cf.addRow(self._l_syl,  syl_row)
        cf.addRow(self._l_cons, self._cons)
        cf.addRow(self._l_vow,  self._vowels)
        cf.addRow("",           self._use_inv)
        root.addWidget(cfg)

        # кнопки
        btn_row = QHBoxLayout()
        self._btn_gen   = QPushButton(tr("lj_generate"))
        self._btn_copy  = QPushButton(tr("lj_copy_all"))
        self._btn_import= QPushButton(tr("lj_import_lex"))
        self._btn_gen.setFixedHeight(32)
        self._btn_gen.clicked.connect(self._generate_all)
        self._btn_copy.clicked.connect(self._copy_all)
        self._btn_import.clicked.connect(self._import_to_lex)
        for b in (self._btn_gen, self._btn_copy, self._btn_import): btn_row.addWidget(b)
        btn_row.addStretch()
        root.addLayout(btn_row)

        # таблица
        self._tbl = QTableWidget()
        self._tbl.setColumnCount(4)
        self._tbl.setRowCount(len(LJ_LIST))
        self._tbl.verticalHeader().setVisible(False)
        self._tbl.setAlternatingRowColors(True)
        hh = self._tbl.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Interactive); self._tbl.setColumnWidth(0, 36)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        root.addWidget(self._tbl)

        # заполняем № и значения (постоянные)
        for i, (num, ru, en) in enumerate(LJ_LIST):
            self._tbl.setItem(i, 0, QTableWidgetItem(num))
            meaning = _meaning(num, self._gloss_lang())
            self._tbl.setItem(i, 1, QTableWidgetItem(meaning))
            self._tbl.setItem(i, 2, QTableWidgetItem(""))  # корень — пусто
            regen = QPushButton(tr("lj_regen_one"))
            regen.setFixedHeight(22)
            regen.clicked.connect(lambda _, row=i: self._regen_one(row))
            self._tbl.setCellWidget(i, 3, regen)

        self._relabel()
        self._roots: list[str] = [""] * len(LJ_LIST)

    def _gloss_lang(self) -> str:
        """Язык глосс лейпциг-словаря (ru/en/zh), задаётся шаблоном языка."""
        ex = self._s.lang.extra.get("leipzig", {}) if isinstance(self._s.lang.extra, dict) else {}
        return ex.get("lang") or get_lang()

    def _relabel(self):
        lang = get_lang()
        self._tbl.setHorizontalHeaderLabels([
            tr("lj_col_num"), tr("lj_col_meaning"),
            tr("lj_col_root"), "",
        ])
        self._l_tmpl.setText(tr("lj_template_lbl"))
        self._l_syl.setText(f'{tr("lj_syl_min")} / {tr("lj_syl_max")}')
        self._l_cons.setText(tr("lj_consonants_lbl"))
        self._l_vow.setText(tr("lj_vowels_lbl"))
        self._use_inv.setText(tr("lj_use_inventory"))
        self._btn_gen.setText(tr("lj_generate"))
        self._btn_copy.setText(tr("lj_copy_all"))
        self._btn_import.setText(tr("lj_import_lex"))
        # обновляем значения в таблице
        for i, (num, _ru, _en) in enumerate(LJ_LIST):
            item = self._tbl.item(i, 1)
            if item:
                item.setText(_meaning(num, self._gloss_lang()))

    def load(self):
        ex = _exget_raw(self._s, "leipzig")
        if isinstance(ex, dict):
            self._template.setText(ex.get("template", "CVC"))
            self._syl_min.setValue(int(ex.get("syl_min", 1)))
            self._syl_max.setValue(int(ex.get("syl_max", 2)))
            self._cons.setText(ex.get("cons", _DEFAULT_CONS))
            self._vowels.setText(ex.get("vowels", _DEFAULT_VOWELS))
            saved = ex.get("roots", [])
            self._roots = saved + [""] * (len(LJ_LIST) - len(saved))
            for i, r in enumerate(self._roots):
                item = self._tbl.item(i, 2)
                if item: item.setText(r)

    def save(self):
        self._roots = [
            (self._tbl.item(i, 2).text() if self._tbl.item(i, 2) else "")
            for i in range(len(LJ_LIST))
        ]
        _exset_raw(self._s, "leipzig", {
            "template": self._template.text(),
            "syl_min":  self._syl_min.value(),
            "syl_max":  self._syl_max.value(),
            "cons":     self._cons.text(),
            "vowels":   self._vowels.text(),
            "roots":    self._roots,
        })

    def retranslate(self): self._relabel()

    # ── кнопки ───────────────────────────────────────────────────────────
    def _get_pool(self):
        cons   = self._cons.text().split()
        vowels = self._vowels.text().split()
        return cons, vowels

    def _on_use_inv(self, checked):
        if checked:
            ph = self._s.lang.phonology
            cons   = [c.symbol for c in ph.consonants if c.symbol]
            vowels = [v.symbol for v in ph.vowels if v.symbol]
            if cons:   self._cons.setText(" ".join(cons))
            if vowels: self._vowels.setText(" ".join(vowels))
        self._cons.setEnabled(not checked)
        self._vowels.setEnabled(not checked)

    def _generate_all(self):
        tmpl = self._template.text().strip() or "CVC"
        smin = self._syl_min.value(); smax = max(smin, self._syl_max.value())
        cons, vowels = self._get_pool()
        forbidden = self._s.lang.phonology.phonotactics.forbidden_clusters
        for i in range(len(LJ_LIST)):
            root = _gen_root(tmpl, smin, smax, cons, vowels, forbidden)
            self._roots[i] = root
            item = self._tbl.item(i, 2)
            if item: item.setText(root)
        self._s.mark_dirty()

    def _regen_one(self, row: int):
        tmpl = self._template.text().strip() or "CVC"
        smin = self._syl_min.value(); smax = max(smin, self._syl_max.value())
        cons, vowels = self._get_pool()
        forbidden = self._s.lang.phonology.phonotactics.forbidden_clusters
        root = _gen_root(tmpl, smin, smax, cons, vowels, forbidden)
        self._roots[row] = root
        item = self._tbl.item(row, 2)
        if item: item.setText(root)
        self._s.mark_dirty()

    def _copy_all(self):
        lines = []
        for i, (num, ru, en) in enumerate(LJ_LIST):
            root = self._roots[i] if i < len(self._roots) else ""
            meaning = _meaning(num, self._gloss_lang())
            lines.append(f"{num}\t{meaning}\t{root}")
        QApplication.clipboard().setText("\n".join(lines))

    def _import_to_lex(self):
        count = 0
        for i, (num, _ru, _en) in enumerate(LJ_LIST):
            # читаем из таблицы — там актуальные данные (пользователь мог редактировать)
            item = self._tbl.item(i, 2)
            root = item.text().strip() if item else ""
            if not root:
                continue
            localword = _meaning(num, self._gloss_lang())
            if any(w.conword == root for w in self._s.lang.words):
                continue
            w = Word(
                conword=root,
                localword=localword,
                pronunciation=self._s.lang.phonology.generate_pronunciation(root),
            )
            self._s.lang.words.append(w)
            count += 1
        self._s.mark_dirty()
        QMessageBox.information(self, tr("nav_leipzig"),
                                tr("lj_imported_ok").format(count))


# ── утилиты для extra ─────────────────────────────────────────────────────
def _exget_raw(storage, section):
    ex = getattr(storage.lang, "extra", {}) or {}
    return ex.get(section, {})

def _exset_raw(storage, section, value):
    if not hasattr(storage.lang, "extra") or not isinstance(storage.lang.extra, dict):
        storage.lang.extra = {}
    storage.lang.extra[section] = value
    storage.mark_dirty()


def _exget(storage, section, key, default=""):
    ex = getattr(storage.lang, "extra", {}) or {}
    return ex.get(section, {}).get(key, default)

def _exset(storage, section, key, value):
    if not hasattr(storage.lang, "extra") or not isinstance(storage.lang.extra, dict):
        storage.lang.extra = {}
    storage.lang.extra.setdefault(section, {})[key] = value
    storage.mark_dirty()
