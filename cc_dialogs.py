# -*- coding: utf-8 -*-
"""cc_dialogs.py - small dialogs: new project, settings, project check, help."""
import os

from PySide6.QtCore import QRegularExpression, Qt, Signal
from PySide6.QtGui import QColor, QRegularExpressionValidator
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDialog,
                               QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout,
                               QHeaderView, QLabel, QLineEdit, QPushButton, QSpinBox,
                               QTableWidget, QTableWidgetItem, QTextBrowser, QVBoxLayout)

import cc_core as C
import cc_i18n as I18N
from cc_i18n import S


def _folder_row(edit, parent):
    """(layout, button): a line edit with a 'Browse...' button next to it."""
    btn = QPushButton(S('browse'), parent)
    row = QHBoxLayout()
    row.addWidget(edit, 1)
    row.addWidget(btn)
    return row, btn


class NewProjectDialog(QDialog):
    def __init__(self, parent, parent_dir, english_dir):
        super().__init__(parent)
        self.setWindowTitle(S('new_title'))
        self.setMinimumWidth(580)
        self.english_dir = english_dir

        self.ed_lang = QLineEdit()
        self.ed_lang.setPlaceholderText('german')
        self.ed_lang.setValidator(QRegularExpressionValidator(
            QRegularExpression('[A-Za-z][A-Za-z0-9_]*'), self))
        self.ed_lang.textChanged.connect(self._on_lang_text)

        self.ed_dir = QLineEdit(parent_dir)
        self.ed_dir.textChanged.connect(self._validate)
        row, btn = _folder_row(self.ed_dir, self)
        btn.clicked.connect(lambda *_: self._browse())

        form = QFormLayout()
        form.addRow(S('new_lang'), self.ed_lang)
        form.addRow(S('new_folder'), row)

        self.lbl_base = QLabel(S('new_base', english_dir))
        self.lbl_base.setWordWrap(True)
        self.lbl_info = QLabel()
        self.lbl_info.setWordWrap(True)

        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                        QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(S('create'))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(S('cancel'))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        lay = QVBoxLayout(self)
        lay.addWidget(QLabel(S('new_hint')))
        lay.addLayout(form)
        lay.addWidget(self.lbl_base)
        lay.addWidget(self.lbl_info)
        lay.addWidget(self.buttons)
        self._validate()

    def _on_lang_text(self, text):
        low = text.lower()
        if low != text:
            self.ed_lang.blockSignals(True)
            self.ed_lang.setText(low)
            self.ed_lang.blockSignals(False)
        self._validate()

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, S('new_folder'), self.ed_dir.text())
        if d:
            self.ed_dir.setText(d)

    def values(self):
        return self.ed_lang.text().strip().lower(), self.ed_dir.text().strip()

    def _validate(self, *_):
        lang, folder = self.values()
        ok = True
        msg = ''
        if not os.path.isdir(os.path.join(self.english_dir, 'cc', 'english')):
            ok, msg = False, S('new_err_base')
        elif not lang:
            ok = False
        elif not C.LANG_CODE_RE.match(lang):
            ok, msg = False, S('new_err_lang')
        elif not folder:
            ok = False
        else:
            dest = os.path.join(folder, lang)
            if os.path.isdir(dest) and os.listdir(dest):
                ok, msg = False, S('new_err_exists', dest)
            else:
                msg = S('new_will_create', os.path.join(dest, 'cc', lang),
                        os.path.join(dest, 'strings', lang + '_cc.lang'))
        self.lbl_info.setText(msg)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(ok)


