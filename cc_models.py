# -*- coding: utf-8 -*-
"""
cc_models.py - Qt models, delegates and table views.

The tables are *virtual*: Qt only asks the model for the cells that are on screen,
so a 930-row level costs the same as a 20-row one and nothing is created per row.
(The first Tkinter version built ~11 widgets per row, which is what made it slow and
caused the stray widgets in the window corner.)
"""
import html

from PySide6.QtCore import (Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel,
                            Signal)
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import (QAbstractItemDelegate, QAbstractItemView, QLineEdit, QSpinBox,
                               QStyledItemDelegate, QTableView)

import cc_core as C
from cc_i18n import S

DISPLAY = Qt.ItemDataRole.DisplayRole
EDIT = Qt.ItemDataRole.EditRole
BACKGROUND = Qt.ItemDataRole.BackgroundRole
FOREGROUND = Qt.ItemDataRole.ForegroundRole
TOOLTIP = Qt.ItemDataRole.ToolTipRole
ALIGN = Qt.ItemDataRole.TextAlignmentRole
FONT = Qt.ItemDataRole.FontRole

# section table columns
(COL_NUM, COL_NAME, COL_COLOR, COL_PRIO, COL_TIME, COL_ETIME,
 COL_ENG, COL_TEXT, COL_LEN, COL_KEY, COL_LINK) = range(11)
SECTION_COLS = ('col_num', 'col_name', 'col_color', 'col_prio', 'col_time', 'col_etime',
                'col_eng', 'col_text', 'col_len', 'col_key', 'col_link')
SECTION_WIDTHS = (38, 210, 78, 58, 76, 76, 300, 380, 74, 175, 54)

# other-keys table columns
LK_KEY, LK_ENG, LK_TEXT, LK_LEN = range(4)
LANG_COLS = ('col_key', 'col_eng', 'col_text', 'col_len')
LANG_WIDTHS = (210, 420, 520, 60)

GREY = QColor(125, 125, 125)
RED = QColor(205, 30, 30)
AMBER = QColor(255, 236, 170)
BLACK = QColor(0, 0, 0)
WHITE = QColor(255, 255, 255)


class Ctx(object):
    """Shared state the models read (owned by the main window)."""

    def __init__(self):
        self.project = None
        self.limit = 155
        self.time_fmt = 'clock'
        self.link = True


class FilterSpec(object):
    def __init__(self, text='', only_empty=False, only_long=False, only_time_same=False):
        self.text = text.strip().lower()
        self.only_empty = only_empty
        self.only_long = only_long
        self.only_time_same = only_time_same

    def is_empty(self):
        return not (self.text or self.only_empty or self.only_long or self.only_time_same)


def _tip(text):
    if not text:
        return None
    return '<p style="white-space:pre-wrap">%s</p>' % html.escape(text)


def _contrast(rgb):
    lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
    return BLACK if lum > 140 else WHITE


# ---------------------------------------------------------------------------
# models
# ---------------------------------------------------------------------------

class _BaseModel(QAbstractTableModel):
    error = Signal(str)        # something the user typed was rejected
    changed = Signal()         # data changed through setData (cell editing)

    def __init__(self, ctx, columns):
        super().__init__()
        self.ctx = ctx
        self._columns = columns
        self._mono = QFont('Consolas')
        self._mono.setPointSize(9)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self._columns)

    def headerData(self, section, orientation, role=DISPLAY):
        if role == DISPLAY and orientation == Qt.Orientation.Horizontal:
            return S(self._columns[section])
        return None

    def refresh(self):
        self.beginResetModel()
        self._reload()
        self.endResetModel()

    def _reload(self):
        pass

    def touch(self):
        """Repaint everything visible (cheap) after data changed behind the model."""
        n = self.rowCount()
        if n:
            self.dataChanged.emit(self.index(0, 0), self.index(n - 1, self.columnCount() - 1))

    @property
    def project(self):
        return self.ctx.project

    def _ref_text(self, key):
        p = self.project
        return p.ref.text(key) if (p is not None and p.ref is not None) else ''


