# Базов стандарт за кодиране - ЖАР

## Преглед

Този документ описва базовия стандарт за кодиране, който е имплементиран в проекта ЖАР. Стандартът гарантира консистентност, правилна Unicode поддръжка и локализация за всички езици (Python, Rust, C++).

## 📋 Имплементирани компоненти

### ✅ 1. UTF-8 кодиране и NFC нормализация
- Всички файлове са в UTF-8
- Входните данни и ключовите думи се нормализират до NFC
- Имплементирано в `core/unicode_utils.py`
- Интегрирано в `core/lexer.py`

### ✅ 2. Централизирана таблица с ключови думи
- Източник на истина: `data/keywords.yaml`
- Генератор: `scripts/generate_keywords.py`
- Генерирани файлове:
  - `core/keywords_generated.py` (Python)
  - `rust_core/src/keywords_generated.rs` (Rust)
  - `core/native/cpp/keywords_generated.cpp` (C++)

### ✅ 3. Десетичен разделител
- По подразбиране: точка (`.`)
- Опционална поддръжка на запетая (`,`) чрез `LexerConfig`
- Автоматично конвертиране на запетая до точка при токениране

### ✅ 4. Файлови пътища
- UTF-8 обработка на файлови пътища
- Поддръжка за Windows wide API (за C++)

### ✅ 5. Конзола/терминал
- UTF-8 изход/вход
- Настройване на локализация

### ✅ 6. Regex/сегментация
- Unicode-осведомени regex patterns
- Поддръжка на български и други Unicode символи

### ✅ 7. CI конфигурация
- GitHub Actions: `LANG=bg_BG.UTF-8`
- GitLab CI: `LANG=bg_BG.UTF-8`
- Валидация на build/test под българска локализация

## 🚀 Бърз старт

### Генериране на ключови думи
```bash
# Регенерирай таблиците за всички лексери
python scripts/generate_keywords.py
```

### Тестване на лексера
```python
from core.lexer import lex, LexerConfig

# Стандартно токениране
tokens = lex("ако условие тогава печат 'да' край")

# С поддръжка на запетая за десетични числа
config = LexerConfig(allow_comma_decimal=True)
tokens = lex("нека x = 3,14", config)
```

### Настройване на локализация
```bash
# Локална разработка
export LANG=bg_BG.UTF-8
export LC_ALL=bg_BG.UTF-8
export PYTHONIOENCODING=utf-8

# Проверка на налични локализации
locale -a | grep bg_BG

# Генериране на локализация (ако липсва)
sudo locale-gen bg_BG.UTF-8
```

## 📁 Структура на файловете

```
zhar/
├── data/
│   ├── keywords.yaml              # Източник на истина за ключови думи
│   └── keywords.json              # JSON версия (генерирана)
├── core/
│   ├── keywords_generated.py      # Python ключови думи (генерирана)
│   ├── unicode_utils.py           # Unicode утилити
│   └── lexer.py                   # Лексер с NFC нормализация
├── rust_core/src/
│   └── keywords_generated.rs      # Rust ключови думи (генерирана)
├── core/native/cpp/
│   └── keywords_generated.cpp     # C++ ключови думи (генерирана)
├── scripts/
│   └── generate_keywords.py       # Генератор на ключови думи
└── docs/
    └── CODING_STANDARD.md         # Пълна документация
```

## 📚 Документация

За пълна документация вижте:
- [CODING_STANDARD.md](docs/CODING_STANDARD.md) - Пълен стандарт с примери
- [data/keywords.yaml](data/keywords.yaml) - Централизирана таблица с ключови думи

## 🔧 Конфигурация

### Лексер конфигурация
```python
from core.lexer import LexerConfig

config = LexerConfig(
    decimal_separator=".",           # Десетичен разделител
    allow_comma_decimal=False,       # Разреши запетая като разделител
    normalize_nfc=True               # NFC нормализация (винаги активна)
)
```

### CI конфигурация
Всички CI jobs са конфигурирани с:
- `LANG=bg_BG.UTF-8`
- `LC_ALL=bg_BG.UTF-8`
- `PYTHONIOENCODING=utf-8`

## ✅ Чеклист

### Преди commit
- [ ] Всички файлове са в UTF-8
- [ ] Ключовите думи са нормализирани до NFC
- [ ] Тестовете минават под `LANG=bg_BG.UTF-8`
- [ ] Генерираните файлове са актуални (`python scripts/generate_keywords.py`)

### При добавяне на нова ключова дума
- [ ] Добави в `data/keywords.yaml`
- [ ] Регенерирай таблиците: `python scripts/generate_keywords.py`
- [ ] Тествай в Python, Rust и C++ лексери
- [ ] Обнови документацията

## 🧪 Тестване

```bash
# Тест на лексера
python3 -c "from core.lexer import lex; tokens = lex('ако условие тогава печат \"да\" край'); print(tokens)"

# Тест на NFC нормализация
python3 -c "from core.unicode_utils import normalize_to_nfc; print(normalize_to_nfc('ако'))"

# Тест на десетичен разделител
python3 -c "from core.lexer import lex, LexerConfig; config = LexerConfig(allow_comma_decimal=True); tokens = lex('нека x = 3,14', config); print([t.value for t in tokens if t.kind == 'NUM'])"
```

## 📝 Забележки

- Всички ключови думи се генерират автоматично от `data/keywords.yaml`
- NFC нормализацията е винаги активна в лексера
- Десетичният разделител по подразбиране е точка, но може да се активира поддръжка на запетая
- CI конфигурацията изисква българска локализация за всички тестове

## 🔗 Референции

- [Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [UTF-8 Encoding](https://en.wikipedia.org/wiki/UTF-8)
- [Python Unicode HOWTO](https://docs.python.org/3/howto/unicode.html)

---

**Дата на имплементация:** 2025-01-10  
**Версия:** 1.0  
**Статус:** ✅ Имплементиран

