from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QFormLayout, QSplitter,
    QWidget, QLabel, QLineEdit, QTextEdit, QComboBox,
    QCheckBox, QPushButton, QListWidget, QListWidgetItem,
    QTreeWidget, QTreeWidgetItem, QHeaderView,
)
from PyQt6.QtCore import Qt
from core.base_section import BaseSection
from core.table_editor import TableEditor, ColDef
from core.model import PartOfSpeech, GramCategoryGroup, GramCategory, MorphProcess
from core.i18n import tr, get_lang


def _set_combo(combo, value):
    idx = combo.findData(value)
    if idx >= 0:
        combo.setCurrentIndex(idx)

def _retranslate_combo(combo, items):
    cur = combo.currentData()
    combo.blockSignals(True)
    combo.clear()
    for lk, v in items:
        combo.addItem(tr(lk), v)
    idx = combo.findData(cur)
    combo.setCurrentIndex(idx if idx >= 0 else 0)
    combo.blockSignals(False)


# ═══════════════════════════════════════════════════════════════════════════
# 1. Тип языка
# ═══════════════════════════════════════════════════════════════════════════
class LangTypeSection(BaseSection):
    _TYPES = [("lt_analytic","analytic"),("lt_agglutinative","agglutinative"),
              ("lt_fusional","fusional"),("lt_polysynthetic","polysynthetic"),
              ("lt_isolating","isolating")]

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16,16,16,16); root.setSpacing(10)
        form = QFormLayout(); form.setSpacing(8)

        self._type  = QComboBox()
        for lk, v in self._TYPES:
            self._type.addItem(tr(lk), v)
        self._notes = QTextEdit(); self._notes.setFixedHeight(120)
        self._l_type = QLabel(); self._l_notes = QLabel()

        form.addRow(self._l_type,  self._type)
        form.addRow(self._l_notes, self._notes)
        root.addLayout(form); root.addStretch()

        self._type.currentIndexChanged.connect(self._mark)
        self._notes.textChanged.connect(self._mark)
        self._relabel()

    def _relabel(self):
        self._l_type.setText(tr("lt_primary"))
        self._l_notes.setText(tr("lt_notes"))

    def load(self):
        lt = self._s.lang.morphology.lang_type
        _set_combo(self._type, lt.primary)
        self._notes.setPlainText(lt.notes)

    def save(self):
        lt = self._s.lang.morphology.lang_type
        lt.primary = self._type.currentData()
        lt.notes   = self._notes.toPlainText()

    def retranslate(self):
        self._relabel()
        _retranslate_combo(self._type, self._TYPES)

    def _mark(self): self._s.mark_dirty()


# ═══════════════════════════════════════════════════════════════════════════
# 2. Типы морфем
# ═══════════════════════════════════════════════════════════════════════════
class MorphemeTypesSection(BaseSection):
    _REDUPL = [("mt_redupl_none","none"),("mt_redupl_full","full"),
               ("mt_redupl_part","partial")]
    _BOOL_FIELDS = [
        ("mt_prefixes",   "has_prefixes"),
        ("mt_suffixes",   "has_suffixes"),
        ("mt_infixes",    "has_infixes"),
        ("mt_circumfixes","has_circumfixes"),
        ("mt_transfixes", "has_transfixes"),
        ("mt_clitics",    "has_clitics"),
    ]

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(16,16,16,16); root.setSpacing(8)
        form = QFormLayout(); form.setSpacing(8)

        self._cbs: dict[str, QCheckBox] = {}
        self._cb_labels: dict[str, QLabel] = {}
        for lk, field in self._BOOL_FIELDS:
            cb = QCheckBox(); lbl = QLabel(tr(lk))
            self._cbs[field] = cb
            self._cb_labels[lk] = (lbl, cb)
            form.addRow(lbl, cb)
            cb.toggled.connect(self._mark)

        self._redupl = QComboBox()
        for lk, v in self._REDUPL:
            self._redupl.addItem(tr(lk), v)
        self._l_redupl = QLabel()
        form.addRow(self._l_redupl, self._redupl)

        self._notes = QTextEdit(); self._notes.setFixedHeight(80)
        self._l_notes = QLabel()
        form.addRow(self._l_notes, self._notes)

        root.addLayout(form); root.addStretch()
        self._redupl.currentIndexChanged.connect(self._mark)
        self._notes.textChanged.connect(self._mark)
        self._relabel()

    def _relabel(self):
        for lk, field in self._BOOL_FIELDS:
            lbl, _ = self._cb_labels[lk]
            lbl.setText(tr(lk))
        self._l_redupl.setText(tr("mt_redupl"))
        self._l_notes.setText(tr("mt_notes"))

    def load(self):
        mt = self._s.lang.morphology.morpheme_types
        for _, field in self._BOOL_FIELDS:
            self._cbs[field].setChecked(getattr(mt, field, False))
        _set_combo(self._redupl, mt.reduplication)
        self._notes.setPlainText(mt.notes)

    def save(self):
        mt = self._s.lang.morphology.morpheme_types
        for _, field in self._BOOL_FIELDS:
            setattr(mt, field, self._cbs[field].isChecked())
        mt.reduplication = self._redupl.currentData()
        mt.notes = self._notes.toPlainText()

    def retranslate(self):
        self._relabel()
        _retranslate_combo(self._redupl, self._REDUPL)

    def _mark(self): self._s.mark_dirty()


