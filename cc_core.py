# -*- coding: utf-8 -*-
"""
cc_core.py - Qt-free core of the Doom BFA subtitle editor.

Everything that touches the file formats or the editing rules lives here, so it
can be tested without a GUI (see tests/test_core.py).

Formats
-------
.ccscript   text, CRLF, with or without BOM. A free-form /* ... */ header followed
            by blocks:  { name X / color [r,g,b,a] / priority N / caption MS "#key" }
.lang       UTF-8 with BOM, CRLF:  { "\t"key" "text"" ... }   (inner quotes are \")

Editing model
-------------
* A *section* is one block of a .ccscript file. Its text lives in the .lang file
  and is looked up by key, so every section that uses the same key automatically
  shows the same text.
* Sections that use the same key AND the same time are treated as *linked* (the
  same sound repeated in generic.ccscript, in several level files, or spelled both
  as a shader name and as a file path).  Changing time/priority/colour, inserting a
  continuation section or deleting a section is applied to all of them, so the
  translator enters every value only once.
* Every mutation is recorded in an undo transaction (Project.undo / redo).
"""
import os
import re
import tempfile
from collections import OrderedDict, defaultdict
from contextlib import contextmanager

BOM = b'\xef\xbb\xbf'
CC_EXT = '.ccscript'
GENERIC = 'generic.ccscript'
DEFAULT_COLOR = (200, 200, 200, 255)
NEW_SOUND_GAP_MS = 3000          # default distance of an inserted continuation section
KEY_NUM_WIDTH = 11               # #cc_pda_00000000418
VALID_KEY_RE = re.compile(r'^#cc_[A-Za-z0-9_]+_\d+$')
LANG_CODE_RE = re.compile(r'^[a-z][a-z0-9_]*$')
UNDO_LIMIT = 500


# ---------------------------------------------------------------------------
# data classes
# ---------------------------------------------------------------------------

class Section(object):
    __slots__ = ('name', 'color', 'priority', 'ms', 'key')

    def __init__(self, name='', color=DEFAULT_COLOR, priority=0, ms=0, key=''):
        self.name = name
        c = [max(0, min(255, int(x))) for x in color][:4]
        while len(c) < 4:
            c.append(255)
        self.color = c
        self.priority = int(priority)
        self.ms = int(ms)
        self.key = key

    def clone(self):
        return Section(self.name, self.color, self.priority, self.ms, self.key)

    def __repr__(self):
        return 'Section(%r, %r, p%d, %d, %r)' % (self.name, self.color, self.priority,
                                                 self.ms, self.key)


class Level(object):
    """One .ccscript file."""

    def __init__(self, filename, prefix='', sections=None, bom=False):
        self.filename = filename
        self.prefix = prefix            # text before the first block, verbatim (ends with \n)
        self.sections = sections if sections is not None else []
        self.bom = bom

    @property
    def title(self):
        if self.filename.lower().endswith(CC_EXT):
            return self.filename[:-len(CC_EXT)]
        return self.filename

    def index_of(self, sec):
        for i, s in enumerate(self.sections):
            if s is sec:
                return i
        return -1


# ---------------------------------------------------------------------------
# .ccscript parsing / serializing
# ---------------------------------------------------------------------------

_CAPTION_RE = re.compile(r'^(-?\d+)\s+"(.*)"\s*$')


