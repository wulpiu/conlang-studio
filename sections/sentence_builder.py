"""
Конструктор предложений (переводчик).

Простая и наглядная логика:
1. Вы пишете предложение на языке интерфейса (например, на русском).
2. Программа берёт каждое слово, находит его в словаре (поле «перевод»)
   и подставляет слово вашего конланга.
3. Затем переставляет слова согласно базовому порядку слов из синтаксиса
   (SOV — глагол в конец, VSO — глагол в начало, SVO — как в тексте).
"""
from __future__ import annotations
import re

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QWidget, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QTextEdit, QApplication,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from core.base_section import BaseSection
from core.i18n import tr, get_lang

_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)

# лицо/число подлежащего по слову (для спряжения глагола)
_SUBJ_PN = {
    "я": (1, "sg"), "ты": (2, "sg"), "он": (3, "sg"), "она": (3, "sg"),
    "оно": (3, "sg"), "мы": (1, "pl"), "вы": (2, "pl"), "они": (3, "pl"),
    "i": (1, "sg"), "you": (2, "sg"), "he": (3, "sg"), "she": (3, "sg"),
    "it": (3, "sg"), "we": (1, "pl"), "they": (3, "pl"),
}


def _strip_punct(w: str) -> str:
    return w.strip(".,!?;:()[]«»\"'—-–")


