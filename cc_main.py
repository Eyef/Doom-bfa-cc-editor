# -*- coding: utf-8 -*-
"""cc_main.py - main window of the Doom BFA subtitle editor."""
import os
import time

from PySide6.QtCore import QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QBrush, QColor, QKeySequence, QTextCursor
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QDialog, QFileDialog,
                               QFrame, QGridLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QMainWindow, QMenu, QMessageBox,
                               QPlainTextEdit, QPushButton, QSplitter, QStackedWidget,
                               QToolBar, QVBoxLayout, QWidget)

import cc_core as C
import cc_dialogs as D
import cc_i18n as I18N
import cc_models as M
from cc_i18n import S

OTHER = '__other__'                      # pseudo level: lang keys without ccscript sections
ORG, APP = 'DoomBFA', 'SubtitleEditor'
ROLE = Qt.ItemDataRole.UserRole


# ---------------------------------------------------------------------------
# bottom pane
# ---------------------------------------------------------------------------

class OneLineEdit(QPlainTextEdit):
    """Multi-line looking editor for one single-line value (Enter = next row)."""
    def __init__(self, on_submit):
        super().__init__()
        self._on_submit = on_submit

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and \
                not (e.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self._on_submit()
            return
        super().keyPressEvent(e)

    def insertFromMimeData(self, source):
        if source.hasText():
            self.insertPlainText(' '.join(source.text().splitlines()))


class DetailPane(QFrame):
    """Full English text, the translation in a wrapped editor and a live character counter."""

    def __init__(self, on_text, on_submit):
        super().__init__()
        self._silent = False
        self._on_text = on_text
        self._limit = None
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.lbl_head = QLabel()
        self.lbl_head.setStyleSheet('font-weight:bold')
        self.lbl_eng_t = QLabel(S('detail_eng'))
        self.lbl_eng = QLabel()
        self.lbl_eng.setWordWrap(True)
        self.lbl_eng.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.lbl_eng.setStyleSheet('color:#707070')
        self.lbl_tr_t = QLabel(S('detail_tr'))
        self.edit = OneLineEdit(on_submit)
        self.edit.setFixedHeight(62)
        self.edit.textChanged.connect(self._changed)
        self.lbl_count = QLabel()

        g = QGridLayout(self)
        g.setContentsMargins(8, 6, 8, 6)
        g.addWidget(self.lbl_head, 0, 0, 1, 3)
        g.addWidget(self.lbl_eng_t, 1, 0, Qt.AlignmentFlag.AlignTop)
        g.addWidget(self.lbl_eng, 1, 1, 1, 2)
        g.addWidget(self.lbl_tr_t, 2, 0, Qt.AlignmentFlag.AlignTop)
        g.addWidget(self.edit, 2, 1)
        g.addWidget(self.lbl_count, 2, 2, Qt.AlignmentFlag.AlignTop)
        g.setColumnStretch(1, 1)
        self.clear()

    def clear(self):
        self.show_row('', '', '', None, False)

    def show_row(self, head, eng, text, limit, enabled=True):
        self._limit = limit
        self.lbl_head.setText(head)
        self.lbl_eng.setText(eng)
        self.edit.setEnabled(enabled)
        self.set_text_silent(text)
        self.edit.moveCursor(QTextCursor.MoveOperation.End)

    def set_text_silent(self, text):
        self._silent = True
        if self.edit.toPlainText() != text:
            self.edit.setPlainText(text)
        self._silent = False
        self.update_counter(len(text))

    def update_counter(self, n):
        if self._limit is None:
            self.lbl_count.setText(S('count_plain', n) if n else '')
            self.lbl_count.setStyleSheet('')
            return
        over = n > self._limit
        self.lbl_count.setText(('● ' if over else '') + S('count_limit', n, self._limit))
        self.lbl_count.setStyleSheet('color:#cd1e1e;font-weight:bold' if over else 'color:#707070')

    def _changed(self):
        text = self.edit.toPlainText()
        self.update_counter(len(text))
        if not self._silent:
            self._on_text(text)


# ---------------------------------------------------------------------------
# main window
# ---------------------------------------------------------------------------

class MainWindow(QMainWindow):
    def __init__(self, base_dir):
        super().__init__()
        self.base_dir = base_dir
        self.settings = QSettings(ORG, APP)
        self.ctx = M.Ctx()
        self.project = None
        self.mode = 'none'                     # 'none' | 'sections' | 'other'
        self._ref_cache = (None, None)
        self._load_settings()

        self.sec_model = M.SectionModel(self.ctx)
        self.sec_proxy = M.FilterProxy(self)
        self.sec_proxy.setSourceModel(self.sec_model)
        self.lang_model = M.LangKeyModel(self.ctx)
        self.lang_proxy = M.FilterProxy(self)
        self.lang_proxy.setSourceModel(self.lang_model)
        for m in (self.sec_model, self.lang_model):
            m.error.connect(self._show_error)
            m.changed.connect(self._on_cell_changed)

        self._build_ui()
        self._build_actions()
        self._build_menus()
        self._build_toolbar()
        self.statusBar().addPermanentWidget(self.lbl_progress)
        self.resize(1480, 860)
        geo = self.settings.value('geometry')
        if geo is not None:
            self.restoreGeometry(geo)
        self.set_mode('none')
        self.update_title()
        self.update_actions()

    # ------------------------------------------------------------------ settings
    def _load_settings(self):
        st = self.settings
        self.ctx.limit = st.value('limit', 155, type=int)
        self.ctx.time_fmt = st.value('time_fmt', 'clock', type=str)
        self.ctx.link = st.value('link', True, type=bool)
        # The bundled base lives in a temporary folder when running as a one-file .exe
        # (it changes on every launch), so it is never stored - only a user override is.
        self.default_english = os.path.join(self.base_dir, 'english_base')
        saved = st.value('english_dir', '', type=str)
        ok = bool(saved) and os.path.isdir(os.path.join(saved, 'cc', 'english'))
        self.english_dir = saved if ok else self.default_english
        docs = os.path.join(os.path.expanduser('~'), 'Documents', 'DoomBFA-subtitles')
        self.projects_dir = st.value('projects_dir', docs, type=str) or docs

    def _save_settings(self):
        st = self.settings
        st.setValue('limit', self.ctx.limit)
        st.setValue('time_fmt', self.ctx.time_fmt)
        st.setValue('link', self.ctx.link)
        st.setValue('english_dir', '' if self.english_dir == self.default_english
                    else self.english_dir)
        st.setValue('projects_dir', self.projects_dir)
        st.setValue('geometry', self.saveGeometry())

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        # left: levels
        self.level_list = QListWidget()
        self.level_list.setMinimumWidth(190)
        self.level_list.currentItemChanged.connect(self._on_level_changed)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(4, 4, 0, 4)
        ll.addWidget(QLabel(S('levels')))
        ll.addWidget(self.level_list, 1)

        # right: filter bar + tables + detail pane
        self.lbl_level = QLabel()
        self.lbl_level.setStyleSheet('font-weight:bold;font-size:11pt')
        self.search = QLineEdit()
        self.search.setPlaceholderText(S('filter_placeholder'))
        self.search.setClearButtonEnabled(True)
        self.cb_empty = QCheckBox(S('cb_empty'))
        self.cb_long = QCheckBox(S('cb_long'))
        self.cb_time = QCheckBox(S('cb_time'))
        self.cb_time.setToolTip(S('cb_time_tip'))
        self._filter_timer = QTimer(self)
        self._filter_timer.setSingleShot(True)
        self._filter_timer.setInterval(200)
        self._filter_timer.timeout.connect(self.apply_filter)
        self.search.textChanged.connect(lambda *_: self._filter_timer.start())
        for cb in (self.cb_empty, self.cb_long, self.cb_time):
            cb.toggled.connect(lambda *_: self.apply_filter())
        bar = QHBoxLayout()
        bar.addWidget(self.search, 1)
        bar.addWidget(self.cb_empty)
        bar.addWidget(self.cb_long)
        bar.addWidget(self.cb_time)

        # section table
        self.sec_view = M.EditTableView(flow_cols=(M.COL_TIME, M.COL_TEXT))
        self.sec_view.setModel(self.sec_proxy)
        for c, w in enumerate(M.SECTION_WIDTHS):
            self.sec_view.setColumnWidth(c, w)
        self.sec_view.setItemDelegateForColumn(M.COL_PRIO, M.PriorityDelegate(self.sec_view))
        self.sec_delegate = M.LiveLineDelegate(self.sec_view)
        self.sec_view.setItemDelegateForColumn(M.COL_TEXT, self.sec_delegate)
        self.sec_delegate.live.connect(self._on_live_text)
        self.sec_view.doubleClicked.connect(self._on_sec_double_click)
        self.sec_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.sec_view.customContextMenuRequested.connect(self._sec_context_menu)
        self.sec_view.selectionModel().currentChanged.connect(self._on_current_changed)

        # other-keys table
        self.lang_view = M.EditTableView(flow_cols=(M.LK_TEXT,))
        self.lang_view.setModel(self.lang_proxy)
        for c, w in enumerate(M.LANG_WIDTHS):
            self.lang_view.setColumnWidth(c, w)
        self.lang_delegate = M.LiveLineDelegate(self.lang_view)
        self.lang_view.setItemDelegateForColumn(M.LK_TEXT, self.lang_delegate)
        self.lang_delegate.live.connect(self._on_live_text)
        self.lang_view.selectionModel().currentChanged.connect(self._on_current_changed)

        # welcome page
        self.welcome = QWidget()
        wl = QVBoxLayout(self.welcome)
        wl.addStretch(1)
        lbl = QLabel(S('welcome'))
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setWordWrap(True)
        wl.addWidget(lbl)
        row = QHBoxLayout()
        row.addStretch(1)
        b1 = QPushButton(S('act_new'))
        b2 = QPushButton(S('act_open'))
        b1.clicked.connect(lambda *_: self.new_project())
        b2.clicked.connect(lambda *_: self.open_project_dialog())
        row.addWidget(b1)
        row.addWidget(b2)
        row.addStretch(1)
        wl.addLayout(row)
        wl.addStretch(2)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.welcome)
        self.stack.addWidget(self.sec_view)
        self.stack.addWidget(self.lang_view)

        self.detail = DetailPane(self._on_pane_text, self._on_pane_submit)

        table_box = QWidget()
        tl = QVBoxLayout(table_box)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.addWidget(self.lbl_level)
        tl.addLayout(bar)
        tl.addWidget(self.stack, 1)

        right = QSplitter(Qt.Orientation.Vertical)
        right.addWidget(table_box)
        right.addWidget(self.detail)
        right.setStretchFactor(0, 1)
        right.setStretchFactor(1, 0)
        right.setCollapsible(0, False)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(1, 1)
        split.setSizes([240, 1240])
        split.setCollapsible(1, False)
        self.setCentralWidget(split)

        self.lbl_progress = QLabel()
        self.lbl_progress.setContentsMargins(0, 0, 8, 0)

    def _act(self, text, slot, shortcut=None, tip=None, checkable=False):
        a = QAction(text, self)
        if shortcut:
            a.setShortcut(QKeySequence(shortcut))
        if tip:
            a.setToolTip(tip)
            a.setStatusTip(tip)
        a.setCheckable(checkable)
        if checkable:
            a.toggled.connect(lambda checked: slot(checked))
        else:
            a.triggered.connect(lambda *_: slot())
        return a

    def _build_actions(self):
        self.a_new = self._act(S('act_new'), self.new_project, 'Ctrl+N')
        self.a_open = self._act(S('act_open'), self.open_project_dialog, 'Ctrl+O')
        self.a_save = self._act(S('act_save'), self.save, 'Ctrl+S')
        self.a_quit = self._act(S('act_quit'), self.close, 'Ctrl+Q')
        self.a_undo = self._act(S('act_undo'), self.do_undo, 'Ctrl+Z')
        self.a_redo = self._act(S('act_redo'), self.do_redo, 'Ctrl+Y')
        self.a_ins_same = self._act(S('act_ins_same'), self.insert_same, 'Ctrl+Ins',
                                    S('tip_ins_same'))
        self.a_ins_new = self._act(S('act_ins_new'), self.insert_new, 'Ctrl+Shift+Ins',
                                   S('tip_ins_new'))
        self.a_delete = self._act(S('act_delete'), self.delete_section, 'Ctrl+Shift+Del',
                                  S('tip_delete'))
        self.a_color = self._act(S('act_color'), self.pick_color, None, S('tip_color_act'))
        self.a_next_empty = self._act(S('act_next_empty'), lambda: self.goto_next('empty'),
                                      'F3', S('tip_next_empty'))
        self.a_next_long = self._act(S('act_next_long'), lambda: self.goto_next('long'),
                                     'F4', S('tip_next_long'))
        self.a_find = self._act(S('act_find'), self.focus_search, 'Ctrl+F')
        self.a_link = self._act(S('act_link'), self.set_link, None, S('tip_link_setting'),
                                checkable=True)
        self.a_link.setChecked(self.ctx.link)
        self.a_check = self._act(S('act_check'), self.check_project, 'F7')
        self.a_settings = self._act(S('act_settings'), self.show_settings)
        self.a_help = self._act(S('act_help'), self.show_help, 'F1')
        self.a_about = self._act(S('act_about'), self.show_about)

        self.fmt_group = QActionGroup(self)
        self.a_fmt_clock = self._act(S('view_time_clock'),
                                     lambda c: self.set_time_fmt('clock') if c else None,
                                     checkable=True)
        self.a_fmt_ms = self._act(S('view_time_ms'),
                                  lambda c: self.set_time_fmt('ms') if c else None,
                                  checkable=True)
        for a in (self.a_fmt_clock, self.a_fmt_ms):
            self.fmt_group.addAction(a)
        (self.a_fmt_clock if self.ctx.time_fmt == 'clock' else self.a_fmt_ms).setChecked(True)

    def _build_menus(self):
        mb = self.menuBar()
        m = mb.addMenu(S('menu_file'))
        m.addAction(self.a_new)
        m.addAction(self.a_open)
        self.recent_menu = m.addMenu(S('act_recent'))
        self.recent_menu.aboutToShow.connect(self._fill_recent)
        m.addAction(self.a_save)
        m.addSeparator()
        m.addAction(self.a_quit)

        m = mb.addMenu(S('menu_edit'))
        for a in (self.a_undo, self.a_redo):
            m.addAction(a)
        m.addSeparator()
        for a in (self.a_ins_same, self.a_ins_new, self.a_delete, self.a_color):
            m.addAction(a)
        m.addSeparator()
        for a in (self.a_next_empty, self.a_next_long, self.a_find):
            m.addAction(a)

        m = mb.addMenu(S('menu_view'))
        m.addAction(self.a_fmt_clock)
        m.addAction(self.a_fmt_ms)
        m.addSeparator()
        cm = m.addMenu(S('view_columns'))
        for c, key in enumerate(M.SECTION_COLS):
            if c == M.COL_NUM:
                continue
            a = QAction(S(key), self)
            a.setCheckable(True)
            a.setChecked(True)
            a.toggled.connect(lambda checked, col=c: self.sec_view.setColumnHidden(col, not checked))
            cm.addAction(a)

        m = mb.addMenu(S('menu_tools'))
        m.addAction(self.a_link)
        m.addAction(self.a_check)
        m.addSeparator()
        m.addAction(self.a_settings)

        m = mb.addMenu(S('menu_help'))
        m.addAction(self.a_help)
        m.addAction(self.a_about)

    def _build_toolbar(self):
        tb = QToolBar(S('toolbar'), self)
        tb.setObjectName('main_toolbar')
        tb.setMovable(False)
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.addToolBar(tb)
        for a in (self.a_new, self.a_open, self.a_save):
            tb.addAction(a)
        tb.addSeparator()
        for a in (self.a_ins_same, self.a_ins_new, self.a_delete):
            tb.addAction(a)
        tb.addSeparator()
        for a in (self.a_undo, self.a_redo):
            tb.addAction(a)
        tb.addSeparator()
        for a in (self.a_next_empty, self.a_next_long):
            tb.addAction(a)
        tb.addSeparator()
        tb.addAction(self.a_link)

    # ------------------------------------------------------------------ modes / state
    def set_mode(self, mode):
        self.mode = mode
        if mode == 'none':
            self.stack.setCurrentWidget(self.welcome)
        elif mode == 'sections':
            self.stack.setCurrentWidget(self.sec_view)
        else:
            self.stack.setCurrentWidget(self.lang_view)
        self.cb_long.setVisible(mode == 'sections')
        self.cb_time.setVisible(mode == 'sections')
        self.search.setEnabled(mode != 'none')
        self.cb_empty.setEnabled(mode != 'none')
        self.update_actions()

    def update_actions(self):
        p = self.project
        sec = self.mode == 'sections'
        self.a_save.setEnabled(p is not None)
        self.a_undo.setEnabled(bool(p and p.can_undo()))
        self.a_redo.setEnabled(bool(p and p.can_redo()))
        for a in (self.a_ins_same, self.a_ins_new, self.a_delete, self.a_color):
            a.setEnabled(sec)
        for a in (self.a_next_empty, self.a_next_long, self.a_find, self.a_check):
            a.setEnabled(p is not None)

    def update_title(self):
        t = S('app_title')
        if self.project is not None:
            t += ' — %s' % self.project.lang
            if self.project.dirty:
                t += ' *'
        self.setWindowTitle(t)

    def _view(self):
        return self.lang_view if self.mode == 'other' else self.sec_view

    def _proxy(self):
        return self.lang_proxy if self.mode == 'other' else self.sec_proxy

    def _model(self):
        return self.lang_model if self.mode == 'other' else self.sec_model

    def _show_error(self, msg):
        QTimer.singleShot(0, lambda: QMessageBox.warning(self, S('app_title'), msg))

    # ------------------------------------------------------------------ current row
    def _current_source_row(self):
        idx = self._view().currentIndex()
        if not idx.isValid():
            return -1
        return self._proxy().mapToSource(idx).row()

    def _current_section(self):
        """-> (level, section) or None (sections mode only)."""
        if self.mode != 'sections':
            return None
        sec = self.sec_model.section(self._current_source_row())
        return (self.sec_model.level, sec) if sec is not None else None

    def _current_key(self):
        row = self._current_source_row()
        if row < 0:
            return None
        if self.mode == 'sections':
            sec = self.sec_model.section(row)
            return sec.key if sec is not None else None
        if self.mode == 'other':
            return self.lang_model.key_at(row)
        return None

    # ------------------------------------------------------------------ level list
    def _level_text(self, lv):
        total, done, over = self.project.level_stats(lv, self.ctx.limit)
        name = lv.title + (' ★' if lv.filename == C.GENERIC else '')
        return '%s   %d/%d%s' % (name, done, total, '  ●' if over else ''), total, done, over

    def rebuild_level_list(self, select=None):
        self.level_list.blockSignals(True)
        self.level_list.clear()
        if self.project is not None:
            for lv in self.project.levels.values():
                item = QListWidgetItem('')
                item.setData(ROLE, lv.filename)
                self.level_list.addItem(item)
            item = QListWidgetItem('')
            item.setData(ROLE, OTHER)
            self.level_list.addItem(item)
        self.level_list.blockSignals(False)
        self.refresh_stats()
        if self.level_list.count():
            row = 0
            if select:
                for i in range(self.level_list.count()):
                    if self.level_list.item(i).data(ROLE) == select:
                        row = i
                        break
            self.level_list.setCurrentRow(row)          # fires _on_level_changed

    def refresh_stats(self):
        p = self.project
        if p is None:
            self.lbl_progress.setText('')
            return
        grey = QBrush(QColor(120, 120, 120))
        green = QBrush(QColor(40, 140, 60))
        red = QBrush(QColor(200, 40, 40))
        for i in range(self.level_list.count()):
            item = self.level_list.item(i)
            name = item.data(ROLE)
            if name == OTHER:
                unb = p.unbound_keys()
                done = sum(1 for k in unb if p.text(k).strip())
                text = '%s   %d/%d' % (S('other_keys'), done, len(unb))
                total, over = len(unb), 0
            else:
                text, total, done, over = self._level_text(p.levels[name])
            if item.text() != text:
                item.setText(text)
            if over:
                item.setForeground(red)
            elif total and done == total:
                item.setForeground(green)
            elif done == 0:
                item.setForeground(grey)
            else:
                item.setData(Qt.ItemDataRole.ForegroundRole, None)
        total, done = p.overall()
        pct = 100.0 * done / total if total else 0.0
        self.lbl_progress.setText(S('progress', done, total, pct))
        cur = self.level_list.currentItem()
        if cur is not None:
            self.lbl_level.setText(cur.text())
        self.update_title()
        self.update_actions()

    def select_place(self, name):
        for i in range(self.level_list.count()):
            if self.level_list.item(i).data(ROLE) == name:
                if self.level_list.currentRow() != i:
                    self.level_list.setCurrentRow(i)
                return True
        return False

    def _on_level_changed(self, cur, prev):
        if cur is None or self.project is None:
            return
        name = cur.data(ROLE)
        if name == OTHER:
            self.set_mode('other')
            self.lang_model.refresh()
        else:
            self.set_mode('sections')
            self.sec_model.set_level(self.project.levels[name])
        self.lbl_level.setText(cur.text())
        self.apply_filter()
        v = self._view()
        if v.model().rowCount():
            v.goto_cell(0, M.COL_TEXT if self.mode == 'sections' else M.LK_TEXT)
        self.update_detail()

    # ------------------------------------------------------------------ filter
    def current_spec(self):
        return M.FilterSpec(self.search.text(), self.cb_empty.isChecked(),
                            self.cb_long.isChecked() and self.mode == 'sections',
                            self.cb_time.isChecked() and self.mode == 'sections')

    def apply_filter(self):
        spec = self.current_spec()
        self._proxy().set_spec(spec)

    def _clear_filters(self):
        self.search.blockSignals(True)
        self.search.clear()
        self.search.blockSignals(False)
        for cb in (self.cb_empty, self.cb_long, self.cb_time):
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)
        self.apply_filter()

    def focus_search(self):
        self.search.setFocus()
        self.search.selectAll()

    # ------------------------------------------------------------------ detail pane
    def update_detail(self):
        key = self._current_key()
        p = self.project
        if key is None or p is None:
            self.detail.clear()
            return
        eng = p.ref.text(key) if p.ref is not None else ''
        if self.mode == 'sections':
            cur = self._current_section()
            head = '%s    •    %s' % (key, cur[1].name)
            self.detail.show_row(head, eng, p.text(key), self.ctx.limit)
        else:
            self.detail.show_row(key, eng, p.text(key), None)

    def _on_current_changed(self, cur, prev):
        self.update_detail()

    def _on_live_text(self, text):
        self.detail.set_text_silent(text)

    def _on_pane_text(self, text):
        key = self._current_key()
        if key is None or self.project is None:
            return
        self.project.set_text(key, text)
        self._model().touch()
        self.refresh_stats()

    def _on_pane_submit(self):
        v = self._view()
        row = v.currentIndex().row()
        col = v.currentIndex().column()
        if v.goto_cell(row + 1, col if col >= 0 else 0):
            self.detail.edit.setFocus()

    def _on_cell_changed(self):
        self.refresh_stats()
        self.update_detail()

    # ------------------------------------------------------------------ project IO
    def maybe_save(self):
        if self.project is None or not self.project.dirty:
            return True
        r = QMessageBox.question(
            self, S('app_title'), S('ask_save'),
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.Save)
        if r == QMessageBox.StandardButton.Save:
            return self.save()
        return r == QMessageBox.StandardButton.Discard

    def save(self):
        if self.project is None:
            return True
        try:
            written = self.project.save()
        except Exception as e:                       # disk full, read-only folder, ...
            QMessageBox.critical(self, S('app_title'), S('err_save', str(e)))
            return False
        self.statusBar().showMessage(S('status_saved', len(written),
                                       time.strftime('%H:%M:%S')), 8000)
        self.update_title()
        return True

    def closeEvent(self, ev):
        if self.maybe_save():
            self._save_settings()
            ev.accept()
        else:
            ev.ignore()

    def _english_reference(self):
        d = self.english_dir
        if self._ref_cache[0] == d and self._ref_cache[1] is not None:
            return self._ref_cache[1]
        if not os.path.isdir(os.path.join(d, 'cc', 'english')):
            return None
        try:
            ref = C.load_english(d).ref
        except Exception:
            return None
        self._ref_cache = (d, ref)
        return ref

    def new_project(self):
        if not self.maybe_save():
            return
        if self._english_reference() is None:
            QMessageBox.warning(self, S('app_title'), S('new_err_base'))
            return
        dlg = D.NewProjectDialog(self, self.projects_dir, self.english_dir)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        lang, parent = dlg.values()
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            proj = C.create_project(self.english_dir, parent, lang)
        except FileExistsError:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, S('app_title'), S('new_err_exists', os.path.join(parent, lang)))
            return
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, S('app_title'), S('err_create', str(e)))
            return
        QApplication.restoreOverrideCursor()
        self.projects_dir = parent
        proj.ref = self._english_reference()
        self._set_project(proj)
        self._add_recent(proj.folder, proj.lang)
        self.statusBar().showMessage(S('status_created', proj.folder), 15000)

    def open_project_dialog(self):
        start = self.project.folder if self.project is not None else self.projects_dir
        d = QFileDialog.getExistingDirectory(self, S('open_title'), start)
        if d:
            self.open_path(d)

    def open_path(self, path):
        found = C.find_projects(path)
        if not found:
            QMessageBox.warning(self, S('app_title'), S('err_no_project', path))
            return
        if len(found) == 1:
            lang, folder = found[0]
        else:
            labels = ['%s   (%s)' % (l, f) for l, f in found]
            item, ok = QInputDialog.getItem(self, S('open_title'), S('open_choose'), labels, 0, False)
            if not ok:
                return
            lang, folder = found[labels.index(item)]
        self.open_project(folder, lang)

    def open_project(self, folder, lang):
        if not self.maybe_save():
            return
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            proj = C.Project.open(folder, lang)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, S('app_title'), S('err_open', str(e)))
            return
        QApplication.restoreOverrideCursor()
        proj.ref = self._english_reference() if lang != 'english' else None
        self._set_project(proj)
        self._add_recent(folder, lang)
        if proj.warnings:
            self.statusBar().showMessage(S('status_warnings', len(proj.warnings)), 15000)
        else:
            self.statusBar().showMessage(S('status_opened', folder), 8000)

    def _set_project(self, proj):
        self.project = proj
        self.ctx.project = proj
        self.sec_model.set_level(None)
        self._clear_filters()
        self.lang_model.refresh()
        self.rebuild_level_list()
        self.update_title()
        self.update_actions()

    # ------------------------------------------------------------------ recent
    def _add_recent(self, folder, lang):
        items = [x for x in self.settings.value('recent', [], type=list) if x]
        entry = '%s|%s' % (lang, os.path.abspath(folder))
        items = [x for x in items if x != entry]
        items.insert(0, entry)
        self.settings.setValue('recent', items[:8])

    def _fill_recent(self):
        self.recent_menu.clear()
        items = [x for x in self.settings.value('recent', [], type=list) if x]
        if not items:
            a = self.recent_menu.addAction(S('recent_none'))
            a.setEnabled(False)
            return
        for entry in items:
            lang, _, folder = entry.partition('|')
            a = self.recent_menu.addAction('%s   (%s)' % (lang, folder))
            a.triggered.connect(lambda *_, f=folder, l=lang: self.open_project(f, l))

    # ------------------------------------------------------------------ editing actions
    def _after_structure(self, select=None, col=None, edit=False, keep_row=None):
        """The section list of the current level changed: reload and re-select."""
        self.sec_model.refresh()
        self.lang_model.refresh()
        self.refresh_stats()
        row = -1
        lv = self.sec_model.level
        if select is not None and lv is not None:
            row = lv.index_of(select)
        elif keep_row is not None and lv is not None and lv.sections:
            row = max(0, min(keep_row, len(lv.sections) - 1))
        if row >= 0:
            pidx = self.sec_proxy.mapFromSource(self.sec_model.index(row, 0))
            if pidx.isValid():
                self.sec_view.goto_cell(pidx.row(), M.COL_TEXT if col is None else col, edit)
        self.update_detail()

    def insert_same(self):
        cur = self._current_section()
        if cur is None:
            return
        lv, sec = cur
        new = self.project.insert_section(lv, sec, 'same', linked=self.ctx.link)
        self._after_structure(select=new, col=M.COL_TIME, edit=True)
        self.statusBar().showMessage(S('status_inserted', new.key), 8000)

    def insert_new(self):
        cur = self._current_section()
        if cur is None:
            return
        lv, sec = cur
        name, ok = QInputDialog.getText(self, S('ins_new_title'), S('ins_new_prompt'),
                                        QLineEdit.EchoMode.Normal, sec.name)
        name = name.strip()
        if not ok or not name:
            return
        new = self.project.insert_section(lv, sec, 'new', name=name, linked=self.ctx.link)
        self._after_structure(select=new, col=M.COL_TIME, edit=True)
        self.statusBar().showMessage(S('status_inserted', new.key), 8000)

    def delete_section(self):
        cur = self._current_section()
        if cur is None:
            return
        lv, sec = cur
        linked = self.ctx.link
        group = self.project.linked(lv, sec) if linked else [(lv, sec)]
        if len(group) > 1:
            places = ', '.join(sorted(set(l.title for l, _ in group)))
            box = QMessageBox(self)
            box.setIcon(QMessageBox.Icon.Question)
            box.setWindowTitle(S('del_title'))
            box.setText(S('del_linked', len(group) - 1, places))
            b_all = box.addButton(S('del_all', len(group)), QMessageBox.ButtonRole.AcceptRole)
            b_one = box.addButton(S('del_one'), QMessageBox.ButtonRole.DestructiveRole)
            box.addButton(S('cancel'), QMessageBox.ButtonRole.RejectRole)
            box.exec()
            clicked = box.clickedButton()
            if clicked is b_all:
                linked = True
            elif clicked is b_one:
                linked = False
            else:
                return
        row = lv.index_of(sec)
        n = self.project.delete_section(lv, sec, linked=linked)
        self._after_structure(keep_row=row)
        self.statusBar().showMessage(S('status_deleted', n), 8000)

    def pick_color(self):
        cur = self._current_section()
        if cur is None:
            return
        lv, sec = cur
        for i, c in enumerate(self.project.palette()[:16]):
            QColorDialog.setCustomColor(i, QColor(c[0], c[1], c[2]))
        old = list(sec.color)
        col = QColorDialog.getColor(QColor(old[0], old[1], old[2]), self, S('pick_color'))
        if not col.isValid():
            return
        new = [col.red(), col.green(), col.blue(), old[3]]
        if new == old:
            return
        self.project.set_color(lv, sec, new, linked=self.ctx.link)
        others = self.project.count_color(old)
        if others:
            r = QMessageBox.question(self, S('app_title'), S('recolor_all', others),
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No)
            if r == QMessageBox.StandardButton.Yes:
                self.project.replace_color_everywhere(old, new)
        self.sec_model.touch()
        self.refresh_stats()

    def _on_sec_double_click(self, index):
        if index.column() == M.COL_COLOR:
            self.pick_color()

    def _sec_context_menu(self, pos):
        idx = self.sec_view.indexAt(pos)
        if idx.isValid():
            self.sec_view.setCurrentIndex(idx)
        menu = QMenu(self)
        for a in (self.a_ins_same, self.a_ins_new, self.a_delete, self.a_color):
            menu.addAction(a)
        menu.addSeparator()
        key = self._current_key()
        act = menu.addAction(S('act_copy_key'))
        act.setEnabled(bool(key))
        act.triggered.connect(lambda *_: QApplication.clipboard().setText(key or ''))
        menu.exec(self.sec_view.viewport().mapToGlobal(pos))

    # ------------------------------------------------------------------ undo / redo
    def _history(self, fn):
        if self.project is None:
            return
        v = self._view()
        cur = v.currentIndex()
        row, col = cur.row(), cur.column()
        if fn() is None:
            return
        self.sec_model.refresh()
        self.lang_model.refresh()
        self.refresh_stats()
        if row >= 0:
            v.goto_cell(min(row, max(0, v.model().rowCount() - 1)), max(col, 0))
        self.update_detail()

    def do_undo(self):
        if self.project is not None:
            self._history(self.project.undo)

    def do_redo(self):
        if self.project is not None:
            self._history(self.project.redo)

    # ------------------------------------------------------------------ navigation
    def _current_place(self):
        cur = self.level_list.currentItem()
        return (cur.data(ROLE) if cur is not None else None), self._current_source_row()

    def goto_next(self, kind):
        """F3: next untranslated key, F4: next key longer than the limit (whole project)."""
        p = self.project
        if p is None:
            return
        limit = self.ctx.limit
        if kind == 'empty':
            def pred(k):
                return not p.text(k).strip()
        else:
            def pred(k):
                return len(p.text(k)) > limit
        places = [(lv.filename, [s.key for s in lv.sections]) for lv in p.levels.values()]
        if kind == 'empty':
            places.append((OTHER, p.unbound_keys()))
        names = [n for n, _ in places]
        cur_name, cur_row = self._current_place()
        start = names.index(cur_name) if cur_name in names else 0
        n = len(places)
        for step in range(n + 1):
            name, keys = places[(start + step) % n]
            if step == 0:
                rng = range(cur_row + 1, len(keys))
            elif step == n:
                rng = range(0, min(cur_row + 1, len(keys)))
            else:
                rng = range(len(keys))
            for r in rng:
                if pred(keys[r]):
                    self.jump_to(name, r)
                    return
        self.statusBar().showMessage(S('status_nothing_more_empty' if kind == 'empty'
                                       else 'status_nothing_more_long'), 6000)

    def jump_to(self, place, source_row, col=None):
        if not self.select_place(place):
            return
        v = self._view()
        pidx = self._proxy().mapFromSource(self._model().index(source_row, 0))
        if not pidx.isValid():                       # hidden by the filter: show everything
            self._clear_filters()
            pidx = self._proxy().mapFromSource(self._model().index(source_row, 0))
        if pidx.isValid():
            if col is None:
                col = M.COL_TEXT if self.mode == 'sections' else M.LK_TEXT
            v.goto_cell(pidx.row(), col)
            v.setFocus()

    def _goto_issue(self, level, key):
        p = self.project
        if level in p.levels:
            for i, s in enumerate(p.levels[level].sections):
                if s.key == key:
                    self.jump_to(level, i)
                    return
        unb = p.unbound_keys()
        if key in unb:
            self.jump_to(OTHER, unb.index(key))

    # ------------------------------------------------------------------ view / settings
    def set_time_fmt(self, fmt):
        self.ctx.time_fmt = fmt
        self.sec_model.touch()

    def set_link(self, on):
        self.ctx.link = bool(on)
        self.sec_model.touch()
        self.statusBar().showMessage(S('status_link_on' if on else 'status_link_off'), 6000)

    def show_settings(self):
        dlg = D.SettingsDialog(self, self.ctx.limit, self.ctx.time_fmt, self.ctx.link,
                               self.english_dir,
                               self.settings.value('ui_lang', 'auto', type=str))
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        v = dlg.values()
        self.ctx.limit = v['limit']
        self.ctx.time_fmt = v['time_fmt']
        self.ctx.link = v['link']
        self.a_link.setChecked(v['link'])
        (self.a_fmt_clock if v['time_fmt'] == 'clock' else self.a_fmt_ms).setChecked(True)
        new_eng = v['english_dir'] or self.default_english        # empty field = built-in base
        if new_eng != self.english_dir:
            self.english_dir = new_eng
            self._ref_cache = (None, None)
            if self.project is not None and self.project.lang != 'english':
                self.project.ref = self._english_reference()
        self.settings.setValue('ui_lang', v['ui_lang'])
        self._save_settings()
        self.sec_model.touch()
        self.lang_model.touch()
        self.refresh_stats()
        self.update_detail()

    def show_help(self):
        D.HelpDialog(self).exec()

    def show_about(self):
        QMessageBox.about(self, S('app_title'), S('about_text'))

    # ------------------------------------------------------------------ check
    def check_project(self):
        p = self.project
        if p is None:
            return
        issues = p.validate(self.ctx.limit)
        rows = []
        order = {'error': 0, 'warn': 1, 'info': 2}
        for sev, kind, level, key, detail in sorted(issues, key=lambda i: order[i[0]]):
            rows.append((sev, S('issue_' + kind, detail), level, key))
        total, done = p.overall()
        n_err = sum(1 for r in rows if r[0] == 'error')
        n_warn = sum(1 for r in rows if r[0] == 'warn')
        summary = S('check_summary', done, total, n_err, n_warn,
                    len(rows) - n_err - n_warn)
        dlg = D.CheckDialog(self, summary, rows)
        dlg.goto.connect(self._goto_issue)
        dlg.exec()