# ═══════════════════════════════════════════════════════════════════════════
# 3. Части речи
# ═══════════════════════════════════════════════════════════════════════════
_POS_DEFAULTS = [
    ("noun",        "Существительное", "Noun",        "content"),
    ("pronoun",     "Местоимение",     "Pronoun",     "content"),
    ("verb",        "Глагол",          "Verb",        "content"),
    ("adjective",   "Прилагательное",  "Adjective",   "content"),
    ("numeral",     "Числительное",    "Numeral",     "content"),
    ("adverb",      "Наречие",         "Adverb",      "content"),
    ("gerund",      "Герундий",        "Gerund",      "content"),
    ("participle",  "Причастие",       "Participle",  "content"),
    ("gerundive",   "Деепричастие",    "Gerundive",   "content"),
    ("preposition", "Предлог",         "Preposition", "function"),
    ("conjunction", "Союз",            "Conjunction", "function"),
    ("particle",    "Частица",         "Particle",    "function"),
    ("interjection","Междометие",      "Interjection","function"),
]

class POSSection(BaseSection):
    _CLASS = [("pos_class_content","content"),("pos_class_function","function")]

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8,8,8,8)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ── список ───────────────────────────────────────────────────────
        left = QWidget(); lv = QVBoxLayout(left); lv.setContentsMargins(0,0,4,0)
        self._list = QListWidget()
        self._list.currentRowChanged.connect(self._on_select)
        lv.addWidget(self._list)

        brow = QHBoxLayout()
        self._btn_add = QPushButton("+"); self._btn_add.setFixedWidth(32)
        self._btn_del = QPushButton("−"); self._btn_del.setFixedWidth(32)
        self._btn_def = QPushButton("↺"); self._btn_def.setFixedWidth(32)
        self._btn_def.setToolTip("Загрузить стандартный набор")
        for b in (self._btn_add, self._btn_del, self._btn_def): brow.addWidget(b)
        brow.addStretch(); lv.addLayout(brow)

        self._btn_add.clicked.connect(self._add)
        self._btn_del.clicked.connect(self._del)
        self._btn_def.clicked.connect(self._load_defaults)

        # ── редактор ─────────────────────────────────────────────────────
        right = QWidget(); rv = QFormLayout(right); rv.setContentsMargins(4,0,0,0)
        self._f_name_ru = QLineEdit()
        self._f_name_en = QLineEdit()
        self._f_id      = QLineEdit()
        self._f_class   = QComboBox()
        for lk, v in self._CLASS: self._f_class.addItem(tr(lk), v)
        self._f_notes   = QTextEdit(); self._f_notes.setFixedHeight(80)

        self._l_ru = QLabel(); self._l_en = QLabel()
        self._l_id = QLabel(); self._l_cl = QLabel(); self._l_no = QLabel()
        rv.addRow(self._l_ru, self._f_name_ru)
        rv.addRow(self._l_en, self._f_name_en)
        rv.addRow(self._l_id, self._f_id)
        rv.addRow(self._l_cl, self._f_class)
        rv.addRow(self._l_no, self._f_notes)

        self._btn_apply = QPushButton(tr("gc_save_btn"))
        self._btn_apply.clicked.connect(self._apply)
        rv.addRow("", self._btn_apply)

        # применимые грамматические категории (для генерации форм в парадигмах)
        self._l_cats = QLabel(tr("pos_applicable_cats"))
        self._cats_list = QListWidget()
        self._cats_list.setFixedHeight(140)
        rv.addRow(self._l_cats, self._cats_list)

        self._set_editor_enabled(False)

        splitter.addWidget(left); splitter.addWidget(right)
        splitter.setSizes([200, 400])
        root.addWidget(splitter)
        self._relabel()

    def _relabel(self):
        self._l_ru.setText(tr("pos_col_name_ru"))
        self._l_en.setText(tr("pos_col_name_en"))
        self._l_id.setText(tr("pos_col_id"))
        self._l_cl.setText(tr("pos_col_class"))
        self._l_no.setText(tr("pos_notes"))
        self._l_cats.setText(tr("pos_applicable_cats"))
        self._btn_apply.setText(tr("gc_save_btn"))

    def _set_editor_enabled(self, en):
        for w in (self._f_name_ru, self._f_name_en, self._f_id,
                  self._f_class, self._f_notes, self._btn_apply, self._cats_list):
            w.setEnabled(en)

    def load(self):
        if not self._s.lang.morphology.parts_of_speech:
            self._load_defaults(silent=True)
        self._refresh_list()

    def save(self): pass  # применяется сразу через _apply

    def retranslate(self):
        self._relabel()
        _retranslate_combo(self._f_class, self._CLASS)
        self._refresh_list()

    def _refresh_list(self):
        from core.i18n import get_lang
        lang = get_lang()
        self._list.clear()
        for pos in self._s.lang.morphology.parts_of_speech:
            self._list.addItem(pos.display(lang))

    def _on_select(self, row):
        pos_list = self._s.lang.morphology.parts_of_speech
        if row < 0 or row >= len(pos_list):
            self._set_editor_enabled(False); return
        self._set_editor_enabled(True)
        p = pos_list[row]
        self._f_name_ru.setText(p.name_ru)
        self._f_name_en.setText(p.name_en)
        self._f_id.setText(p.id)
        _set_combo(self._f_class, p.pos_class)
        self._f_notes.setPlainText(p.notes)
        self._refresh_cats_list(p)

    def _refresh_cats_list(self, pos):
        self._cats_list.clear()
        selected = set(pos.applicable_cats or [])
        for gc in self._s.lang.morphology.gram_categories:
            item = QListWidgetItem(f"{gc.name} ({len(gc.values)})")
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked if gc.name in selected else Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, gc.name)
            self._cats_list.addItem(item)

    def _apply(self):
        row = self._list.currentRow()
        pos_list = self._s.lang.morphology.parts_of_speech
        if row < 0 or row >= len(pos_list): return
        p = pos_list[row]
        p.name_ru  = self._f_name_ru.text().strip()
        p.name_en  = self._f_name_en.text().strip()
        p.id       = self._f_id.text().strip()
        p.pos_class= self._f_class.currentData()
        p.notes    = self._f_notes.toPlainText()
        p.applicable_cats = [
            self._cats_list.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self._cats_list.count())
            if self._cats_list.item(i).checkState() == Qt.CheckState.Checked
        ]
        self._refresh_list()
        self._list.setCurrentRow(row)
        self._s.mark_dirty()

    def _add(self):
        p = PartOfSpeech(id=f"pos{len(self._s.lang.morphology.parts_of_speech)+1}",
                         name_ru="Новая", name_en="New")
        self._s.lang.morphology.parts_of_speech.append(p)
        self._refresh_list()
        self._list.setCurrentRow(self._list.count()-1)
        self._s.mark_dirty()

    def _del(self):
        row = self._list.currentRow()
        pos_list = self._s.lang.morphology.parts_of_speech
        if 0 <= row < len(pos_list):
            pos_list.pop(row)
            self._refresh_list()
            self._s.mark_dirty()

    def _load_defaults(self, silent=False):
        self._s.lang.morphology.parts_of_speech = [
            PartOfSpeech(id=i, name_ru=ru, name_en=en, pos_class=cls)
            for i, ru, en, cls in _POS_DEFAULTS
        ]
        self._refresh_list()
        if not silent:
            self._s.mark_dirty()


