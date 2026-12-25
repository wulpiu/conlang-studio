"""
Парадигмы — таблицы аффиксов для каждой части речи.
Раздел «Парадигмы» в дереве навигации.
Кнопка «Формы ▾» в лексиконе открывает WordFormsDialog.
"""
from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QSplitter,
    QWidget, QLabel, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QDialogButtonBox, QSpinBox, QMessageBox,
)
from PyQt6.QtCore import Qt
from core.base_section import BaseSection
from core.model import Paradigm, AffixRule, AFFIX_TYPES, AFFIX_HINTS
from core.i18n import tr, get_lang

# ключ i18n для каждого типа аффикса
_AFFIX_TYPE_KEY = {
    "prefix":    "af_prefix",
    "suffix":    "af_suffix",
    "postfix":   "af_postfix",
    "infix":     "af_infix",
    "interfix":  "af_interfix",
    "circumfix": "af_circumfix",
    "duplifix":  "af_duplifix",
    "transfix":  "af_transfix",
    "simulfix":  "af_simulfix",
    "disfix":    "af_disfix",
    "suprafix":  "af_suprafix",
}

_AFFIX_TYPES = [(_AFFIX_TYPE_KEY[t], t) for t in AFFIX_TYPES]

def _set_combo(combo, value):
    idx = combo.findData(value)
    if idx >= 0:
        combo.setCurrentIndex(idx)


def _form_names_for(storage, pos_id: str) -> list[str]:
    """Генерирует названия форм как декартово произведение значений
    применимых грамматических категорий части речи."""
    pos = storage.lang.morphology.pos_by_id(pos_id)
    if not pos or not pos.applicable_cats:
        return []
    groups = [g for g in storage.lang.morphology.gram_categories
              if g.name in pos.applicable_cats]
    if not groups:
        return []
    combos = [""]
    for g in groups:
        vals = [v.abbr or v.name for v in g.values] or [g.name]
        combos = [(f"{a}.{b}" if a else b) for a in combos for b in vals]
    return combos