class SectionModel(_BaseModel):
    EDITABLE = (COL_NAME, COL_PRIO, COL_TIME, COL_TEXT, COL_KEY)
    CENTERED = (COL_NUM, COL_PRIO, COL_TIME, COL_ETIME, COL_LEN, COL_LINK, COL_COLOR)
    MUTED = (COL_NUM, COL_ETIME, COL_ENG, COL_KEY, COL_LINK)

    def __init__(self, ctx):
        super().__init__(ctx, SECTION_COLS)
        self.level = None

    def set_level(self, level):
        self.beginResetModel()
        self.level = level
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid() or self.level is None:
            return 0
        return len(self.level.sections)

    # -- helpers -------------------------------------------------------
    def section(self, row):
        if self.level is None or not (0 <= row < len(self.level.sections)):
            return None
        return self.level.sections[row]

    def _eng_time(self, sec):
        p = self.project
        if p is None or p.ref is None:
            return None
        return p.ref.time(self.level.filename, sec)

    def _time_unchanged(self, sec):
        t = self._eng_time(sec)
        return t is not None and sec.ms > 0 and t == sec.ms

    def _link_count(self, sec):
        return len(self.project.linked(self.level, sec)) - 1

    def _link_places(self, sec):
        names = []
        for lv, s in self.project.linked(self.level, sec):
            if s is not sec:
                names.append(lv.title)
        return names

    # -- Qt model API --------------------------------------------------
    def data(self, index, role=DISPLAY):
        if not index.isValid() or self.level is None or self.project is None:
            return None
        row, col = index.row(), index.column()
        sec = self.section(row)
        if sec is None:
            return None
        ctx = self.ctx

        if role == DISPLAY or role == EDIT:
            if col == COL_NUM:
                return row + 1
            if col == COL_NAME:
                return sec.name
            if col == COL_COLOR:
                return '#%02X%02X%02X' % tuple(sec.color[:3])
            if col == COL_PRIO:
                return sec.priority
            if col == COL_TIME:
                return C.format_time(sec.ms, ctx.time_fmt)
            if col == COL_ETIME:
                t = self._eng_time(sec)
                return '' if t is None else C.format_time(t, ctx.time_fmt)
            if col == COL_ENG:
                return self._ref_text(sec.key)
            if col == COL_TEXT:
                return self.project.text(sec.key)
            if col == COL_LEN:
                n = len(self.project.text(sec.key))
                if not n:
                    return ''
                return ('● ' if n > ctx.limit else '') + '%d/%d' % (n, ctx.limit)
            if col == COL_KEY:
                return sec.key
            if col == COL_LINK:
                n = self._link_count(sec)
                return ('↔ %d' % n) if n > 0 else ''
            return None

        if role == BACKGROUND:
            if col == COL_COLOR:
                return QBrush(QColor(sec.color[0], sec.color[1], sec.color[2]))
            if col == COL_TIME and self._time_unchanged(sec):
                return QBrush(AMBER)
            return None

        if role == FOREGROUND:
            if col == COL_COLOR:
                return _contrast(sec.color)
            if col == COL_TIME and self._time_unchanged(sec):
                return BLACK
            if col in (COL_TEXT, COL_LEN):
                if len(self.project.text(sec.key)) > ctx.limit:
                    return RED
            if col in self.MUTED:
                return GREY
            return None

        if role == ALIGN:
            if col in self.CENTERED:
                return Qt.AlignmentFlag.AlignCenter
            return Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft

        if role == FONT:
            if col == COL_KEY:
                return self._mono
            return None

        if role == TOOLTIP:
            if col == COL_ENG:
                return _tip(self._ref_text(sec.key))
            if col == COL_TEXT:
                return _tip(self.project.text(sec.key))
            if col == COL_NAME:
                return _tip(sec.name)
            if col == COL_COLOR:
                return S('tip_color', sec.color[0], sec.color[1], sec.color[2])
            if col == COL_TIME:
                if self._time_unchanged(sec):
                    return S('tip_time_same')
                return S('tip_time')
            if col == COL_LEN:
                return S('tip_len', ctx.limit)
            if col == COL_LINK:
                places = self._link_places(sec)
                return S('tip_link', ', '.join(places)) if places else None
            return None
        return None

    def flags(self, index):
        f = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
        if index.isValid() and index.column() in self.EDITABLE:
            f |= Qt.ItemFlag.ItemIsEditable
        return f

    def setData(self, index, value, role=EDIT):
        if role != EDIT or not index.isValid():
            return False
        sec = self.section(index.row())
        if sec is None or self.project is None:
            return False
        col = index.column()
        proj, lv, link = self.project, self.level, self.ctx.link
        if col == COL_NAME:
            name = str(value).strip()
            if not name or name == sec.name:
                return False
            proj.set_name(lv, sec, name)
        elif col == COL_PRIO:
            try:
                pr = max(0, min(1000, int(value)))
            except (TypeError, ValueError):
                return False
            if pr == sec.priority:
                return False
            proj.set_priority(lv, sec, pr, linked=link)
        elif col == COL_TIME:
            ms = C.parse_time(str(value))
            if ms is None:
                self.error.emit(S('err_time', str(value)))
                return False
            if ms == sec.ms:
                return False                  # nothing changed (never round a time)
            proj.set_ms(lv, sec, ms, linked=link)
        elif col == COL_TEXT:
            text = str(value)
            if text == proj.text(sec.key):
                return False
            proj.set_text(sec.key, text)
        elif col == COL_KEY:
            err = proj.rename_key(sec.key, str(value))
            if err:
                self.error.emit(S('err_key_' + err))
                return False
        else:
            return False
        self.touch()
        self.changed.emit()
        return True

    # -- filtering -----------------------------------------------------
    def row_matches(self, row, spec):
        sec = self.section(row)
        if sec is None:
            return False
        text = self.project.text(sec.key)
        if spec.only_empty and text.strip():
            return False
        if spec.only_long and len(text) <= self.ctx.limit:
            return False
        if spec.only_time_same and not self._time_unchanged(sec):
            return False
        if spec.text:
            hay = ' '.join((sec.name, sec.key, text, self._ref_text(sec.key))).lower()
            if spec.text not in hay:
                return False
        return True


