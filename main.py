
import sys
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QTreeWidget, QTreeWidgetItem, QStackedWidget,
    QToolBar, QToolButton, QMenu, QMessageBox, QFileDialog, QSizePolicy,
    QDialog, QDialogButtonBox, QLabel, QLineEdit, QPlainTextEdit, QPushButton,
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon, QFont

from core.templates import make_template, TEMPLATES
from core.luc import luc_hash, luc_encode, luc_decode

import core.i18n as i18n
from core.i18n import tr
from core.storage import Storage
from core.base_section import PlaceholderSection
from sections.lang_props import LangPropsSection
from sections.phonology import (
    VowelsSection, ConsonantsSection, ProsodySection, PhonotacticsSection
)
from sections.ipa_chart import IpaChartSection
from sections.morphology import (
    LangTypeSection, MorphemeTypesSection, MorphProcessesSection,
    POSSection, GramCatsSection,
)
from sections.morph_extra import AgreementSection
from sections.lexicon import LexiconSection, WordFormationSection
from sections.syntax import WordOrderSection, AlignmentSection
from sections.pragmatics_writing import PragmaticsSection, WritingSection
from sections.sentence_builder import SentenceBuilderSection
from sections.leipzig import LeipzigSection


# ── Структура дерева: (ключ_i18n, section_class | None, [дочерние]) ─────────
# None → группа (не кликабельная), класс → раздел
_NAV = [
    ("nav_lang_props", LangPropsSection, []),
    ("nav_phonetics", None, [
        ("nav_ipa",          IpaChartSection,     []),
        ("nav_vowels",       VowelsSection,       []),
        ("nav_consonants",   ConsonantsSection,   []),
        ("nav_prosody",      ProsodySection,      []),
        ("nav_phonotactics", PhonotacticsSection, []),
        ("nav_morph_proc",   MorphProcessesSection, []),
    ]),
    ("nav_morphology", None, [
        ("nav_lang_type",   LangTypeSection,      []),
        ("nav_morphemes",   MorphemeTypesSection, []),
        ("nav_categories",  GramCatsSection,      []),
        ("nav_pos",         POSSection,           []),
    ]),
    ("nav_lexicon", None, [
        ("nav_wordlist",       LexiconSection,       []),
        ("nav_word_formation", WordFormationSection, []),
    ]),
    ("nav_syntax", None, [
        ("nav_word_order", WordOrderSection,   []),
        ("nav_alignment",  AlignmentSection,   []),
        ("nav_agreement",  AgreementSection,   []),
    ]),
    ("nav_pragmatics", PragmaticsSection,      []),
    ("nav_writing",    WritingSection,          []),
    ("nav_sentence",   SentenceBuilderSection,  []),
    ("nav_leipzig",    LeipzigSection,           []),
]


