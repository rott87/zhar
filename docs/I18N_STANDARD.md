# Интернационализация (i18n) стандарт за ЖАР

Този документ описва стандарта за интернационализация и локализация в ЖАР проекта.

## Преглед

ЖАР поддържа интернационализация (i18n) и локализация (l10n) за:
- **Съобщения за грешки** - преведени на различни езици
- **Потребителски интерфейс** - CLI съобщения и помощ
- **Форматиране на дати и числа** - локално-специфично форматиране

## Поддържани езици

- **bg_BG** (Български) - основен език по подразбиране
- **en_US** (Английски) - fallback език

## Структура

```
locales/
├── bg_BG/              # Български (Bulgarian)
│   └── LC_MESSAGES/
│       ├── zhar.po     # PO файл с преводи
│       └── zhar.mo     # Компилиран MO файл
├── en_US/              # Английски (English)
│   └── LC_MESSAGES/
│       ├── zhar.po     # PO файл с преводи
│       └── zhar.mo     # Компилиран MO файл
└── README.md           # Документация
```

## Python поддръжка

### gettext за превод на съобщения

Използва се вградената `gettext` библиотека на Python за превод на съобщения.

#### Утилити

Модул `core/i18n_utils.py` предоставя:
- `setup_i18n(locale_name, domain)` - настройва i18n системата
- `_(message)` - превежда съобщение
- `_n(singular, plural, count)` - превежда съобщение в единствено/множествено число
- `get_system_locale()` - определя системната локала

#### Използване в кода

```python
from core.i18n_utils import _, setup_i18n

# Настрой локалата (по избор, автоматично по подразбиране)
setup_i18n('bg_BG')

# Преведи съобщение
print(_("Error: %s") % "File not found")

# Преведи съобщение в единствено/множествено число
print(_n("1 file", "%d files", count) % count)
```

### babel за форматиране

Използва се `babel` библиотеката за форматиране на дати и числа според локалата.

#### Функции

Модул `core/i18n_utils.py` предоставя:
- `format_number(number, locale_name)` - форматира число
- `format_decimal(number, locale_name, format)` - форматира десетично число
- `format_currency(amount, currency, locale_name)` - форматира парична сума
- `format_date(date, locale_name, format)` - форматира дата
- `format_datetime(dt, locale_name, format)` - форматира дата и време
- `format_time(time, locale_name, format)` - форматира време

#### Използване в кода

```python
from core.i18n_utils import format_number, format_datetime, format_currency
from datetime import datetime

# Форматирай число
number = 1234.56
formatted = format_number(number, 'bg_BG')  # "1 234,56"

# Форматирай дата и време
now = datetime.now()
formatted = format_datetime(now, 'bg_BG')  # "11.11.2025 16:30:00"

# Форматирай парична сума
amount = 1234.56
formatted = format_currency(amount, 'BGN', 'bg_BG')  # "1 234,56 лв."
```

## C++ поддръжка

### GNU gettext (libintl)

За C++ код се използва GNU gettext библиотеката (libintl).

#### Компилиране

```bash
# Инсталирай gettext development libraries
# Ubuntu/Debian: sudo apt-get install gettext libgettextpo-dev
# macOS: brew install gettext

# Компилирай с gettext поддръжка
cmake -DZHAR_USE_GETTEXT=ON ..
make
```

#### Използване в кода

```cpp
#include <libintl.h>
#include <locale.h>

// Настрой локалата
setlocale(LC_ALL, "bg_BG.UTF-8");
bindtextdomain("zhar", "/usr/share/locale");
textdomain("zhar");

// Преведи съобщение
const char* msg = gettext("Error: %s");
printf(msg, "File not found");
```

#### PO файлове

PO файловете за C++ са в същата `locales/` директория и се компилират със `msgfmt`:

```bash
msgfmt -o locales/bg_BG/LC_MESSAGES/zhar.mo locales/bg_BG/LC_MESSAGES/zhar.po
```

### ICU DateFormat/NumberFormat

За форматиране на дати и числа в C++ се използва ICU библиотеката.

#### Използване в кода

```cpp
#include <unicode/datefmt.h>
#include <unicode/numfmt.h>
#include <unicode/locid.h>

// Форматирай число
Locale bgLocale("bg", "BG");
NumberFormat* nf = NumberFormat::createInstance(bgLocale);
UnicodeString result;
nf->format(1234.56, result);

// Форматирай дата
DateFormat* df = DateFormat::createDateTimeInstance(DateFormat::kShort, DateFormat::kShort, bgLocale);
UnicodeString dateStr;
df->format(UDate(now), dateStr);
```

## Rust поддръжка

### gettext-rs или Fluent

За Rust код се използва `gettext-rs` или `Fluent` (Mozilla) за по-гъвкави съобщения.

#### gettext-rs

```toml
[dependencies]
gettext-rs = "0.7"
```

```rust
use gettextrs::*;

// Настрой локалата
setlocale(LocaleCategory::LcAll, "bg_BG.UTF-8");
bindtextdomain("zhar", "/usr/share/locale");
textdomain("zhar");

// Преведи съобщение
let msg = gettext("Error: %s");
println!("{}", msg.replace("%s", "File not found"));
```

#### Fluent (Mozilla)

```toml
[dependencies]
fluent = "0.16"
fluent-langneg = "0.13"
```