class LangKeyModel(_BaseModel):
    """Lang keys that no ccscript section uses (weapons, enemies, sfx, ...)."""

    def __init__(self, ctx):
        super().__init__(ctx, LANG_COLS)
        self.keys = []

    def _reload(self):
        self.keys = self.project.unbound_keys() if self.project is not None else []

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.keys)

    def data(self, index, role=DISPLAY):
        if not index.isValid() or self.project is None:
            return None
        row, col = index.row(), index.column()
        if row >= len(self.keys):
            return None
        key = self.keys[row]
        if role == DISPLAY or role == EDIT:
            if col == LK_KEY:
                return key
            if col == LK_ENG:
                return self._ref_text(key)
            if col == LK_TEXT:
                return self.project.text(key)
            if col == LK_LEN:
                n = len(self.project.text(key))
                return str(n) if n else ''
        elif role == FOREGROUND:
            if col in (LK_KEY, LK_ENG, LK_LEN):
                return GREY
        elif role == FONT:
            if col == LK_KEY:
                return self._mono
        elif role == ALIGN:
            if col == LK_LEN:
                return Qt.AlignmentFlag.AlignCenter
            return Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        elif role == TOOLTIP:
            if col == LK_ENG:
                return _tip(self._ref_text(key))
            if col == LK_TEXT:
                return _tip(self.project.text(key))
        return None

    def flags(self, index):
        f = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
        if index.isValid() and index.column() == LK_TEXT:
            f |= Qt.ItemFlag.ItemIsEditable
        return f

    def setData(self, index, value, role=EDIT):
        if role != EDIT or not index.isValid() or index.column() != LK_TEXT:
            return False
        if index.row() >= len(self.keys):
            return False
        key = self.keys[index.row()]
        text = str(value)
        if text == self.project.text(key):
            return False
        self.project.set_text(key, text)
        self.touch()
        self.changed.emit()
        return True

    def key_at(self, row):
        return self.keys[row] if 0 <= row < len(self.keys) else None

    def row_matches(self, row, spec):
        key = self.key_at(row)
        if key is None:
            return False
        text = self.project.text(key)
        if spec.only_empty and text.strip():
            return False
        if spec.text:
            hay = ' '.join((key, text, self._ref_text(key))).lower()
            if spec.text not in hay:
                return False
        return True


