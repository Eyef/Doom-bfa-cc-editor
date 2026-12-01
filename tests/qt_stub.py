# -*- coding: utf-8 -*-
"""A tiny fake PySide6 used ONLY to exercise the editor's own logic where Qt is not
installed (it cannot check Qt API usage). install() is a no-op when real PySide6 exists."""
import sys
import types


class _Val(object):
    def __init__(self, name): self.name = name
    def __repr__(self): return self.name
    def __or__(self, o): return _Val('%s|%s' % (self.name, getattr(o, 'name', o)))
    __ror__ = __or__
    def __and__(self, o): return False
    def __hash__(self): return hash(self.name)
    def __eq__(self, o): return isinstance(o, _Val) and o.name == self.name


class _Enum(object):
    def __init__(self, path): self._p = path
    def __getattr__(self, n):
        if n.startswith('__'): raise AttributeError(n)
        return _Enum(self._p + '.' + n) if n[:1].isupper() and not n.startswith(('Item', 'Align', 'Key_', 'Edit', 'Display', 'Role')) and False else _Val(self._p + '.' + n)


class _Ns(object):
    """Qt.X.Y namespace: any attribute chain gives a stable _Val."""
    def __init__(self, path='Qt'): self._p = path
    def __getattr__(self, n):
        if n.startswith('__'): raise AttributeError(n)
        full = self._p + '.' + n
        return _Val(full) if n[0].isupper() and '.' in self._p else _Ns(full)


class Any(object):
    def __init__(self, *a, **k): pass
    def __getattr__(self, n):
        if n.startswith('__'): raise AttributeError(n)
        return Any()
    def __call__(self, *a, **k): return Any()
    def __iter__(self): return iter(())
    def __or__(self, o): return self
    __ror__ = __or__


class _Bound(object):
    def __init__(self): self.cbs = []
    def connect(self, cb): self.cbs.append(cb)
    def disconnect(self, *a): pass
    def emit(self, *a):
        for cb in list(self.cbs): cb(*a)


class Signal(object):
    def __init__(self, *a): self.name = None
    def __set_name__(self, owner, name): self.name = name
    def __get__(self, inst, owner):
        if inst is None: return self
        return inst.__dict__.setdefault('_sig_' + self.name, _Bound())


class _Meta(type):
    def __getattr__(cls, n):                      # QWidget.SomeEnum.Value
        if n.startswith('__'): raise AttributeError(n)
        return _Ns(cls.__name__ + '.' + n)


class QObject(Any, metaclass=_Meta):
    pass


class QModelIndex(object):
    def __init__(self, r=-1, c=-1, m=None): self.r, self.c, self.m = r, c, m
    def isValid(self): return self.r >= 0
    def row(self): return self.r
    def column(self): return self.c
    def data(self, role=None): return self.m.data(self, role)


class QAbstractTableModel(QObject):
    def __init__(self, *a): self.dataChanged = _Bound(); self.resets = 0
    def index(self, r, c, parent=None): return QModelIndex(r, c, self)
    def beginResetModel(self): pass
    def endResetModel(self): self.resets += 1


class QSortFilterProxyModel(QObject):
    def __init__(self, *a): self._src = None; self._rows = []
    def setDynamicSortFilter(self, b): pass
    def setSourceModel(self, m): self._src = m; self.invalidateFilter()
    def sourceModel(self): return self._src
    def invalidateFilter(self):
        self._rows = [r for r in range(self._src.rowCount()) if self.filterAcceptsRow(r, QModelIndex())]
    def rowCount(self, *a): return len(self._rows)
    def index(self, r, c): return QModelIndex(r, c, self)
    def mapToSource(self, i): return self._src.index(self._rows[i.r], i.c)
    def mapFromSource(self, i):
        return QModelIndex(self._rows.index(i.r), i.c, self) if i.r in self._rows else QModelIndex()


class QListWidgetItem(QObject):
    def __init__(self, text=''): self._t = text; self._d = {}
    def text(self): return self._t
    def setText(self, t): self._t = t
    def data(self, role): return self._d.get(repr(role))
    def setData(self, role, v): self._d[repr(role)] = v
    def setForeground(self, b): pass


class QListWidget(QObject):
    def __init__(self, *a): self._items = []; self._cur = -1; self.currentItemChanged = _Bound(); self._blocked = False
    def count(self): return len(self._items)
    def item(self, i): return self._items[i]
    def addItem(self, it): self._items.append(it)
    def clear(self): self._items = []; self._cur = -1
    def blockSignals(self, b): self._blocked = b
    def currentRow(self): return self._cur
    def currentItem(self): return self._items[self._cur] if 0 <= self._cur < len(self._items) else None
    def setCurrentRow(self, i):
        prev = self.currentItem(); self._cur = i
        if not self._blocked: self.currentItemChanged.emit(self.currentItem(), prev)


class QCheckBox(QObject):
    def __init__(self, *a): self.toggled = _Bound(); self._c = False
    def isChecked(self): return self._c
    def setChecked(self, v): self._c = bool(v)


class QLineEdit(QObject):
    def __init__(self, *a): self._t = ''; self.textChanged = _Bound()
    def text(self): return self._t
    def setText(self, t): self._t = t
    def clear(self): self._t = ''


class _Sel(QObject):
    def __init__(self): self.currentChanged = _Bound()


class QTableView(QObject):
    def __init__(self, *a): self._m = None; self._cur = QModelIndex(); self._sel = _Sel(); self.edited = None
    def setModel(self, m): self._m = m
    def model(self): return self._m
    def currentIndex(self): return self._cur
    def setCurrentIndex(self, i): self._cur = i; self._sel.currentChanged.emit(i, None)
    def selectionModel(self): return self._sel
    def edit(self, i): self.edited = i
    def closeEditor(self, e, h): pass


class QSettings(QObject):
    def __init__(self, *a): self._d = {}
    def value(self, key, default=None, type=None): return self._d.get(key, default)
    def setValue(self, key, v): self._d[key] = v


def install():
    try:
        import PySide6  # noqa: F401
        return False
    except ImportError:
        pass
    root = types.ModuleType('PySide6')
    core = types.ModuleType('PySide6.QtCore')
    gui = types.ModuleType('PySide6.QtGui')
    wid = types.ModuleType('PySide6.QtWidgets')
    core.Qt = _Ns('Qt'); core.Signal = Signal; core.QObject = QObject
    core.QAbstractTableModel = QAbstractTableModel; core.QModelIndex = QModelIndex
    core.QSortFilterProxyModel = QSortFilterProxyModel
    core.QSettings = QSettings
    wid.QTableView = QTableView; wid.QCheckBox = QCheckBox; wid.QLineEdit = QLineEdit; wid.QListWidget = QListWidget; wid.QListWidgetItem = QListWidgetItem

    def dyn(mod):
        def getattr_(name):
            if name.startswith('__'): raise AttributeError(name)
            cls = type(name, (QObject,), {})
            setattr(mod, name, cls)
            return cls
        mod.__getattr__ = getattr_
    for m in (core, gui, wid):
        dyn(m)
    for name, mod in (('QtCore', core), ('QtGui', gui), ('QtWidgets', wid)):
        sys.modules['PySide6.' + name] = mod
        setattr(root, name, mod)
    sys.modules['PySide6'] = root
    return True
