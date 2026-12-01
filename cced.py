# -*- coding: utf-8 -*-
"""Doom BFA subtitle editor.   Run:  python cced.py [project_folder]"""
import os
import sys


def base_dir():
    # PyInstaller one-file build unpacks bundled data into sys._MEIPASS
    return getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from PySide6.QtCore import QLocale, QSettings
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print('PySide6 is not installed.  Run:  python -m pip install PySide6')
        input('Press Enter to exit...')
        return 1
    import cc_i18n
    from cc_main import MainWindow, ORG, APP

    app = QApplication(sys.argv)
    app.setOrganizationName(ORG)
    app.setApplicationName(APP)
    ui = QSettings(ORG, APP).value('ui_lang', 'auto', type=str)
    if ui == 'auto':
        ui = cc_i18n.detect(QLocale.system().name())
    cc_i18n.set_lang(ui)

    win = MainWindow(base_dir())
    win.show()
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if args and os.path.isdir(args[0]):
        win.open_path(os.path.abspath(args[0]))
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