class FilterProxy(QSortFilterProxyModel):
    """Row filter. Not dynamic: rows are re-filtered only when the filter changes or the
    level is reloaded, so a row never vanishes while the translator is typing in it."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.spec = None
        self.setDynamicSortFilter(False)

    def set_spec(self, spec):
        self.spec = None if (spec is None or spec.is_empty()) else spec
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row, source_parent):
        if self.spec is None:
            return True
        m = self.sourceModel()
        return m.row_matches(source_row, self.spec) if m is not None else True


# ---------------------------------------------------------------------------
# delegates
# ---------------------------------------------------------------------------

class PriorityDelegate(QStyledItemDelegate):
    def createEditor(self, parent, option, index):
        ed = QSpinBox(parent)
        ed.setRange(0, 1000)
        ed.setFrame(False)
        return ed

    def setEditorData(self, editor, index):
        try:
            editor.setValue(int(index.data(EDIT)))
        except (TypeError, ValueError):
            editor.setValue(0)

    def setModelData(self, editor, model, index):
        editor.interpretText()
        model.setData(index, editor.value(), EDIT)


class LiveLineDelegate(QStyledItemDelegate):
    """Plain line editor that reports what is typed (for the detail pane counter)."""
    live = Signal(str)

    def createEditor(self, parent, option, index):
        ed = QLineEdit(parent)
        ed.setFrame(False)
        ed.textEdited.connect(self.live.emit)
        return ed


# ---------------------------------------------------------------------------
# views
# ---------------------------------------------------------------------------

class EditTableView(QTableView):
    """Spreadsheet-like flow: Tab / Shift+Tab walk through `flow_cols` only, Enter commits
    and moves one row down (same column)."""

    def __init__(self, flow_cols=(), parent=None):
        super().__init__(parent)
        self.flow_cols = tuple(flow_cols)
        self.setAlternatingRowColors(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.setWordWrap(False)
        self.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked |
                             QAbstractItemView.EditTrigger.EditKeyPressed |
                             QAbstractItemView.EditTrigger.AnyKeyPressed)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(25)
        self.horizontalHeader().setHighlightSections(False)

    def goto_cell(self, row, col, edit=False):
        m = self.model()
        if m is None or not (0 <= row < m.rowCount()):
            return False
        idx = m.index(row, col)
        self.setCurrentIndex(idx)
        self.scrollTo(idx)
        if edit:
            self.edit(idx)
        return True

    def closeEditor(self, editor, hint):
        EH = QAbstractItemDelegate.EndEditHint
        cur = self.currentIndex()
        if self.flow_cols and cur.isValid() and cur.column() in self.flow_cols:
            cols = sorted(self.flow_cols)
            pos = cols.index(cur.column())
            row = cur.row()
            if hint == EH.EditNextItem:
                super().closeEditor(editor, EH.NoHint)
                if pos + 1 < len(cols):
                    self.goto_cell(row, cols[pos + 1], True)
                else:
                    self.goto_cell(row + 1, cols[0], True)
                return
            if hint == EH.EditPreviousItem:
                super().closeEditor(editor, EH.NoHint)
                if pos > 0:
                    self.goto_cell(row, cols[pos - 1], True)
                else:
                    self.goto_cell(row - 1, cols[-1], True)
                return
            if hint == EH.SubmitModelCache:        # Enter
                super().closeEditor(editor, EH.NoHint)
                self.goto_cell(row + 1, cur.column(), True)
                return
        super().closeEditor(editor, hint)