class SettingsDialog(QDialog):
    def __init__(self, parent, limit, time_fmt, link, english_dir, ui_lang):
        super().__init__(parent)
        self.setWindowTitle(S('settings_title'))
        self.setMinimumWidth(560)

        self.sp_limit = QSpinBox()
        self.sp_limit.setRange(20, 2000)
        self.sp_limit.setValue(limit)
        self.sp_limit.setToolTip(S('set_limit_tip'))

        self.cb_fmt = QComboBox()
        self.cb_fmt.addItem(S('fmt_clock'), 'clock')
        self.cb_fmt.addItem(S('fmt_ms'), 'ms')
        self.cb_fmt.setCurrentIndex(0 if time_fmt == 'clock' else 1)

        self.chk_link = QCheckBox(S('set_link'))
        self.chk_link.setChecked(link)
        self.chk_link.setToolTip(S('tip_link_setting'))

        self.ed_eng = QLineEdit(english_dir)
        row, btn = _folder_row(self.ed_eng, self)
        btn.clicked.connect(lambda *_: self._browse())

        self.cb_ui = QComboBox()
        self.cb_ui.addItem(S('ui_auto'), 'auto')
        for code, label in I18N.LANGUAGES:
            self.cb_ui.addItem(label, code)
        i = self.cb_ui.findData(ui_lang)
        self.cb_ui.setCurrentIndex(i if i >= 0 else 0)

        form = QFormLayout()
        form.addRow(S('set_limit'), self.sp_limit)
        form.addRow(S('set_fmt'), self.cb_fmt)
        form.addRow('', self.chk_link)
        form.addRow(S('set_english'), row)
        form.addRow(S('set_ui'), self.cb_ui)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(S('ok'))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(S('cancel'))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(QLabel(S('set_restart')))
        lay.addWidget(buttons)

    def _browse(self):
        d = QFileDialog.getExistingDirectory(self, S('set_english'), self.ed_eng.text())
        if d:
            self.ed_eng.setText(d)

    def values(self):
        return {'limit': self.sp_limit.value(),
                'time_fmt': self.cb_fmt.currentData(),
                'link': self.chk_link.isChecked(),
                'english_dir': self.ed_eng.text().strip(),
                'ui_lang': self.cb_ui.currentData()}


class CheckDialog(QDialog):
    """Project check report. Double-click a row to jump to the section."""
    goto = Signal(str, str)        # level filename, key

    def __init__(self, parent, summary, rows):
        """rows: [(severity, text, level_filename, key)]"""
        super().__init__(parent)
        self.setWindowTitle(S('check_title'))
        self.resize(900, 520)
        lay = QVBoxLayout(self)
        lbl = QLabel(summary)
        lbl.setWordWrap(True)
        lay.addWidget(lbl)

        self.table = QTableWidget(len(rows), 4)
        self.table.setHorizontalHeaderLabels(['', S('check_level'), S('col_key'),
                                              S('check_message')])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        icons = {'error': ('✖', QColor(205, 30, 30)),
                 'warn': ('⚠', QColor(200, 130, 0)),
                 'info': ('ℹ', QColor(110, 110, 110))}
        for r, (sev, text, level, key) in enumerate(rows):
            sym, col = icons.get(sev, ('', QColor(0, 0, 0)))
            it0 = QTableWidgetItem(sym)
            it0.setForeground(col)
            it0.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(r, 0, it0)
            self.table.setItem(r, 1, QTableWidgetItem(level.replace(C.CC_EXT, '')))
            it_key = QTableWidgetItem(key)
            it_key.setData(Qt.ItemDataRole.UserRole, level)
            self.table.setItem(r, 2, it_key)
            self.table.setItem(r, 3, QTableWidgetItem(text))
        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(0, 30)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.cellDoubleClicked.connect(self._on_double)
        lay.addWidget(self.table, 1)
        lay.addWidget(QLabel(S('check_hint')))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(S('close'))
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        lay.addWidget(buttons)

    def _on_double(self, row, col):
        it = self.table.item(row, 2)
        if it is None:
            return
        self.goto.emit(it.data(Qt.ItemDataRole.UserRole) or '', it.text())


class HelpDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(S('help_title'))
        self.resize(720, 640)
        lay = QVBoxLayout(self)
        view = QTextBrowser()
        view.setOpenExternalLinks(False)
        view.setHtml(S('help_html'))
        lay.addWidget(view)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(S('close'))
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        lay.addWidget(buttons)
