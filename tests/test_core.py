# -*- coding: utf-8 -*-
"""Tests for cc_core (no Qt needed).   Run:  python -m pytest tests   (or python tests/test_core.py)

Uses the bundled english_base.  Set CCED_EXTRA_PROJECT=<folder>:<lang> (for example
E:\\prog\\sub\\rus:russian) to additionally round-trip your own finished subtitles.
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import cc_core as C                                      # noqa: E402

ENGLISH = os.path.join(ROOT, 'english_base')


def snapshot(p):
    lv = tuple((n, l.prefix, tuple((s.name, tuple(s.color), s.priority, s.ms, s.key)
                                   for s in l.sections)) for n, l in p.levels.items())
    return lv, tuple(p.entries.items())


def fresh_english():
    return C.load_english(ENGLISH)


def find(p, level, name, nth=0):
    hits = [s for s in p.levels[level].sections if s.name == name]
    return hits[nth]


# --------------------------------------------------------------------- time
def test_parse_time():
    assert C.parse_time('75000') == 75000
    assert C.parse_time('1:15') == 75000
    assert C.parse_time('01:15') == 75000
    assert C.parse_time('0:26.9') == 26900
    assert C.parse_time('0:26,95') == 26950
    assert C.parse_time('1:02:03') == 3723000
    assert C.parse_time(' 0:08 ') == 8000
    for bad in ('', 'abc', '1:75', '1:2:3:4', '-5', '1.5', '0:60'):
        assert C.parse_time(bad) is None, bad


def test_format_time_roundtrips_exactly():
    for ms in (0, 8000, 26900, 40500, 75000, 69000, 79000, 3723000, 1234, 26950):
        assert C.parse_time(C.format_clock(ms)) == ms
        assert C.parse_time(C.format_time(ms, 'ms')) == ms
    assert C.format_clock(26900) == '0:26.9'
    assert C.format_clock(75000) == '1:15'
    assert C.format_clock(69000) == '1:09'


def test_keys():
    assert C.split_key('#cc_pda_00000000418') == ('#cc_pda', 418)
    assert C.split_key('#cc_le_underground_00000000001') == ('#cc_le_underground', 1)
    assert C.make_key('#cc_pda', 5) == '#cc_pda_00000000005'


# ------------------------------------------------------------------ parsing
def test_english_loads_completely():
    p = fresh_english()
    assert len(p.levels) == 48
    assert sum(len(l.sections) for l in p.levels.values()) == 2965
    assert len(p.entries) == 2624
    assert not [w for w in p.warnings if w[0] != 'ccscript'], p.warnings[:5]
    assert list(p.levels)[-1] == C.GENERIC                  # generic goes last
    assert len(p.unbound_keys()) == 782


def test_ccscript_roundtrip_is_semantically_lossless():
    p = fresh_english()
    for n, lv in p.levels.items():
        data = C.serialize_ccscript(lv.prefix, lv.sections, lv.bom)
        text = data[3:].decode('utf-8') if lv.bom else data.decode('utf-8')
        prefix, secs, warns = C.parse_ccscript(text)
        assert prefix == lv.prefix, n
        assert [repr(s) for s in secs] == [repr(s) for s in lv.sections], n
        assert not warns
        assert data.startswith(C.BOM) == lv.bom


def test_header_comment_braces_are_not_blocks():
    p = fresh_english()
    admin = p.levels['admin.ccscript']
    assert admin.prefix.startswith('/*') and admin.prefix.rstrip().endswith('*/')
    assert len(admin.sections) == 29 or len(admin.sections) > 20
    assert admin.sections[0].key == '#cc_admin_00000000001'


def test_missing_closing_brace_is_tolerated():
    txt = '/*\nhead\n*/\n{\n\tname a\n\tcolor [1, 2, 3, 255]\n\tpriority 0\n\tcaption 0 "#cc_x_00000000001"\n' \
          '{\n\tname b\n\tcolor [4, 5, 6, 255]\n\tpriority 1\n\tcaption 500 "#cc_x_00000000002"\n}\n'
    prefix, secs, warns = C.parse_ccscript(txt)
    assert [s.name for s in secs] == ['a', 'b'] and secs[1].ms == 500


def test_lang_escapes_roundtrip():
    src = '{\n\t"#cc_a_00000000001" "He said \\"hi\\" \\n there"\n\t"#cc_a_00000000002" ""\n}\n'
    entries, warns = C.parse_lang(src)
    assert entries[0] == ('#cc_a_00000000001', 'He said "hi" \\n there')   # \n kept verbatim
    again, _ = C.parse_lang(C.serialize_lang(entries)[3:].decode('utf-8'))
    assert again == entries


def test_lang_trailing_garbage_is_reported():
    entries, warns = C.parse_lang('{\n\t"#cc_a_00000000001" "text.""\n}\n')
    assert entries == [('#cc_a_00000000001', 'text.')]
    assert warns and warns[0][0] == 'trailing'


def test_original_lang_survives_roundtrip():
    path = os.path.join(ENGLISH, 'strings', 'english_cc.lang')
    text = open(path, 'rb').read()[3:].decode('utf-8')
    entries, warns = C.parse_lang(text)
    out = C.serialize_lang(entries)[3:].decode('utf-8')
    entries2, _ = C.parse_lang(out)
    assert entries == entries2 and len(entries) == 2624


# ------------------------------------------------------------------ linking
def test_linked_sections_share_key_and_time():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    sec = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 8000][0]
    group = p.linked(lv, sec)
    levels = [l.filename for l, _ in group]
    assert 'generic.ccscript' in levels and 'admin.ccscript' in levels
    assert all(s.key == sec.key and s.ms == 8000 for _, s in group)


def test_set_ms_is_mirrored_and_undoable():
    p = fresh_english()
    before = snapshot(p)
    lv = p.levels['admin.ccscript']
    sec = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 8000][0]
    group = p.linked(lv, sec)
    assert len(group) > 1
    p.set_ms(lv, sec, 8500)
    assert all(s.ms == 8500 for _, s in group)
    assert 'generic.ccscript' in p.dirty_levels
    p.undo()
    assert snapshot(p) == before
    p.redo()
    assert all(s.ms == 8500 for _, s in group)


def test_set_ms_unlinked_changes_only_one():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    sec = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 8000][0]
    group = p.linked(lv, sec)
    p.set_ms(lv, sec, 8100, linked=False)
    assert sec.ms == 8100
    assert all(s.ms == 8000 for _, s in group if s is not sec)


def test_same_key_different_time_is_not_linked():
    p = fresh_english()
    lv = p.levels['alphalabs1.ccscript']
    # English keeps 23000 in the level file and 23500 in generic for the same key
    sec = [s for s in lv.sections if s.key == '#cc_pda_00000000021'][0]
    assert sec.ms == 23000
    others = [s for l, s in p.key_index()[sec.key] if s is not sec]
    assert others and any(s.ms == 23500 for s in others)
    group = p.linked(lv, sec)
    assert all(s.ms == 23000 for _, s in group)
    p.set_ms(lv, sec, 24000)
    assert any(s.ms == 23500 for s in others)          # the generic copy is left alone


# ---------------------------------------------------------------- insertion
def test_insert_same_name_uses_first_free_key_and_mirrors():
    p = fresh_english()
    before = snapshot(p)
    lv = p.levels['admin.ccscript']
    anchor = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 8000][0]
    group = p.linked(lv, anchor)
    new = p.insert_section(lv, anchor, 'same')
    prefix, n = C.split_key(new.key)
    assert prefix == '#cc_videos'
    # first free number: not used by lang, sections or English reference
    used = set(C.split_key(k)[1] for k in p.entries if C.split_key(k)[0] == prefix and k != new.key)
    assert n not in used and all(m in used for m in range(1, n))
    assert new.key in p.entries and p.entries[new.key] == ''
    # lang entry sits right after the anchor key
    keys = list(p.entries)
    assert keys[keys.index(anchor.key) + 1] == new.key
    # copies exist in every linked place, right after each member
    for l, s in group:
        i = l.index_of(s)
        nxt = l.sections[i + 1]
        assert nxt.key == new.key and nxt.name == s.name and nxt.priority == s.priority
    assert lv.sections[lv.index_of(anchor) + 1] is new
    p.undo()
    assert snapshot(p) == before
    p.redo()
    assert new.key in p.entries


def test_insert_midpoint_time():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    first = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 0][0]
    new = p.insert_section(lv, first, 'same')
    assert 0 < new.ms < 8000                       # between 0 and the next caption of that sound


def test_insert_new_name_is_local_only():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    anchor = lv.sections[0]
    count_before = sum(len(l.sections) for l in p.levels.values())
    new = p.insert_section(lv, anchor, 'new', name='my_new_sound')
    assert new.name == 'my_new_sound' and new.ms == 0
    assert sum(len(l.sections) for l in p.levels.values()) == count_before + 1
    assert lv.sections[1] is new and new.color == anchor.color


def test_free_key_never_collides_with_english_keys():
    p = C.create_project(ENGLISH, tempfile.mkdtemp(), 'german')
    lv = p.levels['admin.ccscript']
    new = p.insert_section(lv, lv.sections[0], 'new', name='x')
    assert new.key not in p.ref.keys
    assert p.ref.text(new.key) == ''


def test_two_inserts_get_different_keys():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    a = p.insert_section(lv, lv.sections[0], 'new', name='x')
    b = p.insert_section(lv, lv.sections[0], 'new', name='y')
    assert a.key != b.key


# ------------------------------------------------------------------ deleting
def test_delete_linked_removes_everywhere_and_drops_lang_entry():
    p = fresh_english()
    before = snapshot(p)
    lv = p.levels['admin.ccscript']
    sec = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 8000][0]
    key = sec.key
    n = p.delete_section(lv, sec)
    assert n > 1
    assert key not in p.entries
    assert key not in p.key_index()
    p.undo()
    assert snapshot(p) == before
    assert key in p.entries


def test_delete_single_keeps_lang_entry_while_still_used():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    sec = [s for s in lv.sections if s.name == 'video_epd' and s.ms == 8000][0]
    key = sec.key
    p.delete_section(lv, sec, linked=False)
    assert key in p.entries and key in p.key_index()


# ---------------------------------------------------------------- rename key
def test_rename_key():
    p = fresh_english()
    before = snapshot(p)
    old = '#cc_admin_00000000001'
    assert p.rename_key(old, 'bad') == 'format'
    assert p.rename_key(old, '#cc_admin_00000000002') == 'exists'
    assert p.rename_key(old, '#cc_admin_00000000999') is None
    assert '#cc_admin_00000000999' in p.entries and old not in p.entries
    assert p.levels['admin.ccscript'].sections[0].key == '#cc_admin_00000000999'
    assert list(p.entries)[0] == '#cc_admin_00000000999'          # position kept
    p.undo()
    assert snapshot(p) == before


# ---------------------------------------------------------------- text/undo
def test_text_edits_merge_into_one_undo_step():
    p = fresh_english()
    key = '#cc_admin_00000000001'
    for t in ('H', 'Ha', 'Hal', 'Hall', 'Hallo'):
        p.set_text(key, t)
    assert p.entries[key] == 'Hallo' and len(p.undo_stack) == 1
    p.undo()
    assert p.entries[key].startswith('Swann')
    p.redo()
    assert p.entries[key] == 'Hallo'


def test_text_newlines_are_flattened():
    p = fresh_english()
    p.set_text('#cc_admin_00000000001', 'a\nb\r\nc')
    assert p.entries['#cc_admin_00000000001'] == 'a b  c'


def test_color_replace_everywhere():
    p = fresh_english()
    before = snapshot(p)
    pal = p.palette()
    old = pal[0]
    n = p.count_color(old)
    p.replace_color_everywhere(old, [1, 2, 3, 255])
    assert p.count_color([1, 2, 3, 255]) == n and p.count_color(old) == 0
    p.undo()
    assert snapshot(p) == before


def test_failed_transaction_rolls_back():
    p = fresh_english()
    before = snapshot(p)
    try:
        with p.transaction('boom'):
            p._p_lang_set('#cc_admin_00000000001', 'x')
            raise RuntimeError
    except RuntimeError:
        pass
    assert snapshot(p) == before and not p.undo_stack


# --------------------------------------------------------------------- files
def test_create_project_writes_a_complete_language_pack():
    parent = tempfile.mkdtemp()
    p = C.create_project(ENGLISH, parent, 'german')
    assert os.path.isfile(os.path.join(parent, 'german', 'strings', 'german_cc.lang'))
    names = sorted(os.listdir(os.path.join(parent, 'german', 'cc', 'german')))
    assert len(names) == 48 and 'generic.ccscript' in names
    q = C.Project.open(os.path.join(parent, 'german'), 'german')
    assert snapshot(q)[0] == snapshot(p)[0]
    assert len(q.entries) == 2624 and all(v == '' for v in q.entries.values())
    assert q.levels['admin.ccscript'].prefix.splitlines()[1].startswith('German subtitles')
    assert not p.dirty
    try:
        C.create_project(ENGLISH, parent, 'german')
        assert False, 'should refuse to overwrite'
    except FileExistsError:
        pass
    try:
        C.create_project(ENGLISH, parent, 'Bad Name')
        assert False
    except ValueError:
        pass
    shutil.rmtree(parent)


def test_save_writes_only_changed_files():
    parent = tempfile.mkdtemp()
    p = C.create_project(ENGLISH, parent, 'french')
    cc = os.path.join(parent, 'french', 'cc', 'french')
    mtimes = {n: os.stat(os.path.join(cc, n)).st_mtime_ns for n in os.listdir(cc)}
    lv = p.levels['admin.ccscript']
    p.set_ms(lv, lv.sections[13], 1234, linked=False)
    assert p.dirty_levels == {'admin.ccscript'}
    written = p.save()
    assert sorted(os.path.basename(w) for w in written) == ['admin.ccscript']
    for n, m in mtimes.items():
        if n != 'admin.ccscript':
            assert os.stat(os.path.join(cc, n)).st_mtime_ns == m
    p.set_text('#cc_admin_00000000001', 'Ich glaube nicht, Dr. Betruger.')
    written = p.save()
    assert [os.path.basename(w) for w in written] == ['french_cc.lang']
    q = C.Project.open(os.path.join(parent, 'french'), 'french')
    assert q.entries['#cc_admin_00000000001'] == 'Ich glaube nicht, Dr. Betruger.'
    assert q.levels['admin.ccscript'].sections[13].ms == 1234
    shutil.rmtree(parent)


def test_find_projects():
    parent = tempfile.mkdtemp()
    C.create_project(ENGLISH, parent, 'italian')
    assert C.find_projects(parent) == [('italian', os.path.join(parent, 'italian'))]
    assert C.find_projects(os.path.join(parent, 'italian'))[0][0] == 'italian'
    assert C.find_projects(os.path.join(parent, 'nothing')) == []
    shutil.rmtree(parent)


def test_english_base_is_found_as_project():
    assert C.find_projects(ENGLISH) == [('english', ENGLISH)]


# ---------------------------------------------------------------- statistics
def test_stats_and_validation():
    p = fresh_english()
    lv = p.levels['admin.ccscript']
    total, done, over = p.level_stats(lv, 155)
    assert total == len(lv.sections) and done == total and over == 0
    p.set_text('#cc_admin_00000000001', 'x' * 200)
    assert p.level_stats(lv, 155)[2] == 1
    kinds = [i[1] for i in p.validate(155)]
    assert 'too_long' in kinds


def test_translation_progress_counts_keys():
    parent = tempfile.mkdtemp()
    p = C.create_project(ENGLISH, parent, 'spanish')
    assert p.overall() == (2624, 0)
    p.set_text('#cc_admin_00000000001', 'Hola')
    assert p.overall() == (2624, 1)
    shutil.rmtree(parent)


def test_extra_project_roundtrip_if_configured():
    spec = os.environ.get('CCED_EXTRA_PROJECT')
    if not spec:
        return
    folder, lang = spec.rsplit(':', 1)
    p = C.Project.open(folder, lang)
    for n, lv in p.levels.items():
        data = C.serialize_ccscript(lv.prefix, lv.sections, lv.bom)
        prefix, secs, _ = C.parse_ccscript((data[3:] if lv.bom else data).decode('utf-8'))
        assert [repr(s) for s in secs] == [repr(s) for s in lv.sections]


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q']))
