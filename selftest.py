# -*- coding: utf-8 -*-
"""Headless smoke test of the real Qt GUI (no window is shown).
    python selftest.py
Prints OK on success, or a traceback you can send to the developer."""
import os
import shutil
import sys
import tempfile

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PySide6.QtWidgets import QApplication            # noqa: E402

import cc_core as C                                   # noqa: E402
import cc_i18n                                        # noqa: E402
import cc_models as M                                 # noqa: E402
from cc_main import MainWindow, OTHER                 # noqa: E402


def main():
    app = QApplication([])
    app.setOrganizationName('DoomBFA-selftest')
    app.setApplicationName('SubtitleEditorSelfTest')
    cc_i18n.set_lang('en')
    tmp = tempfile.mkdtemp()
    try:
        w = MainWindow(HERE)
        w.show()
        app.processEvents()

        proj = C.create_project(os.path.join(HERE, 'english_base'), tmp, 'german')
        proj.ref = C.load_english(os.path.join(HERE, 'english_base')).ref
        w._set_project(proj)
        app.processEvents()
        assert w.level_list.count() == 49, w.level_list.count()
        assert w.mode == 'sections'

        # type a time and a translation through the real proxy model
        view = w.sec_view
        px = w.sec_proxy
        row = 13
        assert px.setData(px.index(row, M.COL_TIME), '0:07.5')
        assert px.setData(px.index(row, M.COL_TEXT), 'Hallo Welt')
        sec = w.sec_model.section(row)
        assert sec.ms == 7500 and proj.text(sec.key) == 'Hallo Welt'

        # structural actions on the current row
        view.goto_cell(row, M.COL_TEXT)
        app.processEvents()
        n = len(w.sec_model.level.sections)
        w.insert_same()
        app.processEvents()
        assert len(w.sec_model.level.sections) == n + 1
        w.do_undo()
        assert len(w.sec_model.level.sections) == n
        w.do_redo()
        view.goto_cell(row, M.COL_TEXT)
        # filter + navigation
        w.search.setText('swann')
        w.apply_filter()
        assert px.rowCount() > 0
        w._clear_filters()
        w.goto_next('empty')
        w.goto_next('long')
        # other-keys view
        assert w.select_place(OTHER)
        app.processEvents()
        assert w.mode == 'other' and w.lang_proxy.rowCount() > 0
        assert w.lang_proxy.setData(w.lang_proxy.index(0, M.LK_TEXT), 'Pistole')
        # time format + settings pieces + project check dialog data
        w.set_time_fmt('ms')
        w.refresh_stats()
        assert proj.validate(w.ctx.limit) is not None
        assert w.save() is True
        reopened = C.Project.open(os.path.join(tmp, 'german'), 'german')
        assert reopened.text(sec.key) == 'Hallo Welt'
        w.project.dirty_levels.clear()
        w.project.lang_dirty = False
        w.close()
        print('OK - GUI self-test passed')
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