# ═══════════════════════════════════════════════════════════════════════════
# 4. Грамматические категории
# ═══════════════════════════════════════════════════════════════════════════
_GC_TYPES = [("gc_type_case","case"),("gc_type_gender","gender"),
             ("gc_type_number","number"),("gc_type_tense","tense"),
             ("gc_type_aspect","aspect"),("gc_type_mood","mood"),
             ("gc_type_voice","voice"),("gc_type_person","person"),
             ("gc_type_comparison","comparison"),
             ("gc_type_other","other")]

class GramCatsSection(BaseSection):
    """Словоизменительные категории. Редактор «таблица морфем»:
    строки — значения категории, столбцы — части речи, ячейки — морфемы."""

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8,8,8,8)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ── список категорий ──────────────────────────────────────────────
        left = QWidget(); lv = QVBoxLayout(left); lv.setContentsMargins(0,0,4,0)
        self._list = QListWidget()
        self._list.currentRowChanged.connect(self._on_select)
        lv.addWidget(self._list)

        brow = QHBoxLayout()
        self._btn_add = QPushButton("+"); self._btn_add.setFixedWidth(32)
        self._btn_del = QPushButton("−"); self._btn_del.setFixedWidth(32)
        for b in (self._btn_add, self._btn_del): brow.addWidget(b)
        brow.addStretch(); lv.addLayout(brow)
        self._btn_add.clicked.connect(self._add)
        self._btn_del.clicked.connect(self._del)

        # ── редактор категории ────────────────────────────────────────────
        right = QWidget(); rv = QVBoxLayout(right); rv.setContentsMargins(4,0,0,0)
        form = QFormLayout()
        self._f_name  = QLineEdit()
        self._f_type  = QComboBox()
        for lk, v in _GC_TYPES: self._f_type.addItem(tr(lk), v)
        self._l_name = QLabel(); self._l_type = QLabel()
        form.addRow(self._l_name, self._f_name)
        form.addRow(self._l_type, self._f_type)
        rv.addLayout(form)

        vrow = QHBoxLayout()
        self._btn_add_val = QPushButton()
        self._btn_del_val = QPushButton()
        self._btn_add_val.clicked.connect(self._add_value)
        self._btn_del_val.clicked.connect(self._del_value)
        vrow.addWidget(self._btn_add_val); vrow.addWidget(self._btn_del_val)
        vrow.addStretch()
        rv.addLayout(vrow)

        self._hint = QLabel(tr("gc_morph_hint"))
        self._hint.setStyleSheet("color:#555; font-size:10px;")
        rv.addWidget(self._hint)

        # таблица морфем: строки = значения, столбцы = части речи
        self._morph_tbl = QTreeWidget()
        self._morph_tbl.setRootIsDecorated(False)
        self._morph_tbl.setAlternatingRowColors(True)
        self._morph_tbl.itemChanged.connect(self._on_morph_edit)
        rv.addWidget(self._morph_tbl, 1)

        self._btn_apply = QPushButton()
        self._btn_apply.clicked.connect(self._apply)
        rv.addWidget(self._btn_apply)

        self._set_editor_enabled(False)

        splitter.addWidget(left); splitter.addWidget(right)
        splitter.setSizes([180, 540])
        root.addWidget(splitter)
        self._relabel()

    def _relabel(self):
        self._l_name.setText(tr("gc_name_lbl"))
        self._l_type.setText(tr("gc_type_lbl"))
        self._btn_apply.setText(tr("gc_save_btn"))
        self._btn_add_val.setText(tr("gc_add_value"))
        self._btn_del_val.setText(tr("gc_del_value"))
        self._hint.setText(tr("gc_morph_hint"))

    def _set_editor_enabled(self, en):
        for w in (self._f_name, self._f_type, self._btn_apply,
                  self._btn_add_val, self._btn_del_val, self._morph_tbl):
            w.setEnabled(en)

    def load(self):
        self._refresh_list()

    def save(self): pass

    def retranslate(self):
        self._relabel()
        _retranslate_combo(self._f_type, _GC_TYPES)
        self._refresh_list()
        self._on_select(self._list.currentRow())

    def _refresh_list(self):
        self._list.clear()
        for gc in self._s.lang.morphology.gram_categories:
            self._list.addItem(f"{gc.name}  ({len(gc.values)})")

    def _pos_columns(self):
        return list(self._s.lang.morphology.parts_of_speech)

    def _on_select(self, row):
        cats = self._s.lang.morphology.gram_categories
        if row < 0 or row >= len(cats):
            self._gc = None
            self._set_editor_enabled(False); return
        self._set_editor_enabled(True)
        self._gc = cats[row]
        self._f_name.setText(self._gc.name)
        _set_combo(self._f_type, self._gc.cat_type)
        self._rebuild_morph_table()

    def _rebuild_morph_table(self):
        if not hasattr(self, "_gc") or not self._gc:
            return
        parts = self._pos_columns()
        lang = get_lang()
        self._morph_tbl.blockSignals(True)
        self._morph_tbl.clear()
        self._morph_tbl.setColumnCount(1 + len(parts))
        self._morph_tbl.setHeaderLabels(
            [tr("gc_value_col")] + [p.display(lang) for p in parts])
        self._morph_tbl.setColumnWidth(0, 150)
        for c in range(1, len(parts) + 1):
            self._morph_tbl.setColumnWidth(c, 100)
        for vi, v in enumerate(self._gc.values):
            label = v.name + (f" ({v.abbr})" if v.abbr else "")
            item = QTreeWidgetItem([label])
            item.setData(0, Qt.ItemDataRole.UserRole, vi)
            for ci, p in enumerate(parts):
                item.setText(ci + 1, v.suffixes.get(p.id, ""))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable)
            self._morph_tbl.addTopLevelItem(item)
        self._morph_tbl.blockSignals(False)

    def _on_morph_edit(self, item, column):
        if not hasattr(self, "_gc") or not self._gc:
            return
        vi = item.data(0, Qt.ItemDataRole.UserRole)
        if vi is None or vi >= len(self._gc.values):
            return
        v = self._gc.values[vi]
        if column == 0:
            v.name = item.text(0).strip()
        else:
            pos_id = self._pos_columns()[column - 1].id
            val = item.text(column).strip()
            if val:
                v.suffixes[pos_id] = val
            else:
                v.suffixes.pop(pos_id, None)
        self._s.mark_dirty()

    def _add_value(self):
        if not hasattr(self, "_gc") or not self._gc:
            return
        self._gc.values.append(GramCategory(name="Новое", abbr=""))
        self._rebuild_morph_table()
        self._s.mark_dirty()

    def _del_value(self):
        if not hasattr(self, "_gc") or not self._gc:
            return
        item = self._morph_tbl.currentItem()
        if item:
            vi = item.data(0, Qt.ItemDataRole.UserRole)
            if 0 <= vi < len(self._gc.values):
                self._gc.values.pop(vi)
                self._rebuild_morph_table()
                self._s.mark_dirty()

    def _apply(self):
        row = self._list.currentRow()
        cats = self._s.lang.morphology.gram_categories
        if row < 0 or row >= len(cats): return
        gc = cats[row]
        gc.name     = self._f_name.text().strip()
        gc.cat_type = self._f_type.currentData()
        self._refresh_list()
        self._list.setCurrentRow(row)
        self._s.mark_dirty()

    def _add(self):
        self._s.lang.morphology.gram_categories.append(
            GramCategoryGroup(name="Новая", cat_type="other"))
        self._refresh_list()
        self._list.setCurrentRow(self._list.count()-1)
        self._s.mark_dirty()

    def _del(self):
        row = self._list.currentRow()
        cats = self._s.lang.morphology.gram_categories
        if 0 <= row < len(cats):
            cats.pop(row)
            self._refresh_list()
            self._s.mark_dirty()