class LucDialog(QDialog):
    """Показывает отпечаток SHA-256 и полный обратимый hex-код языка."""

    def __init__(self, lang, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("luc_title"))
        self.setMinimumSize(600, 460)
        self.imported_lang = None
        self._lang = lang
        self._build()

    def _build(self):
        root = QVBoxLayout(self)

        root.addWidget(QLabel(tr("luc_hash_lbl")))
        self._hash_edit = QLineEdit(luc_hash(self._lang))
        self._hash_edit.setReadOnly(True)
        root.addWidget(self._hash_edit)

        root.addWidget(QLabel(tr("luc_code_lbl")))
        self._code_edit = QPlainTextEdit(luc_encode(self._lang))
        self._code_edit.setReadOnly(True)
        self._code_edit.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        root.addWidget(self._code_edit, 1)

        btns = QDialogButtonBox()
        self._btn_hash = btns.addButton(tr("luc_copy_hash"), QDialogButtonBox.ButtonRole.ActionRole)
        self._btn_code = btns.addButton(tr("luc_copy_code"), QDialogButtonBox.ButtonRole.ActionRole)
        self._btn_import = btns.addButton(tr("luc_import"), QDialogButtonBox.ButtonRole.ActionRole)
        self._btn_close = btns.addButton(QDialogButtonBox.StandardButton.Close)
        root.addWidget(btns)

        self._btn_hash.clicked.connect(self._copy_hash)
        self._btn_code.clicked.connect(self._copy_code)
        self._btn_import.clicked.connect(self._import)
        self._btn_close.clicked.connect(self.accept)

    def _copy_hash(self):
        QApplication.clipboard().setText(self._hash_edit.text())

    def _copy_code(self):
        QApplication.clipboard().setText(self._code_edit.toPlainText())

    def _import(self):
        text = QApplication.clipboard().text().strip()
        if not text:
            return
        try:
            self.imported_lang = luc_decode(text)
            QMessageBox.information(self, tr("luc_title"), tr("luc_import_ok"))
            self.accept()
        except Exception:
            QMessageBox.warning(self, tr("luc_title"), tr("luc_import_err"))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._storage = Storage()
        # key → (QTreeWidgetItem, section_widget_index)
        self._items: dict[str, tuple[QTreeWidgetItem, int]] = {}
        self._sections: list[BaseSection] = []  # по индексу стека
        self._current_section = None

        self.setMinimumSize(1050, 680)
        self._build_toolbar()
        self._storage.begin_load()
        self._build_body()
        self._retranslate()
        self._select_first()
        self._storage.end_load()
        self._update_title()

    # ── toolbar ──────────────────────────────────────────────────────────────
    def _build_toolbar(self):
        tb = QToolBar()
        tb.setMovable(False)
        tb.setIconSize(QSize(18, 18))
        self.addToolBar(tb)

        self._act_new     = QAction(tr("file_new"), self)
        self._act_open    = QAction(tr("file_open"), self)
        self._act_save    = QAction(tr("file_save"), self)
        self._act_save_as = QAction(tr("file_save_as"), self)
        self._act_lang    = QAction(tr("switch_lang"), self)

        self._act_new.triggered.connect(self._new)
        self._act_open.triggered.connect(self._open)
        self._act_save.triggered.connect(self._save)
        self._act_save_as.triggered.connect(self._save_as)
        self._act_lang.triggered.connect(self._toggle_lang)

        self._act_new.setShortcut("Ctrl+N")
        self._act_open.setShortcut("Ctrl+O")
        self._act_save.setShortcut("Ctrl+S")

        for a in (self._act_new, self._act_open, self._act_save,
                  self._act_save_as, self._act_lang):
            tb.addAction(a)

        tb.addSeparator()
        self._tpl_btn = QToolButton()
        self._tpl_btn.setText(tr("templates"))
        self._tpl_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        tpl_menu = QMenu(self)
        for code, name in TEMPLATES:
            tpl_menu.addAction(name, lambda c=code: self._new_from_template(c))
        self._tpl_btn.setMenu(tpl_menu)
        tb.addWidget(self._tpl_btn)

        self._act_luc = QAction(tr("luc"), self)
        self._act_luc.triggered.connect(self._show_luc)
        tb.addAction(self._act_luc)

    # ── body ─────────────────────────────────────────────────────────────────
    def _build_body(self):
        central = QWidget()
        self.setCentralWidget(central)
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        # дерево
        self._tree = QTreeWidget()
        self._tree.setHeaderHidden(True)
        self._tree.setFixedWidth(220)
        self._tree.setIndentation(16)
        self._tree.itemClicked.connect(self._on_tree_click)

        # стек разделов
        self._stack = QStackedWidget()

        # строим дерево + стек
        self._build_tree(_NAV, self._tree.invisibleRootItem())

        h.addWidget(self._tree)
        h.addWidget(self._stack, 1)

        # стиль
        self._tree.setStyleSheet("""
            QTreeWidget { border-right: 1px solid #cccccc; font-size: 13px; }
            QTreeWidget::item { padding: 4px 6px; }
            QTreeWidget::item:selected { background: #4a90d9; color: white; }
        """)

    def _build_tree(self, nodes, parent_item):
        for key, cls, children in nodes:
            item = QTreeWidgetItem(parent_item, [tr(key)])
            item.setData(0, Qt.ItemDataRole.UserRole, key)
            tip = tr(f"tip_{key}")
            if tip != f"tip_{key}":
                item.setToolTip(0, tip)

            if cls is not None:
                # создаём секцию и добавляем в стек
                section = cls(self._storage)
                idx = self._stack.addWidget(section)
                self._items[key] = (item, idx)
                self._sections.append(section)
            else:
                # группа — не кликабельная
                f = item.font(0)
                f.setBold(True)
                item.setFont(0, f)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)

            if children:
                self._build_tree(children, item)
                item.setExpanded(True)

    # ── переключение разделов ─────────────────────────────────────────────────
    def _on_tree_click(self, item: QTreeWidgetItem, _col: int):
        key = item.data(0, Qt.ItemDataRole.UserRole)
        if key not in self._items:
            return
        # сохраняем текущий раздел
        if self._current_section:
            self._current_section.save()
        _, idx = self._items[key]
        self._stack.setCurrentIndex(idx)
        self._current_section = self._stack.currentWidget()
        # загружаем данные выбранного раздела (двусторонняя связь между разделами)
        self._current_section.load()

    def _select_first(self):
        """Открываем первый кликабельный раздел."""
        if self._items:
            key = next(iter(self._items))
            item, idx = self._items[key]
            self._tree.setCurrentItem(item)
            self._stack.setCurrentIndex(idx)
            self._current_section = self._stack.widget(idx)

    # ── файловые операции ─────────────────────────────────────────────────────
    def _new(self):
        if not self._check_unsaved():
            return
        self._storage.new()
        self._reload_all()
        self._update_title()

    def _new_from_template(self, code: str):
        if not self._check_unsaved():
            return
        self._storage.new()
        self._storage.lang = make_template(code)
        self._reload_all()
        self._update_title()

    def _save_all_sections(self):
        for s in self._sections:
            s.save()

    def _show_luc(self):
        self._save_all_sections()
        dlg = LucDialog(self._storage.lang, self)
        dlg.exec()
        if dlg.imported_lang is not None:
            self._storage.lang = dlg.imported_lang
            self._storage.dirty = True
            self._reload_all()
            self._update_title()

    def _open(self):
        if not self._check_unsaved():
            return
        path, _ = QFileDialog.getOpenFileName(
            self, tr("file_open"), "", "ConLang JSON (*.clng *.json)"
        )
        if path:
            if self._storage.load(path):
                self._reload_all()
                self._update_title()
            else:
                QMessageBox.warning(self, tr("app_title"), "Не удалось открыть файл.")

    def _save(self):
        if self._current_section:
            self._current_section.save()
        if not self._storage.path:
            self._save_as()
            return
        ok = self._storage.save()
        self.statusBar().showMessage(tr("saved_ok") if ok else tr("save_err"), 3000)
        self._update_title()

    def _save_as(self):
        if self._current_section:
            self._current_section.save()
        path, _ = QFileDialog.getSaveFileName(
            self, tr("file_save_as"), "", "ConLang JSON (*.clng *.json)"
        )
        if path:
            ok = self._storage.save(path)
            self.statusBar().showMessage(tr("saved_ok") if ok else tr("save_err"), 3000)
            self._update_title()

    def _check_unsaved(self) -> bool:
        if not self._storage.dirty:
            return True
        ans = QMessageBox.question(
            self, tr("app_title"), tr("unsaved"),
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No |
            QMessageBox.StandardButton.Cancel,
        )
        if ans == QMessageBox.StandardButton.Cancel:
            return False
        if ans == QMessageBox.StandardButton.Yes:
            self._save()
            # если сохранение не произошло (отменён диалог «Сохранить как…»,
            # либо ошибка записи) — не теряем данные и прерываем действие
            return not self._storage.dirty
        return True

    def closeEvent(self, event):
        if self._check_unsaved():
            event.accept()
        else:
            event.ignore()

    # ── смена языка интерфейса ────────────────────────────────────────────────
    def _toggle_lang(self):
        i18n.set_lang("en" if i18n.get_lang() == "ru" else "ru")
        self._retranslate()

    # ── обновление текстов ────────────────────────────────────────────────────
    def _retranslate(self):
        self._update_title()
        # toolbar
        self._act_new.setText(tr("file_new"))
        self._act_open.setText(tr("file_open"))
        self._act_save.setText(tr("file_save"))
        self._act_save_as.setText(tr("file_save_as"))
        self._act_lang.setText(tr("switch_lang"))
        self._tpl_btn.setText(tr("templates"))
        self._act_luc.setText(tr("luc"))
        # дерево
        self._retranslate_tree(_NAV, self._tree.invisibleRootItem())
        # секции
        for s in self._sections:
            s.retranslate()

    def _retranslate_tree(self, nodes, parent_item):
        child_idx = 0
        for key, cls, children in nodes:
            item = parent_item.child(child_idx)
            if item:
                item.setText(0, tr(key))
            if children and item:
                self._retranslate_tree(children, item)
            child_idx += 1

    def _update_title(self):
        lang_name = self._storage.lang.name or tr("unnamed")
        dirty = " *" if self._storage.dirty else ""
        fname = f" — {self._storage.path.name}" if self._storage.path else ""
        self.setWindowTitle(f"{tr('app_title')} | {lang_name}{fname}{dirty}")

    def _reload_all(self):
        self._storage.begin_load()
        for s in self._sections:
            s.load()
        self._storage.end_load()
        self._update_title()


# ── точка входа ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
