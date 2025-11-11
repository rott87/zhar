# Локализации за ЖАР (Zhar)

Тази директория съдържа преводите на съобщенията в ЖАР на различни езици.

## Структура

```
locales/
├── bg_BG/              # Български (Bulgarian)
│   └── LC_MESSAGES/
│       └── zhar.po     # PO файл с преводи
├── en_US/              # Английски (English)
│   └── LC_MESSAGES/
│       └── zhar.po     # PO файл с преводи
└── README.md           # Този файл
```

## Формат

Използва се стандартният GNU gettext формат (PO файлове):
- `.po` файлове - изходен формат с преводи
- `.mo` файлове - компилиран формат (генерира се от .po)

## Компилиране на преводи

За да компилирате PO файловете в MO файлове:

```bash
# Инсталирай gettext tools (ако не са инсталирани)
# Ubuntu/Debian: sudo apt-get install gettext
# macOS: brew install gettext

# Компилирай българския превод
msgfmt -o locales/bg_BG/LC_MESSAGES/zhar.mo locales/bg_BG/LC_MESSAGES/zhar.po

# Компилирай английския превод
msgfmt -o locales/en_US/LC_MESSAGES/zhar.mo locales/en_US/LC_MESSAGES/zhar.mo
```

## Добавяне на нови преводи

1. Създай нова директория за локалата (например `de_DE/LC_MESSAGES/`)
2. Копирай `zhar.po` файла от `en_US/LC_MESSAGES/`
3. Преведи съобщенията в новия PO файл
4. Компилирай PO файла в MO файл

## Използване в кода

### Python

```python
from core.i18n_utils import _, setup_i18n

# Настрой локалата (по избор)
setup_i18n('bg_BG')

# Използвай _() за превод
print(_("Error: %s") % "File not found")
```

### Автоматично определяне на локалата

Системата автоматично определя локалата от:
1. Системните настройки (`locale.getlocale()`)
2. Променливите на средата (`LANG`, `LC_ALL`)
3. Fallback към български (`bg_BG`)

## Актуализиране на преводи

Когато се добавят нови съобщения в кода:

1. Извлечи новите съобщения в POT файл:
```bash
xgettext -o locales/zhar.pot --keyword=_ --keyword=_n $(find . -name "*.py")
```

2. Актуализирай PO файловете:
```bash
msgmerge -U locales/bg_BG/LC_MESSAGES/zhar.po locales/zhar.pot
msgmerge -U locales/en_US/LC_MESSAGES/zhar.po locales/zhar.pot
```

3. Преведи новите съобщения в PO файловете
4. Компилирай PO файловете в MO файлове

## Референции

- [GNU gettext Documentation](https://www.gnu.org/software/gettext/)
- [Python gettext Module](https://docs.python.org/3/library/gettext.html)
- [Babel Documentation](https://babel.pocoo.org/)