# ═══════════════════════════════════════════════════════════════════════════
# 5. Морфонологические процессы
# ═══════════════════════════════════════════════════════════════════════════
_MORPH_PROC_TYPES = [
    ("mp_ablaut",         "ablaut"),
    ("mp_umlaut",         "umlaut"),
    ("mp_sandhi",         "sandhi"),
    ("mp_assimilation",   "assimilation"),
    ("mp_dissimilation",  "dissimilation"),
    ("mp_reduplication",  "reduplication"),
    ("mp_lenition",       "lenition"),
    ("mp_palatalization", "palatalization"),
    ("mp_nasalization",   "nasalization"),
    ("mp_metathesis",     "metathesis"),
    ("mp_epenthesis",     "epenthesis"),
    ("mp_elision",        "elision"),
]


class MorphProcessesSection(BaseSection):
    """Фонологические правила «если [условие], то [правило]».
    Размещается в разделе «Фонетика и фонология»."""

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        cols = [
            ColDef("mp_col_type",      "process_type", "combo", 170, _MORPH_PROC_TYPES),
            ColDef("mp_col_condition", "condition",    "str",   160),
            ColDef("mp_col_rule",      "rule",         "str",     0),
        ]
        self._editor = TableEditor(cols, MorphProcess, self._mark)
        root.addWidget(self._editor)

        self._hint = QLabel()
        self._hint.setStyleSheet("color:#555; font-style:italic;")
        self._hint.setWordWrap(True)
        root.addWidget(self._hint)
        self._editor._tbl.itemSelectionChanged.connect(self._update_hint)

    def load(self):
        self._editor.set_rows(self._s.lang.morphology.morph_processes)
        self._update_hint()

    def save(self):
        self._s.lang.morphology.morph_processes = self._editor.get_rows()

    def retranslate(self):
        self._editor.retranslate()
        self._update_hint()

    def _mark(self):
        self._s.mark_dirty()

    def _update_hint(self):
        r = self._editor._tbl.currentRow()
        rows = self._editor.get_rows()
        if 0 <= r < len(rows):
            p = rows[r]
            self._hint.setText(
                tr("mp_formula", p.condition or "…", p.rule or "…"))
        else:
            self._hint.setText(tr("mp_hint"))

    def retranslate(self):
        self._editor.retranslate()

    def _mark(self):
        self._s.mark_dirty()