def parse_ccscript(text):
    """-> (prefix, sections, warnings).

    Tolerant: a block with a missing '}' is still read, more than one caption line
    per block yields several sections, unknown lines are reported and skipped.
    """
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    warnings = []

    # 1. prefix = everything before the first block, honouring /* ... */ comments
    #    (the header comment itself contains '{' and '}' lines!)
    in_comment = False
    start = len(lines)
    for i, ln in enumerate(lines):
        s = ln.strip()
        if in_comment:
            if '*/' in s:
                in_comment = False
            continue
        if s.startswith('/*'):
            if '*/' not in s[2:]:
                in_comment = True
            continue
        if s == '{':
            start = i
            break
    prefix = '\n'.join(lines[:start])
    if start > 0:
        prefix += '\n'

    # 2. blocks
    sections = []
    cur = None
    for ln in lines[start:]:
        s = ln.strip()
        if not s or s.startswith('//'):
            continue
        if s == '{':
            cur = {'name': '', 'color': list(DEFAULT_COLOR), 'priority': 0}
            continue
        if s == '}':
            cur = None
            continue
        if cur is None:
            warnings.append('stray line outside a block: %s' % s[:60])
            continue
        m = re.match(r'^(\w+)\s*(.*)$', s)
        if not m:
            warnings.append('unreadable line: %s' % s[:60])
            continue
        kw, rest = m.group(1).lower(), m.group(2).strip()
        try:
            if kw == 'name':
                cur['name'] = rest
            elif kw == 'color':
                nums = [int(x) for x in re.findall(r'-?\d+', rest)][:4]
                while len(nums) < 4:
                    nums.append(255)
                cur['color'] = nums
            elif kw == 'priority':
                cur['priority'] = int(rest)
            elif kw == 'caption':
                mm = _CAPTION_RE.match(rest)
                if not mm:
                    warnings.append('bad caption line: %s' % s[:60])
                    continue
                sections.append(Section(cur['name'], cur['color'], cur['priority'],
                                        int(mm.group(1)), mm.group(2)))
            else:
                warnings.append('unknown field "%s"' % kw)
        except ValueError:
            warnings.append('bad value: %s' % s[:60])
    return prefix, sections, warnings


def block_text(sec):
    c = sec.color
    return '\n'.join((
        '{',
        '\tname ' + sec.name,
        '\tcolor [%d, %d, %d, %d]' % (c[0], c[1], c[2], c[3]),
        '\tpriority %d' % sec.priority,
        '\tcaption %d "%s"' % (sec.ms, sec.key),
        '}'))


def serialize_ccscript(prefix, sections, bom=False):
    out = prefix
    if out and not out.endswith('\n'):
        out += '\n'
    out += '\n\n'.join(block_text(s) for s in sections)
    if sections:
        out += '\n'
    data = out.replace('\n', '\r\n').encode('utf-8')
    return (BOM + data) if bom else data


# ---------------------------------------------------------------------------
# .lang parsing / serializing
# ---------------------------------------------------------------------------

def parse_lang(text):
    """-> (entries [(key, value)], warnings).  Only \\" is unescaped; every other
    backslash sequence is kept verbatim so that it round-trips unchanged."""
    entries = []
    warnings = []
    for raw in text.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
        s = raw.strip()
        if not s or s in ('{', '}'):
            continue
        m = re.match(r'^"([^"]*)"\s+"', s)
        if not m:
            warnings.append(('bad_line', s[:60]))
            continue
        key = m.group(1)
        i = m.end()
        val = []
        closed = False
        while i < len(s):
            ch = s[i]
            if ch == '\\' and i + 1 < len(s):
                nxt = s[i + 1]
                val.append('"' if nxt == '"' else ch + nxt)
                i += 2
                continue
            if ch == '"':
                closed = True
                i += 1
                break
            val.append(ch)
            i += 1
        if not closed:
            warnings.append(('unterminated', key))
        elif s[i:].strip():
            warnings.append(('trailing', key))
        entries.append((key, ''.join(val)))
    return entries, warnings


def serialize_lang(entries):
    """entries: iterable of (key, value) -> bytes (BOM + CRLF, like the originals)."""
    lines = ['{']
    for key, value in entries:
        lines.append('\t"%s" "%s"' % (key, value.replace('"', '\\"')))
    lines.append('}')
    return BOM + ('\r\n'.join(lines) + '\r\n').encode('utf-8')


# ---------------------------------------------------------------------------
# time helpers
# ---------------------------------------------------------------------------

_CLOCK_RE = re.compile(r'^(?:(\d+):)?(\d+):(\d{1,2})(?:[.,](\d{1,3}))?$')