```rust
use fluent::{FluentBundle, FluentResource};
use fluent_langneg::negotiate_languages;
use unic_langid::langid;

// Зареди ресурси
let ftl_string = "...".to_owned();
let resource = FluentResource::try_new(ftl_string).unwrap();
let mut bundle = FluentBundle::new(vec![langid!("bg-BG")]);
bundle.add_resource(resource).unwrap();

// Преведи съобщение
let msg = bundle.get_message("error-file-not-found").unwrap();
let pattern = msg.value().unwrap();
let value = bundle.format_pattern(&pattern, None, &mut errors);
```

### icu_datetime, icu_decimal или chrono

За форматиране на дати и числа в Rust се използва `icu_datetime`, `icu_decimal` или `chrono` + локализация слой.

#### icu_datetime и icu_decimal

```toml
[dependencies]
icu_datetime = "1.4"
icu_decimal = "1.4"
icu_locid = "1.4"
```

```rust
use icu_datetime::DateTimeFormatter;
use icu_decimal::FixedDecimalFormatter;
use icu_locid::locale;

// Форматирай число
let locale = locale!("bg-BG");
let formatter = FixedDecimalFormatter::try_new(&locale.into(), Default::default()).unwrap();
let decimal = FixedDecimal::from(1234);
let formatted = formatter.format(&decimal);

// Форматирай дата
let dtf = DateTimeFormatter::try_new(&locale.into(), Default::default()).unwrap();
let datetime = DateTime::try_new_iso_datetime(2025, 11, 11, 16, 30, 0).unwrap();
let formatted = dtf.format(&datetime);
```

#### chrono + локализация

```toml
[dependencies]
chrono = "0.4"
chrono-tz = "0.9"
```

```rust
use chrono::{DateTime, Utc};
use chrono_tz::Europe::Sofia;

// Форматирай дата според локалата
let dt = Utc::now().with_timezone(&Sofia);
let formatted = dt.format("%d.%m.%Y %H:%M:%S").to_string();
```

## Компилиране на преводи

### Автоматично компилиране

Използвай скрипта `scripts/compile_messages.py`:

```bash
python3 scripts/compile_messages.py
```

### Ръчно компилиране

```bash
# Компилирай българския превод
msgfmt -o locales/bg_BG/LC_MESSAGES/zhar.mo locales/bg_BG/LC_MESSAGES/zhar.po

# Компилирай английския превод
msgfmt -o locales/en_US/LC_MESSAGES/zhar.mo locales/en_US/LC_MESSAGES/zhar.mo
```

## Добавяне на нови преводи

1. Добави съобщението в кода с `_()`:
```python
print(_("New message: %s") % value)
```

2. Актуализирай PO файловете:
```bash
# Извлечи новите съобщения
xgettext -o locales/zhar.pot --keyword=_ --keyword=_n $(find . -name "*.py")

# Актуализирай PO файловете
msgmerge -U locales/bg_BG/LC_MESSAGES/zhar.po locales/zhar.pot
msgmerge -U locales/en_US/LC_MESSAGES/zhar.po locales/zhar.pot
```

3. Преведи новите съобщения в PO файловете

4. Компилирай PO файловете в MO файлове:
```bash
python3 scripts/compile_messages.py
```

## Автоматично определяне на локалата

Системата автоматично определя локалата от:
1. Системните настройки (`locale.getlocale()`)
2. Променливите на средата (`LANG`, `LC_ALL`)
3. Fallback към български (`bg_BG`)

## Форматиране на дати и числа

### Български формат

- **Числа**: `1 234,56` (интервал за хилядите, запетая за десетичната точка)
- **Дата**: `11.11.2025` (ден.месец.година)
- **Време**: `16:30:00` (час:минути:секунди)
- **Валута**: `1 234,56 лв.` (лев)

### Английски формат

- **Числа**: `1,234.56` (запетая за хилядите, точка за десетичната точка)
- **Дата**: `11/11/2025` (месец/ден/година)
- **Време**: `4:30:00 PM` (12-часов формат)
- **Валута**: `$1,234.56` (долар)

## Чеклист за разработчици

### При добавяне на ново съобщение

- [ ] Използвай `_()` функцията за всички потребителски съобщения
- [ ] Добави съобщението в PO файловете
- [ ] Преведи съобщението на всички поддържани езици
- [ ] Компилирай PO файловете в MO файлове
- [ ] Тествай с различни локали

### При форматиране на дати/числа

- [ ] Използвай `format_number()`, `format_datetime()`, и т.н. от `core/i18n_utils.py`
- [ ] Не хардкодвай формати (например `strftime('%Y-%m-%d')`)
- [ ] Тествай с различни локали

### При работа с C++

- [ ] Използвай `gettext()` за превод на съобщения
- [ ] Използвай ICU `DateFormat`/`NumberFormat` за форматиране
- [ ] Компилирай PO файловете в MO файлове

### При работа с Rust

- [ ] Използвай `gettext-rs` или `Fluent` за превод на съобщения
- [ ] Използвай `icu_datetime`/`icu_decimal` или `chrono` за форматиране
- [ ] Компилирай PO файловете в MO файлове

## Референции

- [GNU gettext Documentation](https://www.gnu.org/software/gettext/)
- [Python gettext Module](https://docs.python.org/3/library/gettext.html)
- [Babel Documentation](https://babel.pocoo.org/)
- [ICU Documentation](https://unicode-org.github.io/icu/userguide/)
- [gettext-rs Documentation](https://docs.rs/gettext-rs/)
- [Fluent Documentation](https://projectfluent.org/)

---

**Дата на създаване:** ноември 2025  
**Версия:** 1.0  
**Статус:** ✅ Имплементирано