class SentenceBuilderSection(BaseSection):

    def build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        self._info_lbl = QLabel()
        self._info_lbl.setStyleSheet("color: #555; font-style: italic;")
        root.addWidget(self._info_lbl)

        # ── ввод ─────────────────────────────────────────────────────────
        in_box = QGroupBox()
        iv = QVBoxLayout(in_box)
        self._in_title = QLabel()
        iv.addWidget(self._in_title)
        self._input = QTextEdit()
        self._input.setFixedHeight(90)
        iv.addWidget(self._input)
        root.addWidget(in_box)

        # ── кнопка перевода ──────────────────────────────────────────────
        self._btn_build = QPushButton()
        self._btn_build.setFixedHeight(36)
        f = self._btn_build.font(); f.setBold(True)
        self._btn_build.setFont(f)
        self._btn_build.clicked.connect(self._translate)
        root.addWidget(self._btn_build)

        # ── вывод ────────────────────────────────────────────────────────
        out_box = QGroupBox()
        ov = QVBoxLayout(out_box)
        self._out_title = QLabel()
        ov.addWidget(self._out_title)
        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setFixedHeight(90)
        ov.addWidget(self._output)
        self._result_info = QLabel()
        self._result_info.setStyleSheet("color: #555;")
        ov.addWidget(self._result_info)
        root.addWidget(out_box)

        # ── разбор ───────────────────────────────────────────────────────
        self._breakdown = QTableWidget()
        self._breakdown.setColumnCount(3)
        self._breakdown.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._breakdown.verticalHeader().setVisible(False)
        self._breakdown.setAlternatingRowColors(True)
        bh = self._breakdown.horizontalHeader()
        for i in range(3):
            bh.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        self._breakdown.setFixedHeight(150)
        root.addWidget(self._breakdown)

        res_btns = QHBoxLayout()
        self._btn_copy = QPushButton(tr("sb_copy"))
        self._btn_clear = QPushButton(tr("sb_clear"))
        self._btn_copy.clicked.connect(self._copy)
        self._btn_clear.clicked.connect(self._clear)
        res_btns.addWidget(self._btn_copy)
        res_btns.addWidget(self._btn_clear)
        res_btns.addStretch()
        root.addLayout(res_btns)

        self._relabel()

    # ── BaseSection API ──────────────────────────────────────────────────
    def load(self):
        self._update_info()

    def save(self):
        pass

    def retranslate(self):
        self._relabel()
        self._update_info()

    def _relabel(self):
        self._in_title.setText(tr("sb_input_title"))
        self._input.setPlaceholderText(tr("sb_input_ph"))
        self._btn_build.setText(tr("sb_translate"))
        self._out_title.setText(tr("sb_output_title"))
        self._btn_copy.setText(tr("sb_copy"))
        self._btn_clear.setText(tr("sb_clear"))
        self._breakdown.setHorizontalHeaderLabels([
            tr("sb_col_word"), tr("sb_col_result"), tr("sb_col_pos"),
        ])

    def _update_info(self):
        order = self._s.lang.syntax.basic_order or "—"
        self._info_lbl.setText(tr("sb_order_info", order))

    # ── перевод ──────────────────────────────────────────────────────────
    def _translate(self):
        text = self._input.toPlainText().strip()
        self._result_info.setText("")
        if not text:
            self._output.setPlainText("")
            self._breakdown.setRowCount(0)
            return

        # словарь: русский перевод (нижний регистр) → слово
        self._mapping: dict[str, object] = {}
        for w in self._s.lang.words:
            self._mapping.setdefault(w.localword.strip().lower(), w)

        tokens = _WORD_RE.findall(text)
        # пунктуация сохраняется, чтобы склеить обратно
        raw_tokens = re.findall(r"[^\W_]+|[^\w\s]+|\s+", text, re.UNICODE)

        seq = []          # [(surface, pos_id, word)] в порядке ввода
        breakdown = []    # [(исходное слово, conword/—, pos_label)]
        subj_pn = None    # (лицо, число) подлежащего-местоимения
        for tok in raw_tokens:
            if not tok.strip():
                seq.append((tok, "", None))  # пробел/пунктуация — как есть
                continue
            if not _WORD_RE.fullmatch(tok):
                seq.append((tok, "", None))  # пунктуация
                continue
            key = tok.strip().lower()
            hit = self._find_word(key)
            if hit is not None:
                conword, pos_id = hit.conword, hit.pos_id
                seq.append((conword, pos_id, hit))
                breakdown.append((tok, conword, pos_id))
                if pos_id == "pronoun" and subj_pn is None:
                    subj_pn = _SUBJ_PN.get(key) or _SUBJ_PN.get(conword.lower())
            else:
                seq.append((tok, "", None))
                breakdown.append((tok, "—", ""))

        # спрягаем глагол по подлежащему (лицо/число)
        if subj_pn:
            for i, (surf, pos, w) in enumerate(seq):
                if pos == "verb":
                    seq[i] = (self._inflect_verb(surf, subj_pn), pos, w)

        # прямое дополнение после глагола — в винительный падеж
        verb_idx = next((i for i, (s, p, w) in enumerate(seq) if p == "verb"), None)
        if verb_idx is not None:
            for i in range(verb_idx + 1, len(seq)):
                surf, pos, w = seq[i]
                if pos == "noun":
                    seq[i] = (self._inflect_noun(w), pos, w)

        # перестановка по базовому порядку слов
        ordered = self._apply_order(seq)

        result = ""
        for surface, _pos, _w in ordered:
            if surface in " \t" or not _WORD_RE.fullmatch(surface):
                result += surface
            else:
                result += ("" if result.endswith(" ") else " ") + surface
        result = result.strip()
        self._output.setPlainText(result)

        found = sum(1 for b in breakdown if b[1] != "—")
        self._result_info.setText(tr("sb_result_info", found, len(breakdown)))

        # разбор
        lang = get_lang()
        self._breakdown.setRowCount(len(breakdown))
        for i, (src, con, pos_id) in enumerate(breakdown):
            pos = self._s.lang.morphology.pos_by_id(pos_id)
            pos_lbl = pos.display(lang) if pos else ""
            self._breakdown.setItem(i, 0, QTableWidgetItem(src))
            self._breakdown.setItem(i, 1, QTableWidgetItem(con))
            self._breakdown.setItem(i, 2, QTableWidgetItem(pos_lbl))

    def _find_word(self, key: str):
        """Точное совпадение по словарю, иначе — по общему началу слова
        (чтобы «воду» нашло «вода», «вижу» нашло «видеть»)."""
        if key in self._mapping:
            return self._mapping[key]
        best = None
        for k, v in self._mapping.items():
            n = 0
            for a, b in zip(key, k):
                if a != b:
                    break
                n += 1
            if n >= 2 and (best is None or n > best[0]):
                best = (n, v)
        return best[1] if best else None

    def _suf(self, v, pos_id: str) -> str:
        """Морфема для части речи: точная (suffixes) или общая (suffix)."""
        if pos_id in v.suffixes:
            return v.suffixes[pos_id]
        return v.suffix

    def _apply_phon_rules(self, stem: str) -> str:
        """Применяет фонологические правила (палатализацию) к концу основы."""
        for p in self._s.lang.morphology.morph_processes:
            if p.process_type == "palatalization" and "→" in p.rule:
                old, new = [x.strip() for x in p.rule.split("→", 1)]
                if old and stem.endswith(old):
                    return stem[:-len(old)] + new
        return stem

    def _inflect_verb(self, conword: str, subj_pn) -> str:
        """Спряжение: основа → фонологические правила → суффиксы лица/числа."""
        person, number = subj_pn
        cats = {g.cat_type: g for g in self._s.lang.morphology.gram_categories}
        stem = conword
        for inf in ("ть", "ти", "чь", "en", "er"):
            if stem.endswith(inf) and len(stem) > len(inf):
                stem = stem[:-len(inf)]
                break
        # тематическая гласная 2-го спряжения (е/и) выпадает перед окончанием
        if stem and stem[-1] in "еи":
            stem = stem[:-1]
        stem = self._apply_phon_rules(stem)

        suffix = ""
        ncat = cats.get("number")
        if ncat and number == "pl":
            v = next((x for x in ncat.values if x.abbr == "pl"), None)
            if v:
                suffix += self._suf(v, "verb")
        pcat = cats.get("person")
        if pcat:
            v = next((x for x in pcat.values if x.abbr == str(person)), None)
            if v:
                suffix += self._suf(v, "verb")
        # орфография: после шипящих пишем у/а, а не ю/я
        if suffix.startswith("ю") and stem and stem[-1] in "жшчщ":
            suffix = "у" + suffix[1:]
        if suffix.startswith("я") and stem and stem[-1] in "жшчщ":
            suffix = "а" + suffix[1:]
        return stem + suffix

    def _apply_morph(self, word: str, morph: str) -> str:
        """Морфема с '-' — окончание: заменяет конечную гласную или добавляется к согласной основе."""
        if not morph:
            return word
        if morph.startswith("-"):
            m = morph[1:]
            if word and word[-1] in "аеёиоуыэюя":
                return word[:-1] + m
            # беглая гласная: -ок/-ец → выпадает перед окончанием
            for suf in ("ок", "ец"):
                if word.endswith(suf) and len(word) > len(suf) + 1:
                    word = word[:-len(suf)] + suf[-1]
                    break
            return word + m
        return word + morph

    def _inflect_noun(self, w) -> str:
        """Склонение существительного в винительный падеж по роду и одушевлённости."""
        conword = w.conword
        gender = w.gender
        animacy = w.animacy
        cats = {g.cat_type: g for g in self._s.lang.morphology.gram_categories}
        case = cats.get("case")
        if not case:
            return conword
        acc = next((x for x in case.values if x.abbr == "acc"), None)
        if acc:
            # 1-е склонение (жен./муж. род на -а/-я): вин. = -у/-ю
            if conword.endswith(("а", "я")) and gender in ("f", "m"):
                return self._apply_morph(conword, self._suf(acc, "noun"))
            # одушевлённый мужской род (на согласную): вин. = род. падеж
            if gender == "m" and animacy == "anim":
                gen = next((x for x in case.values if x.abbr == "gen"), None)
                if gen:
                    return self._apply_morph(conword, self._suf(gen, "noun"))
        # муж./ср. неодуш. (и 3-е склонение на -ь): вин. = им.
        return conword

    def _apply_order(self, seq):
        """Перемещает глаголы согласно базовому порядку слов."""
        order = (self._s.lang.syntax.basic_order or "SVO").upper()
        words = [t for t in seq if _WORD_RE.fullmatch(t[0])]
        verbs = [i for i, t in enumerate(words) if t[1] == "verb"]

        if order == "SOV" and verbs:
            nonverbs = [t for i, t in enumerate(words) if i not in set(verbs)]
            moved = [words[i] for i in verbs]
            new_words = nonverbs + moved
        elif order == "VSO" and verbs:
            moved = [words[i] for i in verbs]
            nonverbs = [t for i, t in enumerate(words) if i not in set(verbs)]
            new_words = moved + nonverbs
        else:
            new_words = words

        # возвращаем в общий поток с пунктуацией
        out = []
        wi = 0
        for t in seq:
            if not _WORD_RE.fullmatch(t[0]):
                out.append(t)
            else:
                if wi < len(new_words):
                    out.append(new_words[wi])
                    wi += 1
        return out

    def _copy(self):
        text = self._output.toPlainText().strip()
        if text:
            QApplication.clipboard().setText(text)

    def _clear(self):
        self._input.clear()
        self._output.clear()
        self._result_info.setText("")
        self._breakdown.setRowCount(0)