def parse_time(text):
    """'75000' -> 75000 (ms);  '1:15' / '01:15' / '1:15.5' / '1:02:03' -> ms.
    Returns None when the text can not be understood."""
    t = text.strip()
    if not t:
        return None
    if t.isdigit():
        return int(t)
    m = _CLOCK_RE.match(t)
    if not m:
        return None
    h = int(m.group(1)) if m.group(1) else 0
    mi = int(m.group(2))
    se = int(m.group(3))
    if se > 59 or (m.group(1) and mi > 59):
        return None
    frac = int((m.group(4) or '0').ljust(3, '0'))
    return ((h * 60 + mi) * 60 + se) * 1000 + frac


def format_clock(ms):
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, frac = divmod(rem, 1000)
    t = '%d:%02d:%02d' % (h, m, s) if h else '%d:%02d' % (m, s)
    if frac:
        t += '.' + ('%03d' % frac).rstrip('0')
    return t


def format_time(ms, fmt):
    return str(ms) if fmt == 'ms' else format_clock(ms)


# ---------------------------------------------------------------------------
# keys
# ---------------------------------------------------------------------------

def split_key(key):
    """'#cc_pda_00000000418' -> ('#cc_pda', 418);  no numeric tail -> (key, None)."""
    i = key.rfind('_')
    if i > 0 and key[i + 1:].isdigit():
        return key[:i], int(key[i + 1:])
    return key, None


def make_key(prefix, number):
    return '%s_%0*d' % (prefix, KEY_NUM_WIDTH, number)


# ---------------------------------------------------------------------------
# file helpers
# ---------------------------------------------------------------------------

def atomic_write(path, data):
    d = os.path.dirname(path) or '.'
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix='.cced_', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        os.replace(tmp, path)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _read_text(path):
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(BOM)
    if bom:
        raw = raw[3:]
    return raw.decode('utf-8', errors='replace'), bom


def find_projects(path):
    """Subtitle projects at `path` itself or directly below it.
    A project folder contains cc/<lang>/ and strings/<lang>_cc.lang.
    -> [(lang, folder)]"""
    found = []

    def scan(folder):
        cc = os.path.join(folder, 'cc')
        st = os.path.join(folder, 'strings')
        if not (os.path.isdir(cc) and os.path.isdir(st)):
            return
        for d in sorted(os.listdir(cc)):
            if os.path.isdir(os.path.join(cc, d)) and \
                    os.path.isfile(os.path.join(st, d + '_cc.lang')):
                found.append((d, folder))

    if not os.path.isdir(path):
        return found
    scan(path)
    if not found:
        for name in sorted(os.listdir(path)):
            sub = os.path.join(path, name)
            if os.path.isdir(sub):
                scan(sub)
    return found


# ---------------------------------------------------------------------------
# English reference
# ---------------------------------------------------------------------------

class Reference(object):
    """English texts / timings shown next to the translation."""

    def __init__(self, texts=None, times=None):
        self.texts = texts or {}
        self.times = times or {}          # (filename, name, key) -> ms
        self.keys = set(self.texts)

    @classmethod
    def from_project(cls, proj):
        times = {}
        for lv in proj.levels.values():
            for s in lv.sections:
                times.setdefault((lv.filename, s.name, s.key), s.ms)
        return cls(dict(proj.entries), times)

    def text(self, key):
        return self.texts.get(key, '')

    def time(self, filename, sec):
        return self.times.get((filename, sec.name, sec.key))


class _Entry(object):
    __slots__ = ('label', 'redo', 'undo', 'merge_key')

    def __init__(self, label, merge_key=None):
        self.label = label
        self.redo = []
        self.undo = []
        self.merge_key = merge_key


# ---------------------------------------------------------------------------
# project
# ---------------------------------------------------------------------------

