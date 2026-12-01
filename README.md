[русское описание ↓](#russian-version)

# Doom BFA Subtitle Editor (Qt / PySide6)

<img width="1280" height="984" alt="cc_editor" src="https://github.com/user-attachments/assets/2e6a26d7-7444-460c-9716-2abe7bbff3a5" />


An editor for creating Doom BFA subtitles in other languages based on the English version. (Doom BFA is Doom 3 BFG Edition fork)

The English base files are located in `english_base/`.

## Getting Started
1. Install Python 3.9+ (with the “Add to PATH” checkbox selected).
2. Double-click `run_editor.bat` (it will install PySide6 automatically on first run) or:
   `python -m pip install PySide6` and `python cced.py [project_folder]`.
3. A single `.exe` for translators without Python: `build_exe.bat` (PyInstaller).

Testing without a GUI: `python selftest.py` (should print `OK`), logic: `python -m pytest tests`.

## What it does
* **New Project** — enter the language name (e.g., `german`), and the program creates
  `<folder>/german/cc/german/*.ccscript` and `strings/german_cc.lang` (keys are the same, texts are empty).
* On the left is a list of levels with a `translated/total` counter; in the table: sound, color (double-click),
  priority, time (`75000` or `1:15`, toggle display in “View”), English time,
  English line, translation, length, key. At the bottom—the full English text and a translation field.
* **Related sections**: sections with the same key and time (generic + level files + duplicates
  of “shader / file path”) change together: time, priority, color, addition, deletion.

* **+ Section (same name)** — continuation of the same sound; key from the same category, **first available
  number** (based on `.lang` and the English version), an empty line in `.lang` — immediately after the adjacent key.
  **+ Section (alternate name)** — asks for a name. **Delete** — removes the key from `.lang` if it isn't needed anywhere.
* **Character Limit** (Tools → Settings, default 155): “Length” column, red circle,
  counter at the bottom, icon next to the level in the list, F4 — move to the next long string.
* F3 — moves to the next untranslated entry (across the entire project). Tab/Enter — works like in a spreadsheet: time → translation → next row.
* Ctrl+Z / Ctrl+Y — undo/redo any actions. Only modified files are saved
  (format: CRLF, BOM as in the original, the `/* ... */` header is preserved).
* Tools → Check Project: keys not recorded in `.lang`, duplicates, extra quotes, time stamps, strings that are too long…
* “Other Strings” — texts without sections in `.ccscript` (weapons, enemies, sfx, combatchatter…).
* Interface: English, Deutsch, Français, Polski, Russian (Tools → Settings; default is the system language).


<a id="russian-version"></a>
# Doom BFA Subtitle Editor (Qt / PySide6)

Редактор для создания субтитров Doom BFA на другие языки на основе английских. Для тех, кто не в курсе:
Doom BFA - это форк Rbdoom3bfg, который сам является форком Doom 3 bfg edition. В Doom BFA есть своя система
субтитров в виде ccsscript файлов. Именно такие файлы позволяет удобно редактировать эта программа.

Английская основа лежит в `english_base/`.

## Запуск
1. Установите Python 3.9+ (с галочкой «Add to PATH»).
2. Двойной клик по `run_editor.bat` (при первом запуске сам поставит PySide6) или:
   `python -m pip install PySide6` и `python cced.py [папка_проекта]`.
3. Один `.exe` для переводчиков без Python: `build_exe.bat` (PyInstaller).

Проверка без окон: `python selftest.py` (должно напечатать `OK`), логика: `python -m pytest tests`.

## Что делает
* **Новый проект** — вводите название языка (например `german`), программа создаёт
  `<папка>/german/cc/german/*.ccscript` и `strings/german_cc.lang` (ключи те же, тексты пустые).
* Слева список уровней со счётчиком `переведено/всего`; в таблице: звук, цвет (двойной клик),
  приоритет, время (`75000` или `1:15`, показ переключается в «Вид»), английское время,
  английская реплика, перевод, длина, ключ. Внизу — полный английский текст и поле перевода.
* **Связанные секции**: секции с тем же ключом и временем (generic + файлы уровней + дубли
  «shader / путь к файлу») меняются вместе: время, приоритет, цвет, добавление, удаление.
  
* **+ Секция (то же имя)** — продолжение того же звука; ключ той же категории, **первый свободный
  номер** (по `.lang` и английской основе), пустая строка в `.lang` — сразу после соседнего ключа.
  **+ Секция (другое имя)** — спросит имя. **Удалить** — убирает и ключ из `.lang`, если он нигде не нужен.
* **Лимит символов** (Сервис → Настройки, по умолчанию 155): колонка «Длина», красный кружок,
  счётчик внизу, значок у уровня в списке, F4 — к следующей длинной.
* F3 — к следующей непереведённой (по всему проекту). Tab/Enter — как в таблице: время → перевод → следующая строка.
* Ctrl+Z / Ctrl+Y — отмена/повтор любых действий. Сохраняются только изменённые файлы
  (формат: CRLF, BOM как в оригинале, заголовок `/* ... */` сохраняется).
* Сервис → Проверить проект: ключи без записи в `.lang`, дубли, лишние кавычки, время назад, слишком длинные…
* «Прочие ключи» — тексты без секций в `.ccscript` (оружие, враги, sfx, combatchatter…).
* Интерфейс: English, Deutsch, Français, Polski, русский (Сервис → Настройки; по умолчанию — язык системы).