# ═══════════════════════════════════════════════════════════════════════════
# Диалог форм конкретного слова
# ═══════════════════════════════════════════════════════════════════════════
class WordFormsDialog(QDialog):
    def __init__(self, parent, storage, word_idx: int):
        super().__init__(parent)
        self._s = storage
        self._idx = word_idx
        self._word = storage.lang.words[word_idx]
        self._rules = []
        self.setWindowTitle(tr("par_forms_title"))
        self.setMinimumSize(580, 420)
        self._build()
        self._populate()

    def _build(self):
        root = QVBoxLayout(self)
        lang = get_lang()
        pos = self._s.lang.morphology.pos_by_id(self._word.pos_id)
        pos_name = pos.display(lang) if pos else self._word.pos_id
        info = QLabel(f"<b>{self._word.conword}</b>"
                      f"  <span style='color:gray'>({pos_name}) {self._word.localword}</span>")
        info.setStyleSheet("font-size:13px; margin-bottom:4px;")
        root.addWidget(info)

        self._tbl = QTableWidget()
        self._tbl.setColumnCount(4)
        hh = self._tbl.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col, w in [(1,140),(2,120),(3,140)]:
            hh.setSectionResizeMode(col, QHeaderView.ResizeMode.Interactive)
            self._tbl.setColumnWidth(col, w)
        self._tbl.verticalHeader().setVisible(False)
        self._tbl.setAlternatingRowColors(True)
        self._tbl.setHorizontalHeaderLabels([
            tr("par_col_name"), tr("par_col_auto"),
            tr("par_col_override"), tr("par_col_final"),
        ])
        root.addWidget(self._tbl)

        hint = QLabel(tr("par_override_hint"))
        hint.setStyleSheet("color:gray; font-size:10px;")
        root.addWidget(hint)

        bb = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        bb.accepted.connect(self._save_and_accept)
        bb.rejected.connect(self.reject)
        root.addWidget(bb)
        self._tbl.itemChanged.connect(self._on_edit)

    def _populate(self):
        paradigm = next(
            (p for p in self._s.lang.paradigms if p.pos_id == self._word.pos_id), None)

        if not paradigm:
            pos = self._s.lang.morphology.pos_by_id(self._word.pos_id)
            pos_name = pos.display(get_lang()) if pos else self._word.pos_id
            self._tbl.setRowCount(1)
            msg = QTableWidgetItem(tr("par_no_paradigm").format(pos_name))
            msg.setForeground(Qt.GlobalColor.red)
            msg.setFlags(msg.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self._tbl.setItem(0, 0, msg)
            return

        overrides = {}
        if isinstance(self._word.gram_values, dict):
            overrides = self._word.gram_values.get("_forms", {})

        self._rules = paradigm.rules
        self._tbl.setRowCount(len(self._rules))

        for i, rule in enumerate(self._rules):
            auto     = rule.apply(self._word.conword)
            override = overrides.get(rule.form_name, "")
            final    = override if override else auto

            for col, txt, editable, color in [
                (0, rule.form_name, False, None),
                (1, auto,           False, Qt.GlobalColor.darkGray),
                (2, override,       True,  None),
                (3, final,          False, Qt.GlobalColor.darkBlue if override else None),
            ]:
                item = QTableWidgetItem(txt)
                if not editable:
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if color is not None:
                    item.setForeground(color)
                self._tbl.setItem(i, col, item)

    def _on_edit(self, item: QTableWidgetItem):
        if item.column() != 2:
            return
        row = item.row()
        override = item.text().strip()
        auto_item = self._tbl.item(row, 1)
        auto  = auto_item.text() if auto_item else ""
        final = override if override else auto
        fi = self._tbl.item(row, 3)
        if fi:
            self._tbl.blockSignals(True)
            fi.setText(final)
            fi.setForeground(Qt.GlobalColor.darkBlue if override else Qt.GlobalColor.black)
            self._tbl.blockSignals(False)

    def _save_and_accept(self):
        overrides = {}
        for i, rule in enumerate(self._rules):
            item = self._tbl.item(i, 2)
            val  = item.text().strip() if item else ""
            if val:
                overrides[rule.form_name] = val
        w = self._s.lang.words[self._idx]
        if not isinstance(w.gram_values, dict):
            w.gram_values = {}
        w.gram_values["_forms"] = overrides
        self._s.mark_dirty()
        self.accept()


# ═══════════════════════════════════════════════════════════════════════════
# Раздел: Парадигмы
# ═══════════════════════════════════════════════════════════════════════════
class ParadigmsSection(BaseSection):

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ── Левая: список ЧР ─────────────────────────────────────────────
        left = QWidget(); lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 4, 0)
        self._lbl_pos = QLabel(tr("par_pos_lbl"))
        lv.addWidget(self._lbl_pos)

        self._pos_tbl = QTableWidget()
        self._pos_tbl.setColumnCount(2)
        self._pos_tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._pos_tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._pos_tbl.verticalHeader().setVisible(False)
        self._pos_tbl.setAlternatingRowColors(True)
        ph = self._pos_tbl.horizontalHeader()
        ph.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        ph.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        self._pos_tbl.setColumnWidth(1, 52)
        lv.addWidget(self._pos_tbl)

        # ── Правая: редактор ─────────────────────────────────────────────
        right = QWidget(); rv = QVBoxLayout(right)
        rv.setContentsMargins(4, 0, 0, 0)

        self._pos_name_lbl = QLabel()
        self._pos_name_lbl.setStyleSheet(
            "font-weight:bold; font-size:13px; margin-bottom:4px;")
        rv.addWidget(self._pos_name_lbl)

        self._rules_tbl = QTableWidget()
        self._rules_tbl.setColumnCount(5)
        self._rules_tbl.verticalHeader().setVisible(False)
        self._rules_tbl.setAlternatingRowColors(True)
        rh = self._rules_tbl.horizontalHeader()
        rh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col, w in [(1,90),(2,100),(3,72),(4,120)]:
            rh.setSectionResizeMode(col, QHeaderView.ResizeMode.Interactive)
            self._rules_tbl.setColumnWidth(col, w)
        rv.addWidget(self._rules_tbl)

        # тест
        test_row = QHBoxLayout()
        self._test_input = QLineEdit()
        self._test_input.setPlaceholderText(tr("par_test_ph"))
        self._btn_test = QPushButton(tr("par_test_btn"))
        self._btn_test.clicked.connect(self._run_test)
        test_row.addWidget(self._test_input, 1)
        test_row.addWidget(self._btn_test)
        rv.addLayout(test_row)

        # CRUD кнопки
        btn_row = QHBoxLayout()
        self._btn_add = QPushButton(tr("par_add_rule"))
        self._btn_del = QPushButton(tr("delete"))
        self._btn_up  = QPushButton(tr("move_up"))
        self._btn_dn  = QPushButton(tr("move_down"))
        for b in (self._btn_add, self._btn_del, self._btn_up, self._btn_dn):
            b.setFixedHeight(26); btn_row.addWidget(b)
        btn_row.addStretch()
        rv.addLayout(btn_row)

        self._btn_add.clicked.connect(self._add_rule)
        self._btn_del.clicked.connect(self._del_rule)
        self._btn_up.clicked.connect(lambda: self._move_rule(-1))
        self._btn_dn.clicked.connect(lambda: self._move_rule(+1))

        splitter.addWidget(left); splitter.addWidget(right)
        splitter.setSizes([200, 580])
        root.addWidget(splitter)

        self._current_pos_id = ""
        self._updating = False

        self._pos_tbl.currentCellChanged.connect(self._on_pos_select)
        self._rules_tbl.itemChanged.connect(self._on_rule_text_edited)
        self._update_headers()

    # ── публичные ────────────────────────────────────────────────────────
    def load(self):
        self._refresh_pos_list()

    def save(self):
        self._flush_rules()

    def retranslate(self):
        self._lbl_pos.setText(tr("par_pos_lbl"))
        self._btn_add.setText(tr("par_add_rule"))
        self._btn_del.setText(tr("delete"))
        self._btn_up.setText(tr("move_up"))
        self._btn_dn.setText(tr("move_down"))
        self._btn_test.setText(tr("par_test_btn"))
        self._test_input.setPlaceholderText(tr("par_test_ph"))
        self._update_headers()
        self._refresh_pos_list()

    def _update_headers(self):
        self._pos_tbl.setHorizontalHeaderLabels([
            tr("par_col_pos"), tr("par_col_count"),
        ])
        self._rules_tbl.setHorizontalHeaderLabels([
            tr("par_col_name"), tr("par_col_affix"),
            tr("par_col_type"), tr("par_col_infix_pos"),
            tr("par_col_example"),
        ])

    # ── список ЧР ────────────────────────────────────────────────────────
    def _refresh_pos_list(self):
        lang = get_lang()
        pos_list = self._s.lang.morphology.parts_of_speech
        self._pos_tbl.setRowCount(len(pos_list))
        for i, pos in enumerate(pos_list):
            p = self._paradigm_for(pos.id)
            count = len(p.rules) if p else 0
            ni = QTableWidgetItem(pos.display(lang))
            ni.setData(Qt.ItemDataRole.UserRole, pos.id)
            ci = QTableWidgetItem(str(count))
            ci.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._pos_tbl.setItem(i, 0, ni)
            self._pos_tbl.setItem(i, 1, ci)

    def _on_pos_select(self, row: int, *_):
        self._flush_rules()
        item = self._pos_tbl.item(row, 0)
        if not item:
            return
        pos_id = item.data(Qt.ItemDataRole.UserRole)
        self._current_pos_id = pos_id
        pos = self._s.lang.morphology.pos_by_id(pos_id)
        self._pos_name_lbl.setText(pos.display(get_lang()) if pos else pos_id)
        self._load_rules(pos_id)

    # ── правила ──────────────────────────────────────────────────────────
    def _paradigm_for(self, pos_id: str) -> Paradigm | None:
        return next((p for p in self._s.lang.paradigms if p.pos_id == pos_id), None)

    def _ensure_paradigm(self, pos_id: str) -> Paradigm:
        p = self._paradigm_for(pos_id)
        if not p:
            p = Paradigm(pos_id=pos_id)
            self._s.lang.paradigms.append(p)
        return p

    def _load_rules(self, pos_id: str):
        self._updating = True
        p = self._paradigm_for(pos_id)
        rules = p.rules if p else []
        self._rules_tbl.setRowCount(len(rules))
        for i, rule in enumerate(rules):
            self._fill_row(i, rule)
        self._updating = False

    def _fill_row(self, i: int, rule: AffixRule):
        forms = _form_names_for(self._s, self._current_pos_id)
        if forms:
            name_combo = QComboBox()
            name_combo.setEditable(True)
            name_combo.addItems(forms)
            idx = name_combo.findText(rule.form_name)
            if idx < 0:
                name_combo.addItem(rule.form_name)
                idx = name_combo.count() - 1
            name_combo.setCurrentIndex(idx)
            name_combo.currentIndexChanged.connect(
                lambda _, r=i: self._on_form_name_change(r))
            self._rules_tbl.setCellWidget(i, 0, name_combo)
        else:
            self._rules_tbl.setItem(i, 0, QTableWidgetItem(rule.form_name))

        affix_item = QTableWidgetItem(rule.affix)
        affix_item.setToolTip(AFFIX_HINTS.get(rule.affix_type, ""))
        self._rules_tbl.setItem(i, 1, affix_item)

        combo = QComboBox()
        for lk, v in _AFFIX_TYPES:
            combo.addItem(tr(lk), v)
        _set_combo(combo, rule.affix_type)
        combo.currentIndexChanged.connect(lambda _, r=i: self._on_combo_change(r))
        self._rules_tbl.setCellWidget(i, 2, combo)

        spin = QSpinBox()
        spin.setRange(0, 30)
        spin.setValue(rule.infix_pos)
        spin.setEnabled(rule.affix_type == "infix")
        spin.valueChanged.connect(lambda _, r=i: self._on_combo_change(r))
        self._rules_tbl.setCellWidget(i, 3, spin)

        example_item = QTableWidgetItem(rule.example)
        example_item.setToolTip(tr("par_example_hint"))
        self._rules_tbl.setItem(i, 4, example_item)

    def _on_rule_text_edited(self, item: QTableWidgetItem):
        if self._updating or not self._current_pos_id:
            return
        p = self._paradigm_for(self._current_pos_id)
        if not p or item.row() >= len(p.rules):
            return
        rule = p.rules[item.row()]
        col = item.column()
        if col == 0:
            rule.form_name = item.text()
        elif col == 1:
            rule.affix = item.text()
        elif col == 4:
            # «Пример»: введённый корень превращается в готовую форму (по Enter)
            root = item.text().strip()
            result = rule.apply(root) if root else ""
            self._updating = True
            item.setText(result)
            self._updating = False
            rule.example = result
        self._s.mark_dirty()

    def _on_form_name_change(self, row: int):
        if self._updating or not self._current_pos_id:
            return
        p = self._paradigm_for(self._current_pos_id)
        if not p or row >= len(p.rules):
            return
        w = self._rules_tbl.cellWidget(row, 0)
        if isinstance(w, QComboBox):
            p.rules[row].form_name = w.currentText()
            self._s.mark_dirty()

    def _on_combo_change(self, row: int):
        if self._updating or not self._current_pos_id:
            return
        p = self._paradigm_for(self._current_pos_id)
        if not p or row >= len(p.rules):
            return
        combo = self._rules_tbl.cellWidget(row, 2)
        spin  = self._rules_tbl.cellWidget(row, 3)
        if combo:
            p.rules[row].affix_type = combo.currentData()
            affix_item = self._rules_tbl.item(row, 1)
            if affix_item:
                affix_item.setToolTip(AFFIX_HINTS.get(p.rules[row].affix_type, ""))
        if spin:
            p.rules[row].infix_pos = spin.value()
            spin.setEnabled(p.rules[row].affix_type == "infix")
        self._s.mark_dirty()

    def _flush_rules(self):
        if not self._current_pos_id:
            return
        p = self._paradigm_for(self._current_pos_id)
        if not p:
            return
        for i, rule in enumerate(p.rules):
            w = self._rules_tbl.cellWidget(i, 0)
            if isinstance(w, QComboBox):
                rule.form_name = w.currentText()
            else:
                item = self._rules_tbl.item(i, 0)
                if item:
                    rule.form_name = item.text()
            for col, field in [(1, "affix"), (4, "example")]:
                item = self._rules_tbl.item(i, col)
                if item:
                    setattr(rule, field, item.text())

    # ── CRUD ─────────────────────────────────────────────────────────────
    def _add_rule(self):
        if not self._current_pos_id:
            return
        p = self._ensure_paradigm(self._current_pos_id)
        forms = _form_names_for(self._s, self._current_pos_id)
        default_name = forms[0] if forms else "Новая форма"
        p.rules.append(AffixRule(form_name=default_name, affix="-а"))
        self._load_rules(self._current_pos_id)
        self._rules_tbl.selectRow(len(p.rules) - 1)
        self._refresh_pos_list()
        self._s.mark_dirty()

    def _del_rule(self):
        row = self._rules_tbl.currentRow()
        if not self._current_pos_id or row < 0:
            return
        p = self._paradigm_for(self._current_pos_id)
        if p and 0 <= row < len(p.rules):
            p.rules.pop(row)
            self._load_rules(self._current_pos_id)
            self._refresh_pos_list()
            self._s.mark_dirty()

    def _move_rule(self, delta: int):
        row = self._rules_tbl.currentRow()
        if not self._current_pos_id or row < 0:
            return
        p = self._paradigm_for(self._current_pos_id)
        if not p:
            return
        nr = row + delta
        if 0 <= nr < len(p.rules):
            p.rules[row], p.rules[nr] = p.rules[nr], p.rules[row]
            self._load_rules(self._current_pos_id)
            self._rules_tbl.selectRow(nr)
            self._s.mark_dirty()

    # ── тест ─────────────────────────────────────────────────────────────
    def _run_test(self):
        if not self._current_pos_id:
            return
        root_text = self._test_input.text().strip()
        if not root_text:
            return
        p = self._paradigm_for(self._current_pos_id)
        if not p or not p.rules:
            QMessageBox.information(self, tr("par_test_title"), tr("par_no_rules"))
            return
        lines = [f"{r.form_name}:\t{r.apply(root_text)}" for r in p.rules]
        QMessageBox.information(self, tr("par_test_title"), "\n".join(lines))