class Project(object):
    def __init__(self, folder, lang):
        self.folder = folder
        self.lang = lang
        self.levels = OrderedDict()      # filename -> Level
        self.entries = {}                # key -> text (insertion order = file order)
        self.warnings = []               # (kind, where, detail)
        self.dirty_levels = set()
        self.lang_dirty = False
        self.ref = None                  # Reference or None
        self.undo_stack = []
        self.redo_stack = []
        self._tx = None
        self._key_index = None

    # -- paths -----------------------------------------------------------
    @property
    def cc_dir(self):
        return os.path.join(self.folder, 'cc', self.lang)

    @property
    def lang_path(self):
        return os.path.join(self.folder, 'strings', self.lang + '_cc.lang')

    # -- loading ---------------------------------------------------------
    @classmethod
    def open(cls, folder, lang):
        p = cls(folder, lang)
        p._load()
        return p

    def _load(self):
        if not os.path.isdir(self.cc_dir):
            raise FileNotFoundError(self.cc_dir)
        names = [f for f in os.listdir(self.cc_dir) if f.lower().endswith(CC_EXT)]
        names.sort(key=lambda n: (n == GENERIC, n.lower()))
        for n in names:
            text, bom = _read_text(os.path.join(self.cc_dir, n))
            prefix, secs, warns = parse_ccscript(text)
            self.levels[n] = Level(n, prefix, secs, bom)
            for w in warns:
                self.warnings.append(('ccscript', n, w))
        if os.path.isfile(self.lang_path):
            text, _ = _read_text(self.lang_path)
            entries, warns = parse_lang(text)
            for kind, detail in warns:
                self.warnings.append(('lang_' + kind, '', detail))
            for k, v in entries:
                if k in self.entries:
                    self.warnings.append(('lang_dup', '', k))
                    if not v and self.entries[k]:
                        continue
                self.entries[k] = v
        # keys used by sections but absent from the .lang file: show them (empty)
        seen = set()
        for lv in self.levels.values():
            for s in lv.sections:
                if s.key not in self.entries and s.key not in seen:
                    seen.add(s.key)
                    self.entries[s.key] = ''
                    self.warnings.append(('missing_key', lv.filename, s.key))

    # -- saving ----------------------------------------------------------
    @property
    def dirty(self):
        return bool(self.dirty_levels) or self.lang_dirty

    def save(self, everything=False):
        """Write changed files (all files with everything=True). -> list of paths."""
        written = []
        for name, lv in self.levels.items():
            if everything or name in self.dirty_levels:
                path = os.path.join(self.cc_dir, name)
                atomic_write(path, serialize_ccscript(lv.prefix, lv.sections, lv.bom))
                written.append(path)
        if everything or self.lang_dirty or not os.path.isfile(self.lang_path):
            atomic_write(self.lang_path, serialize_lang(self.entries.items()))
            written.append(self.lang_path)
        self.dirty_levels.clear()
        self.lang_dirty = False
        return written

    # -- indexes ---------------------------------------------------------
    def _invalidate(self):
        self._key_index = None

    def key_index(self):
        """key -> [(Level, Section)] in project order."""
        if self._key_index is None:
            idx = defaultdict(list)
            for lv in self.levels.values():
                for s in lv.sections:
                    idx[s.key].append((lv, s))
            self._key_index = idx
        return self._key_index

    def used_keys(self):
        return set(self.key_index().keys())

    def unbound_keys(self):
        used = self.key_index()
        return [k for k in self.entries if k not in used]

    def text(self, key):
        return self.entries.get(key, '')

    def linked(self, level, sec):
        """All (Level, Section) that share key AND time with `sec` (incl. itself)."""
        return [(lv, s) for lv, s in self.key_index().get(sec.key, ())
                if s.ms == sec.ms or s is sec]

    def free_key(self, prefix):
        """First unused number for #cc_<category>_N (checks lang, sections and the
        English reference so a new key never collides with an English key)."""
        taken = set()
        pool = [self.entries.keys(), self.key_index().keys()]
        if self.ref is not None:
            pool.append(self.ref.keys)
        for keys in pool:
            for k in keys:
                p, n = split_key(k)
                if p == prefix and n is not None:
                    taken.add(n)
        n = 1
        while n in taken:
            n += 1
        return make_key(prefix, n)

    # -- undo machinery --------------------------------------------------
    @contextmanager
    def transaction(self, label, merge_key=None):
        if self._tx is not None:          # nested: join the outer transaction
            yield
            return
        entry = _Entry(label, merge_key)
        self._tx = entry
        try:
            yield
        except BaseException:
            self._tx = None
            entry.undo.reverse()
            for f in entry.undo:
                f()
            self._invalidate()
            raise
        self._tx = None
        if not entry.redo:
            return
        top = self.undo_stack[-1] if self.undo_stack else None
        if merge_key and top is not None and top.merge_key == merge_key:
            top.redo = entry.redo        # keep the first undo, take the latest value
        else:
            self.undo_stack.append(entry)
            if len(self.undo_stack) > UNDO_LIMIT:
                del self.undo_stack[0]
        self.redo_stack = []

    def _apply(self, do, undo):
        do()
        self._tx.redo.append(do)
        self._tx.undo.append(undo)

    def can_undo(self):
        return bool(self.undo_stack)

    def can_redo(self):
        return bool(self.redo_stack)

    def undo(self):
        if not self.undo_stack:
            return None
        e = self.undo_stack.pop()
        for f in reversed(e.undo):
            f()
        self.redo_stack.append(e)
        self._invalidate()
        return e.label

    def redo(self):
        if not self.redo_stack:
            return None
        e = self.redo_stack.pop()
        for f in e.redo:
            f()
        self.undo_stack.append(e)
        self._invalidate()
        return e.label

    # -- primitive mutations (each is undoable) ----------------------------
    def _p_attr(self, lv, sec, attr, new):
        old = getattr(sec, attr)
        if attr == 'color':
            new = list(new)
            old = list(old)
        if old == new:
            return False

        def do():
            setattr(sec, attr, list(new) if attr == 'color' else new)
            self.dirty_levels.add(lv.filename)

        def undo():
            setattr(sec, attr, list(old) if attr == 'color' else old)
            self.dirty_levels.add(lv.filename)
        self._apply(do, undo)
        return True

    def _p_insert(self, lv, index, sec):
        def do():
            lv.sections.insert(index, sec)
            self.dirty_levels.add(lv.filename)
            self._invalidate()

        def undo():
            del lv.sections[index]
            self.dirty_levels.add(lv.filename)
            self._invalidate()
        self._apply(do, undo)

    def _p_delete(self, lv, index):
        sec = lv.sections[index]

        def do():
            del lv.sections[index]
            self.dirty_levels.add(lv.filename)
            self._invalidate()

        def undo():
            lv.sections.insert(index, sec)
            self.dirty_levels.add(lv.filename)
            self._invalidate()
        self._apply(do, undo)

    def _p_lang_set(self, key, new):
        had = key in self.entries
        old = self.entries.get(key, '')
        if had and old == new:
            return False

        def do():
            self.entries[key] = new
            self.lang_dirty = True

        def undo():
            if had:
                self.entries[key] = old
            else:
                self.entries.pop(key, None)
            self.lang_dirty = True
        self._apply(do, undo)
        return True

    def _p_lang_add(self, key, value, after_key=None):
        """Insert a new lang entry right after `after_key` (or at the end)."""
        def do():
            if after_key is not None and after_key in self.entries:
                items = list(self.entries.items())
                pos = [k for k, _ in items].index(after_key) + 1
                items.insert(pos, (key, value))
                self.entries = dict(items)
            else:
                self.entries[key] = value
            self.lang_dirty = True

        def undo():
            self.entries.pop(key, None)
            self.lang_dirty = True
        self._apply(do, undo)

    def _p_lang_remove(self, key):
        items = list(self.entries.items())
        pos = [k for k, _ in items].index(key)
        value = self.entries[key]

        def do():
            self.entries.pop(key, None)
            self.lang_dirty = True

        def undo():
            cur = list(self.entries.items())
            cur.insert(min(pos, len(cur)), (key, value))
            self.entries = dict(cur)
            self.lang_dirty = True
        self._apply(do, undo)

    def _p_rename_key(self, old_key, new_key):
        affected = [(lv, s) for lv, s in self.key_index().get(old_key, ())]

        def swap(a, b):
            for lv, s in affected:
                s.key = b
                self.dirty_levels.add(lv.filename)
            self.entries = dict((b if k == a else k, v) for k, v in self.entries.items())
            self.lang_dirty = True
            self._invalidate()
        self._apply(lambda: swap(old_key, new_key), lambda: swap(new_key, old_key))

    # -- editing operations (what the UI calls) ---------------------------
    def set_text(self, key, text):
        text = text.replace('\r', ' ').replace('\n', ' ')     # one line per key
        with self.transaction('text', merge_key='text:' + key):
            self._p_lang_set(key, text)

    def set_ms(self, level, sec, ms, linked=True):
        group = self.linked(level, sec) if linked else [(level, sec)]
        with self.transaction('time'):
            for lv, s in group:
                self._p_attr(lv, s, 'ms', ms)
        return group

    def set_priority(self, level, sec, priority, linked=True):
        group = self.linked(level, sec) if linked else [(level, sec)]
        with self.transaction('priority'):
            for lv, s in group:
                self._p_attr(lv, s, 'priority', priority)
        return group

    def set_color(self, level, sec, color, linked=True):
        group = self.linked(level, sec) if linked else [(level, sec)]
        with self.transaction('color'):
            for lv, s in group:
                self._p_attr(lv, s, 'color', color)
        return group

    def set_name(self, level, sec, name):
        with self.transaction('name'):
            self._p_attr(level, sec, 'name', name)

    def count_color(self, color):
        c = list(color)
        return sum(1 for lv in self.levels.values() for s in lv.sections if s.color == c)

    def replace_color_everywhere(self, old, new):
        old = list(old)
        with self.transaction('color'):
            for lv in self.levels.values():
                for s in lv.sections:
                    if s.color == old:
                        self._p_attr(lv, s, 'color', new)

    def palette(self):
        """Distinct colours used in the project, most used first."""
        cnt = defaultdict(int)
        for lv in self.levels.values():
            for s in lv.sections:
                cnt[tuple(s.color)] += 1
        return [list(c) for c, _ in sorted(cnt.items(), key=lambda kv: -kv[1])]

    def _default_ms(self, level, anchor):
        i = level.index_of(anchor)
        for s in level.sections[i + 1:]:
            if s.name == anchor.name:
                if s.ms > anchor.ms:
                    mid = (anchor.ms + s.ms) // 2
                    rounded = mid // 100 * 100
                    return rounded if rounded > anchor.ms else mid
                break
        return anchor.ms + NEW_SOUND_GAP_MS

    def insert_section(self, level, anchor, mode='same', name=None, linked=True):
        """Insert a section after `anchor`.

        mode 'same': another caption of the same sound. Name/colour/priority are
                     copied; the section is mirrored into every linked place.
        mode 'new' : a section for a different sound `name` (this level only,
                     time 0, colour/priority copied from the anchor).
        The new key is #cc_<same category as anchor>_<first free number>, its empty
        text is added to the .lang file right after the anchor's key.
        Returns the new Section of `level`.
        """
        prefix = split_key(anchor.key)[0] if anchor.key else '#cc_' + level.title
        with self.transaction('insert'):
            new_key = self.free_key(prefix)
            if mode == 'same':
                members = self.linked(level, anchor) if linked else [(level, anchor)]
                ms = self._default_ms(level, anchor)
            else:
                members = [(level, anchor)]
                ms = 0
            primary = None
            for lv, s in members:
                new = Section(s.name if mode == 'same' else (name or s.name),
                              s.color, s.priority, ms, new_key)
                self._p_insert(lv, lv.index_of(s) + 1, new)
                if lv is level and s is anchor:
                    primary = new
            self._p_lang_add(new_key, '', after_key=anchor.key
                             if anchor.key in self.entries else None)
        return primary

    def delete_section(self, level, sec, linked=True):
        """Delete a section (and its linked copies). A lang entry is dropped when no
        section refers to its key any more. -> number of removed sections."""
        members = self.linked(level, sec) if linked else [(level, sec)]
        keys = set(s.key for _, s in members)
        with self.transaction('delete'):
            for lv, s in members:
                self._p_delete(lv, lv.index_of(s))
            for k in keys:
                if k not in self.key_index() and k in self.entries:
                    self._p_lang_remove(k)
        return len(members)

    def rename_key(self, old_key, new_key):
        """-> None on success, else an error code ('format' | 'exists')."""
        new_key = new_key.strip()
        if new_key == old_key:
            return None
        if not VALID_KEY_RE.match(new_key):
            return 'format'
        if new_key in self.entries or new_key in self.key_index():
            return 'exists'
        with self.transaction('rename'):
            self._p_rename_key(old_key, new_key)
        return None

    # -- statistics ------------------------------------------------------
    def level_stats(self, level, limit):
        """-> (sections, translated sections, sections whose text exceeds limit)"""
        done = over = 0
        ent = self.entries
        for s in level.sections:
            t = ent.get(s.key, '')
            if t.strip():
                done += 1
                if len(t) > limit:
                    over += 1
        return len(level.sections), done, over

    def overall(self):
        total = len(self.entries)
        done = sum(1 for v in self.entries.values() if v.strip())
        return total, done

    # -- validation ------------------------------------------------------
    def validate(self, limit):
        """-> list of (severity, kind, level_filename, key, detail)
        severity: 'error' | 'warn' | 'info'"""
        out = []
        for kind, where, detail in self.warnings:
            sev = 'error' if kind in ('missing_key', 'lang_bad_line',
                                      'lang_unterminated') else 'warn'
            out.append((sev, kind, where, detail if kind in ('missing_key', 'lang_dup',
                                                              'lang_trailing') else '',
                        detail))
        idx = self.key_index()
        for lv in self.levels.values():
            prev = None
            for s in lv.sections:
                t = self.entries.get(s.key, '')
                if len(t) > limit:
                    out.append(('warn', 'too_long', lv.filename, s.key,
                                '%d/%d' % (len(t), limit)))
                if prev is not None and prev.name == s.name and s.ms < prev.ms:
                    out.append(('warn', 'time_backwards', lv.filename, s.key,
                                '%s: %d < %d' % (s.name, s.ms, prev.ms)))
                prev = s
        for key, places in idx.items():
            times = sorted(set(s.ms for _, s in places))
            if len(times) > 1:
                where = places[0][0].filename
                out.append(('info', 'time_conflict', where, key,
                            ', '.join(str(t) for t in times)))
        return out


