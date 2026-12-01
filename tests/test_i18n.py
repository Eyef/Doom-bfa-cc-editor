# -*- coding: utf-8 -*-
"""Static checks that need no Qt: every S('id') used by the GUI exists in both languages,
dynamic ids are covered, format placeholders match, all files compile."""
import glob
import os
import py_compile
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import cc_i18n  # noqa: E402

DYNAMIC = (['col_num', 'col_name', 'col_color', 'col_prio', 'col_time', 'col_etime', 'col_eng',
            'col_text', 'col_len', 'col_key', 'col_link', 'err_key_format', 'err_key_exists',
            'issue_ccscript', 'issue_missing_key', 'issue_lang_dup', 'issue_lang_bad_line',
            'issue_lang_unterminated', 'issue_lang_trailing', 'issue_too_long',
            'issue_time_backwards', 'issue_time_conflict'])


def test_all_used_ids_exist():
    used = set()
    for f in glob.glob(os.path.join(ROOT, 'cc_*.py')):
        if f.endswith('cc_i18n.py'):
            continue
        used |= set(re.findall(r"\bS\('([a-z_0-9]+)'", open(f, encoding='utf-8').read()))
    used |= set(DYNAMIC)
    used -= {'err_key_', 'issue_'}                      # prefixes, completed at run time
    missing = sorted(i for i in used if i not in cc_i18n.all_ids())
    assert not missing, missing


def test_placeholders_match_between_languages():
    for key, (ru, en) in cc_i18n._T.items():
        pr = sorted(re.findall(r'\{\d+(?::[^}]*)?\}', ru))
        pe = sorted(re.findall(r'\{\d+(?::[^}]*)?\}', en))
        assert pr == pe, (key, pr, pe)


def test_more_languages_are_complete_and_consistent():
    from cc_i18n_more import MORE
    ids = cc_i18n.all_ids()
    assert set(MORE) == {'de', 'fr', 'pl'}
    for code, table in MORE.items():
        assert set(table) == ids, (code, sorted(ids ^ set(table))[:5])
        for key, text in table.items():
            en = cc_i18n._T[key][1]
            assert sorted(re.findall(r'\{\d+(?::[^}]*)?\}', text)) == \
                sorted(re.findall(r'\{\d+(?::[^}]*)?\}', en)), (code, key)
            assert text.count('<') == en.count('<'), (code, key)       # html tags intact
            assert text.count('&') == en.count('&'), (code, key)       # menu mnemonics kept
            assert text.count('\n') == en.count('\n'), (code, key)


def test_detect_locale():
    assert cc_i18n.detect('de_DE') == 'de' and cc_i18n.detect('fr_CA') == 'fr'
    assert cc_i18n.detect('pl_PL') == 'pl' and cc_i18n.detect('ru_RU') == 'ru'
    assert cc_i18n.detect('uk_UA') == 'ru' and cc_i18n.detect('ja_JP') == 'en'
    assert cc_i18n.detect('') == 'en'


def test_strings_format():
    for lang in cc_i18n.CODES:
        cc_i18n.set_lang(lang)
        for key in cc_i18n.all_ids():
            cc_i18n.S(key, 1, 2, 3, 4, 5)


def test_validate_kinds_have_texts():
    import cc_core as C
    p = C.load_english(os.path.join(ROOT, 'english_base'))
    p.warnings.append(('lang_dup', '', 'k'))
    p.warnings.append(('lang_bad_line', '', 'x'))
    for sev, kind, lv, key, detail in p.validate(10):
        assert 'issue_' + kind in cc_i18n.all_ids(), kind


def test_every_module_compiles():
    for f in glob.glob(os.path.join(ROOT, '*.py')):
        py_compile.compile(f, doraise=True)
