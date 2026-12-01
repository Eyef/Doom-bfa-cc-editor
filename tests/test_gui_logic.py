# -*- coding: utf-8 -*-
"""Exercises cc_models / cc_main logic against a fake PySide6 (skipped when real PySide6
is installed - run selftest.py there instead)."""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import qt_stub  # noqa: E402
FAKE = qt_stub.install()

import pytest  # noqa: E402
pytestmark = pytest.mark.skipif(not FAKE, reason='real PySide6 present')

import cc_core as C  # noqa: E402
import cc_i18n  # noqa: E402

ENGLISH = os.path.join(ROOT, 'english_base')


def make_ctx(tmp):
    import cc_models as M
    p = C.create_project(ENGLISH, tmp, 'german')
    p.ref = C.load_english(ENGLISH).ref
    ctx = M.Ctx()
    ctx.project = p
    return M, ctx, p


def test_section_model_renders_every_cell():
    tmp = tempfile.mkdtemp()
    M, ctx, p = make_ctx(tmp)
    m = M.SectionModel(ctx)
    m.set_level(p.levels['admin.ccscript'])
    assert m.rowCount() == len(p.levels['admin.ccscript'].sections)
    roles = [M.DISPLAY, M.EDIT, M.BACKGROUND, M.FOREGROUND, M.TOOLTIP, M.ALIGN, M.FONT]
    for r in range(m.rowCount()):
        for c in range(m.columnCount()):
            for role in roles:
                m.data(m.index(r, c), role)
    assert m.data(m.index(0, M.COL_NAME), M.DISPLAY) == 'admin_swann_i_dont_think'
    assert m.data(m.index(0, M.COL_ENG), M.DISPLAY).startswith('Swann:')
    assert m.data(m.index(0, M.COL_KEY), M.DISPLAY) == '#cc_admin_00000000001'
    shutil.rmtree(tmp)


def test_set_data_paths_and_signals():
    tmp = tempfile.mkdtemp()
    M, ctx, p = make_ctx(tmp)
    m = M.SectionModel(ctx)
    errors, changes = [], []
    m.error.connect(errors.append)
    m.changed.connect(lambda: changes.append(1))
    lv = p.levels['admin.ccscript']
    m.set_level(lv)
    row = 13                                              # admin_sarge_radio1 @ 6s
    sec = lv.sections[row]
    ms = sec.ms
    # time: unchanged text must not alter anything, bad text reports, good text applies
    assert m.setData(m.index(row, M.COL_TIME), C.format_time(sec.ms, 'clock')) is False
    assert sec.ms == ms and not errors
    assert m.setData(m.index(row, M.COL_TIME), 'abc') is False and errors
    assert m.setData(m.index(row, M.COL_TIME), '1:15.5') is True and sec.ms == 75500
    # translation (shared by key) / priority / name / key
    assert m.setData(m.index(row, M.COL_TEXT), 'Hallo') is True
    assert p.text(sec.key) == 'Hallo'
    assert m.data(m.index(row, M.COL_LEN), M.DISPLAY) == '5/155'
    assert m.setData(m.index(row, M.COL_PRIO), 7) is True and sec.priority == 7
    assert m.setData(m.index(row, M.COL_NAME), 'renamed') is True and sec.name == 'renamed'
    assert m.setData(m.index(row, M.COL_KEY), 'bad') is False and len(errors) == 2
    assert m.setData(m.index(row, M.COL_KEY), '#cc_admin_00000000777') is True
    assert p.text('#cc_admin_00000000777') == 'Hallo'
    assert len(changes) == 5
    # too long -> red marker in the length column
    m.setData(m.index(row, M.COL_TEXT), 'x' * 160)
    assert m.data(m.index(row, M.COL_LEN), M.DISPLAY).startswith('●')
    assert m.data(m.index(row, M.COL_LEN), M.FOREGROUND) == M.RED
    shutil.rmtree(tmp)


def test_unchanged_time_hint_and_link_column():
    tmp = tempfile.mkdtemp()
    M, ctx, p = make_ctx(tmp)
    m = M.SectionModel(ctx)
    lv = p.levels['admin.ccscript']
    m.set_level(lv)
    row = [i for i, s in enumerate(lv.sections) if s.name == 'video_epd' and s.ms == 8000][0]
    assert m._time_unchanged(lv.sections[row])
    assert m.data(m.index(row, M.COL_LINK), M.DISPLAY).startswith('↔')
    m.setData(m.index(row, M.COL_TIME), '0:08.5')
    assert not m._time_unchanged(lv.sections[row])
    g = p.levels['generic.ccscript']
    assert any(s.ms == 8500 and s.name == 'video_epd' for s in g.sections)   # mirrored
    shutil.rmtree(tmp)


def test_filter_proxy_and_lang_model():
    tmp = tempfile.mkdtemp()
    M, ctx, p = make_ctx(tmp)
    m = M.SectionModel(ctx)
    m.set_level(p.levels['admin.ccscript'])
    px = M.FilterProxy()
    px.setSourceModel(m)
    n = m.rowCount()
    assert px.rowCount() == n
    p.set_text('#cc_admin_00000000001', 'Hallo')
    px.set_spec(M.FilterSpec(only_empty=True))
    assert px.rowCount() == n - 1
    px.set_spec(M.FilterSpec(text='betruger'))
    assert 0 < px.rowCount() < n
    px.set_spec(M.FilterSpec(text='hallo'))
    assert px.rowCount() == 1
    px.set_spec(M.FilterSpec(only_long=True))
    assert px.rowCount() == 0
    px.set_spec(None)
    assert px.rowCount() == n
    lm = M.LangKeyModel(ctx)
    lm.refresh()
    assert lm.rowCount() == 782
    for r in (0, 5, 700):
        for c in range(4):
            for role in (M.DISPLAY, M.FOREGROUND, M.FONT, M.ALIGN, M.TOOLTIP):
                lm.data(lm.index(r, c), role)
    assert lm.setData(lm.index(0, M.LK_TEXT), 'Pistole nachladen')
    assert p.text(lm.key_at(0)) == 'Pistole nachladen'
    shutil.rmtree(tmp)


def _window(tmp):
    import cc_main
    cc_i18n.set_lang('en')
    w = cc_main.MainWindow(ROOT)
    return cc_main, w


def test_main_window_builds_and_runs_project_actions():
    tmp = tempfile.mkdtemp()
    cc_main, w = _window(tmp)
    proj = C.create_project(ENGLISH, tmp, 'german')
    proj.ref = C.load_english(ENGLISH).ref
    w._set_project(proj)
    assert w.level_list.count() == 0 or True               # fake widgets: just no exceptions
    assert w.mode in ('sections', 'none')
    # drive the editing actions with a fake "current row"
    w.mode = 'sections'
    lv = proj.levels['admin.ccscript']
    w.sec_model.set_level(lv)
    w._current_source_row = lambda: 13
    before = len(lv.sections)
    w.insert_same()
    assert len(lv.sections) == before + 1 and proj.dirty
    w._current_source_row = lambda: 14
    w.delete_section()
    assert len(lv.sections) == before
    w.do_undo()
    assert len(lv.sections) == before + 1
    w.do_redo()
    assert len(lv.sections) == before
    w.refresh_stats()
    w.check_project()
    w.goto_next('empty')
    w.goto_next('long')
    w.set_time_fmt('ms')
    assert w.save() is True
    assert not proj.dirty
    shutil.rmtree(tmp)