# ---------------------------------------------------------------------------
# creating a project from the English base
# ---------------------------------------------------------------------------

def load_english(english_dir):
    """Open <english_dir>/cc/english + strings/english_cc.lang. -> Project"""
    p = Project.open(english_dir, 'english')
    p.ref = Reference.from_project(p)
    return p


def _retitle(prefix, lang):
    """'English subtitles mod ...' -> 'German subtitles mod ...' (first text line)."""
    name = lang.replace('_', ' ').title()
    lines = prefix.split('\n')
    for i, ln in enumerate(lines):
        if ln.strip() and not ln.strip().startswith('/*'):
            lines[i] = ln.replace('English', name, 1)
            break
    return '\n'.join(lines)


def create_project(english_dir, parent_dir, lang):
    """Create <parent_dir>/<lang>/{cc/<lang>/*.ccscript, strings/<lang>_cc.lang}
    from the English base and return the opened Project.  Raises ValueError for a
    bad language code and FileExistsError when the target folder is not empty."""
    if not LANG_CODE_RE.match(lang):
        raise ValueError(lang)
    eng = load_english(english_dir)
    dest = os.path.join(parent_dir, lang)
    if os.path.isdir(dest) and os.listdir(dest):
        raise FileExistsError(dest)
    p = Project(dest, lang)
    for name, lv in eng.levels.items():
        p.levels[name] = Level(name, _retitle(lv.prefix, lang),
                               [s.clone() for s in lv.sections], lv.bom)
    p.entries = dict((k, '') for k in eng.entries)
    p.ref = eng.ref
    p.save(everything=True)
    return p
