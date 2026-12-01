# -*- coding: utf-8 -*-
"""cc_i18n.py - UI strings (Russian / English). S('id', *args) -> text.format(*args)."""

from cc_i18n_more import MORE as _MORE

_lang = 'ru'

_T = {
    # ---- general
    'app_title': ('Редактор субтитров Doom BFA', 'Doom BFA Subtitle Editor'),
    'ok': ('OK', 'OK'),
    'cancel': ('Отмена', 'Cancel'),
    'close': ('Закрыть', 'Close'),
    'browse': ('Обзор…', 'Browse…'),
    'create': ('Создать', 'Create'),
    'toolbar': ('Панель', 'Toolbar'),
    'levels': ('Уровни (файлы .ccscript)', 'Levels (.ccscript files)'),
    'other_keys': ('Прочие ключи', 'Other keys'),
    'welcome': ('Создайте новый проект субтитров на основе английских\nили откройте уже начатый проект.',
                'Create a new subtitle project based on the English one\nor open an existing project.'),
    'progress': ('Переведено ключей: {0} / {1}  ({2:.1f}%)', 'Translated keys: {0} / {1}  ({2:.1f}%)'),

    # ---- menus / actions
    'menu_file': ('&Файл', '&File'),
    'menu_edit': ('&Правка', '&Edit'),
    'menu_view': ('&Вид', '&View'),
    'menu_tools': ('&Сервис', '&Tools'),
    'menu_help': ('&Справка', '&Help'),
    'act_new': ('Новый проект…', 'New project…'),
    'act_open': ('Открыть проект…', 'Open project…'),
    'act_recent': ('Недавние проекты', 'Recent projects'),
    'recent_none': ('(пусто)', '(empty)'),
    'act_save': ('Сохранить', 'Save'),
    'act_quit': ('Выход', 'Exit'),
    'act_undo': ('Отменить', 'Undo'),
    'act_redo': ('Повторить', 'Redo'),
    'act_ins_same': ('+ Секция (то же имя)', '+ Section (same name)'),
    'act_ins_new': ('+ Секция (другое имя)', '+ Section (new name)'),
    'act_delete': ('Удалить секцию', 'Delete section'),
    'act_color': ('Изменить цвет…', 'Change colour…'),
    'act_next_empty': ('Следующая непереведённая', 'Next untranslated'),
    'act_next_long': ('Следующая слишком длинная', 'Next too long'),
    'act_find': ('Найти', 'Find'),
    'act_link': ('Связывать одинаковые секции', 'Link identical sections'),
    'act_check': ('Проверить проект…', 'Check project…'),
    'act_settings': ('Настройки…', 'Settings…'),
    'act_help': ('Как пользоваться', 'How to use'),
    'act_about': ('О программе', 'About'),
    'act_copy_key': ('Копировать ключ', 'Copy key'),
    'view_time_clock': ('Время: ММ:СС', 'Time: MM:SS'),
    'view_time_ms': ('Время: миллисекунды', 'Time: milliseconds'),
    'view_columns': ('Колонки', 'Columns'),
    'tip_ins_same': ('Ещё один субтитр того же звука сразу после текущего (для длинных фраз). '
                     'Ключ — первый свободный номер.',
                     'Another caption of the same sound right after the current one (for long '
                     'phrases). The key is the first free number.'),
    'tip_ins_new': ('Секция для другого звука (спросит имя). Только в этом файле.',
                    'Section for a different sound (asks for a name). This file only.'),
    'tip_delete': ('Удалить секцию вместе с её ключом в .lang (Ctrl+Z — отмена)',
                   'Delete the section and its .lang key (Ctrl+Z undoes)'),
    'tip_color_act': ('Выбрать цвет текста этой реплики', 'Pick the text colour of this caption'),
    'tip_next_empty': ('Перейти к следующему ключу без перевода (по всему проекту)',
                       'Jump to the next key without translation (whole project)'),
    'tip_next_long': ('Перейти к следующему тексту длиннее лимита', 'Jump to the next text above the limit'),
    'tip_link_setting': ('Секции с тем же ключом и тем же временем (generic.ccscript, файлы уровней, '
                         'дубли «shader/путь к файлу») меняются вместе: время, приоритет, цвет, '
                         'добавление и удаление.',
                         'Sections with the same key and time (generic.ccscript, level files, '
                         'shader/file-path twins) change together: time, priority, colour, insert '
                         'and delete.'),

    # ---- table
    'col_num': ('#', '#'),
    'col_name': ('Звук (name)', 'Sound (name)'),
    'col_color': ('Цвет', 'Colour'),
    'col_prio': ('Приор.', 'Prio.'),
    'col_time': ('Время', 'Time'),
    'col_etime': ('Англ. время', 'Eng. time'),
    'col_eng': ('Англ. реплика', 'English text'),
    'col_text': ('Перевод', 'Translation'),
    'col_len': ('Длина', 'Length'),
    'col_key': ('Ключ', 'Key'),
    'col_link': ('Связь', 'Link'),
    'tip_color': ('RGB {0}, {1}, {2}\nДвойной клик — выбрать цвет', 'RGB {0}, {1}, {2}\nDouble-click to change'),
    'tip_time': ('Миллисекунды (75000) или ММ:СС (1:15, 1:15.5)', 'Milliseconds (75000) or MM:SS (1:15, 1:15.5)'),
    'tip_time_same': ('Время ещё такое же, как в английской версии — проверьте его',
                      'Still the same as in the English version — check it'),
    'tip_len': ('Символов / лимит ({0}). Красный кружок — текст не влезет.',
                'Characters / limit ({0}). Red dot — the text will not fit.'),
    'tip_link': ('Та же секция есть ещё в: {0}', 'The same section also exists in: {0}'),
    'detail_eng': ('Англ.:', 'English:'),
    'detail_tr': ('Перевод:', 'Translation:'),
    'count_limit': ('{0} / {1} симв.', '{0} / {1} chars'),
    'count_plain': ('{0} симв.', '{0} chars'),

    # ---- filter
    'filter_placeholder': ('Поиск по звуку, ключу, английскому тексту и переводу…',
                           'Search sound, key, English text and translation…'),
    'cb_empty': ('только непереведённые', 'untranslated only'),
    'cb_long': ('только слишком длинные', 'too long only'),
    'cb_time': ('время не менялось', 'time unchanged'),
    'cb_time_tip': ('Строки, где время всё ещё равно английскому', 'Rows whose time still equals the English one'),

    # ---- dialogs / messages
    'ask_save': ('Есть несохранённые изменения. Сохранить?', 'There are unsaved changes. Save them?'),
    'new_title': ('Новый проект субтитров', 'New subtitle project'),
    'new_hint': ('Будут созданы все файлы .ccscript и .lang на основе английских субтитров.',
                 'All .ccscript and .lang files will be created from the English subtitles.'),
    'new_lang': ('Название языка:', 'Language name:'),
    'new_folder': ('Папка для проекта:', 'Project folder:'),
    'new_base': ('Английская основа: {0}', 'English base: {0}'),
    'new_err_base': ('Не найдена английская основа (cc/english и strings/english_cc.lang). '
                     'Укажите её в Сервис → Настройки.',
                     'English base (cc/english and strings/english_cc.lang) not found. '
                     'Set it in Tools → Settings.'),
    'new_err_lang': ('Название: латинские буквы, цифры и «_», начинать с буквы (например german).',
                     'Name: latin letters, digits and "_", starting with a letter (e.g. german).'),
    'new_err_exists': ('Папка уже существует и не пуста:\n{0}', 'The folder already exists and is not empty:\n{0}'),
    'new_will_create': ('Будет создано:\n{0}\n{1}', 'Will create:\n{0}\n{1}'),
    'open_title': ('Открыть проект', 'Open project'),
    'open_choose': ('Выберите проект:', 'Choose a project:'),
    'err_no_project': ('В папке нет проекта субтитров (cc/<язык> и strings/<язык>_cc.lang):\n{0}',
                       'No subtitle project in this folder (cc/<lang> and strings/<lang>_cc.lang):\n{0}'),
    'err_open': ('Не удалось открыть проект:\n{0}', 'Could not open the project:\n{0}'),
    'err_create': ('Не удалось создать проект:\n{0}', 'Could not create the project:\n{0}'),
    'err_save': ('Не удалось сохранить:\n{0}', 'Could not save:\n{0}'),
    'err_time': ('Не удалось разобрать время «{0}».\nДопустимо: миллисекунды (75000) или ММ:СС (1:15, 1:15.5).',
                 'Could not read the time "{0}".\nUse milliseconds (75000) or MM:SS (1:15, 1:15.5).'),
    'err_key_format': ('Ключ должен выглядеть так: #cc_<категория>_<номер>, например #cc_pda_00000000418.',
                       'A key must look like #cc_<category>_<number>, e.g. #cc_pda_00000000418.'),
    'err_key_exists': ('Такой ключ уже есть.', 'This key already exists.'),
    'ins_new_title': ('Новая секция', 'New section'),
    'ins_new_prompt': ('Имя звука (name) для новой секции:', 'Sound name (name) for the new section:'),
    'del_title': ('Удалить секцию', 'Delete section'),
    'del_linked': ('Такая же секция есть ещё в {0} местах: {1}.\nУдалить везде или только здесь?',
                   'The same section exists in {0} more places: {1}.\nDelete everywhere or only here?'),
    'del_all': ('Удалить везде ({0})', 'Delete everywhere ({0})'),
    'del_one': ('Только здесь', 'Only here'),
    'pick_color': ('Цвет реплики', 'Caption colour'),
    'recolor_all': ('Прежний цвет используется ещё в {0} секциях.\nЗаменить его на новый везде?',
                    'The old colour is still used in {0} more sections.\nReplace it everywhere?'),
    'status_saved': ('Сохранено файлов: {0}  ({1})', 'Files saved: {0}  ({1})'),
    'status_created': ('Проект создан: {0}. Введите время и переводы, затем сохраните (Ctrl+S).',
                       'Project created: {0}. Enter times and translations, then save (Ctrl+S).'),
    'status_opened': ('Открыто: {0}', 'Opened: {0}'),
    'status_warnings': ('Проект открыт, есть замечания: {0} (Сервис → Проверить проект)',
                        'Project opened with {0} remarks (Tools → Check project)'),
    'status_inserted': ('Добавлена секция {0}', 'Section added: {0}'),
    'status_deleted': ('Удалено секций: {0}  (Ctrl+Z — отменить)', 'Sections deleted: {0}  (Ctrl+Z to undo)'),
    'status_link_on': ('Одинаковые секции связаны', 'Identical sections are linked'),
    'status_link_off': ('Связывание выключено: меняется только выбранная секция',
                        'Linking is off: only the selected section changes'),
    'status_nothing_more_empty': ('Непереведённых ключей больше нет', 'No more untranslated keys'),
    'status_nothing_more_long': ('Слишком длинных текстов нет', 'No texts above the limit'),

    # ---- settings
    'settings_title': ('Настройки', 'Settings'),
    'set_limit': ('Макс. длина реплики (символов):', 'Max caption length (characters):'),
    'set_limit_tip': ('Для английского шрифта игры около 155. Для вашего шрифта подберите опытным путём.',
                      'About 155 for the game\'s English font. Find the right value for your font by testing.'),
    'set_fmt': ('Формат времени:', 'Time format:'),
    'fmt_clock': ('ММ:СС (1:15)', 'MM:SS (1:15)'),
    'fmt_ms': ('Миллисекунды (75000)', 'Milliseconds (75000)'),
    'set_link': ('Связывать одинаковые секции', 'Link identical sections'),
    'set_english': ('Папка английской основы:', 'English base folder:'),
    'set_ui': ('Язык интерфейса:', 'Interface language:'),
    'ui_auto': ('Авто', 'Auto'),
    'set_restart': ('Язык интерфейса применится после перезапуска.', 'The interface language applies after a restart.'),

    # ---- check
    'check_title': ('Проверка проекта', 'Project check'),
    'check_level': ('Файл', 'File'),
    'check_message': ('Замечание', 'Remark'),
    'check_hint': ('Двойной клик по строке — перейти к месту.', 'Double-click a row to jump there.'),
    'check_summary': ('Переведено ключей: {0} из {1}.  Ошибок: {2}, предупреждений: {3}, заметок: {4}.',
                      'Translated keys: {0} of {1}.  Errors: {2}, warnings: {3}, notes: {4}.'),
    'issue_ccscript': ('Файл .ccscript: {0}', '.ccscript file: {0}'),
    'issue_missing_key': ('Ключ используется в .ccscript, но его нет в .lang (добавлен пустым)',
                          'Key is used in .ccscript but missing in .lang (added empty)'),
    'issue_lang_dup': ('Ключ повторяется в .lang (взято последнее непустое значение)',
                       'Key appears more than once in .lang (last non-empty value kept)'),
    'issue_lang_bad_line': ('Нечитаемая строка в .lang: {0}', 'Unreadable .lang line: {0}'),
    'issue_lang_unterminated': ('Строка .lang без закрывающей кавычки', '.lang line without a closing quote'),
    'issue_lang_trailing': ('Лишние символы после закрывающей кавычки (исправится при сохранении)',
                            'Extra characters after the closing quote (fixed on save)'),
    'issue_too_long': ('Текст длиннее лимита: {0}', 'Text longer than the limit: {0}'),
    'issue_time_backwards': ('Время идёт назад: {0}', 'Time goes backwards: {0}'),
    'issue_time_conflict': ('Один ключ с разным временем в секциях: {0} мс. Бывает намеренно.',
                            'The same key has different times in different sections: {0} ms. Can be intentional.'),

    # ---- help / about
    'help_title': ('Как пользоваться', 'How to use'),
    'about_text': ('Редактор субтитров Doom BFA\nСоздание субтитров на другие языки на основе английских.',
                   'Doom BFA subtitle editor\nCreate subtitles for other languages from the English ones.'),
    'help_html': (
        '<h3>Работа</h3>'
        '<p>Слева — уровни (файлы .ccscript). Цифры <b>12/20</b> — сколько секций уровня переведено. '
        'Зелёный — уровень готов, красная точка — есть слишком длинный текст.</p>'
        '<p>В строке нужно ввести <b>время</b> начала фразы (<code>75000</code> или <code>1:15</code>) и '
        '<b>перевод</b>. Название звука, цвет и приоритет уже взяты из английской версии; их можно менять.</p>'
        '<h3>Клавиши</h3><ul>'
        '<li><b>Tab / Shift+Tab</b> — время → перевод → время следующей строки</li>'
        '<li><b>Enter</b> — подтвердить и перейти строкой ниже (в нижней панели — к следующему ключу)</li>'
        '<li><b>F2</b> или двойной клик — редактировать ячейку; двойной клик по цвету — выбор цвета</li>'
        '<li><b>F3</b> — следующая непереведённая, <b>F4</b> — следующая слишком длинная</li>'
        '<li><b>Ctrl+Ins</b> — добавить секцию с тем же именем (если фраза не влезает: разбейте её на две)</li>'
        '<li><b>Ctrl+Shift+Ins</b> — секция с другим именем; <b>Ctrl+Shift+Del</b> — удалить секцию</li>'
        '<li><b>Ctrl+Z / Ctrl+Y</b> — отмена / повтор, <b>Ctrl+S</b> — сохранить, <b>Ctrl+F</b> — поиск</li></ul>'
        '<h3>Связанные секции</h3>'
        '<p>Одно и то же аудио часто описано несколько раз: в generic.ccscript, в файле уровня, '
        'под именем шейдера и под путём к файлу. Такие секции (<b>тот же ключ и то же время</b>, в колонке «Связь» '
        'значок ↔) меняются вместе — время, приоритет, цвет, добавление и удаление. '
        'Текст общий для всех по самому ключу. Выключить: Сервис → Связывать одинаковые секции.</p>'
        '<h3>Новые секции и ключи</h3>'
        '<p>Новая секция получает ключ той же категории (<code>#cc_pda_…</code>) с <b>первым свободным номером</b> '
        '(по .lang и английской основе), пустая строка добавляется в .lang сразу после ключа соседней секции. '
        'При удалении секции её ключ убирается из .lang, если он больше нигде не нужен.</p>'
        '<h3>Подсказки</h3><ul>'
        '<li>Жёлтое время — всё ещё равно английскому (если оно действительно такое же, просто игнорируйте).</li>'
        '<li>Лимит символов — Сервис → Настройки. Красный кружок в колонке «Длина» и в списке уровней.</li>'
        '<li>«Прочие ключи» — тексты, которых нет ни в одном .ccscript (оружие, враги, звуки, комбат-реплики…).</li>'
        '<li>Сервис → Проверить проект — список проблем с переходом к месту.</li>'
        '<li>Сохраняются только изменённые файлы.</li></ul>',
        '<h3>Workflow</h3>'
        '<p>Levels (.ccscript files) are on the left. <b>12/20</b> = translated sections of the level. '
        'Green: level done, red dot: a text is too long.</p>'
        '<p>For each row enter the <b>time</b> the phrase starts (<code>75000</code> or <code>1:15</code>) and the '
        '<b>translation</b>. Sound name, colour and priority come from the English version and can be changed.</p>'
        '<h3>Keys</h3><ul>'
        '<li><b>Tab / Shift+Tab</b> — time → translation → next row time</li>'
        '<li><b>Enter</b> — commit and go one row down (in the bottom pane: next key)</li>'
        '<li><b>F2</b> or double-click — edit a cell; double-click the colour cell to pick a colour</li>'
        '<li><b>F3</b> — next untranslated, <b>F4</b> — next too long</li>'
        '<li><b>Ctrl+Ins</b> — add a section with the same name (split a phrase that does not fit)</li>'
        '<li><b>Ctrl+Shift+Ins</b> — section with a new name; <b>Ctrl+Shift+Del</b> — delete section</li>'
        '<li><b>Ctrl+Z / Ctrl+Y</b> — undo / redo, <b>Ctrl+S</b> — save, <b>Ctrl+F</b> — search</li></ul>'
        '<h3>Linked sections</h3>'
        '<p>The same audio is often described several times: in generic.ccscript, in a level file, '
        'as a shader name and as a file path. Such sections (<b>same key and same time</b>, marked ↔ in the '
        '"Link" column) change together — time, priority, colour, insert and delete. '
        'The text is shared through the key itself. Turn off: Tools → Link identical sections.</p>'
        '<h3>New sections and keys</h3>'
        '<p>A new section gets a key of the same category (<code>#cc_pda_…</code>) with the <b>first free number</b> '
        '(checked against the .lang and the English base); an empty entry is added to the .lang right after the '
        'neighbour\'s key. Deleting a section removes its key from the .lang unless it is still used elsewhere.</p>'
        '<h3>Tips</h3><ul>'
        '<li>Yellow time = still equal to the English one (ignore it if it is really the same).</li>'
        '<li>Character limit: Tools → Settings. Red dot in the "Length" column and in the level list.</li>'
        '<li>"Other keys" are texts not used by any .ccscript (weapons, enemies, sounds, combat chatter…).</li>'
        '<li>Tools → Check project lists problems and jumps to them.</li>'
        '<li>Only changed files are written on save.</li></ul>'),
}


LANGUAGES = (('en', 'English'), ('de', 'Deutsch'),
             ('fr', 'Français'), ('pl', 'Polski'), ('ru', 'Русский'))
CODES = tuple(c for c, _ in LANGUAGES)


def set_lang(code):
    global _lang
    _lang = code if code in CODES else 'en'


def detect(locale_name):
    """'de_DE' -> 'de'; unknown / Ukrainian-Belarusian-Kazakh-like -> see below."""
    pre = (locale_name or '').lower()[:2]
    if pre in ('uk', 'be'):
        return 'ru'
    return pre if pre in CODES else 'en'


def S(key, *args):
    pair = _T.get(key)
    if pair is None:
        return key
    if _lang == 'ru':
        text = pair[0]
    elif _lang == 'en':
        text = pair[1]
    else:
        text = _MORE.get(_lang, {}).get(key) or pair[1]       # fall back to English
    return text.format(*args) if args else text


def all_ids():
    return set(_T)
