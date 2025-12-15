# Unicode Policy за Build/Config Файлове

**Версия:** 3.1.0  
**Дата:** 2025-12-15  
**Статус:** Нормативен документ

---

## Преглед

Build и config файлове (`pyproject.toml`, CI yaml, registry policies) трябва да следват строги Unicode правила за предотвратяване на security проблеми и объркване.

---

## Правила

### 1. NFC Нормализация (Задължително)

**Всички config файлове трябва да са в NFC форма.**

```python
from unicodedata import normalize

# Проверка
text = file.read_text(encoding='utf-8')
if text != normalize('NFC', text):
    raise UnicodeError("File is not in NFC form")
```

**Защо?**
- NFC е стандартната форма за Unicode текст
- Предотвратява проблеми при сравнение
- Гарантира еднозначност

### 2. Забрана на Confusables (Задължително)

**Config файлове не могат да съдържат confusable символи.**

Confusables са символи от различни азбуки които изглеждат идентично:

| Кирилица | Латиница | Unicode |
|----------|----------|---------|
| а | a | U+0430 vs U+0061 |
| с | c | U+0441 vs U+0063 |
| о | o | U+043E vs U+006F |
| р | p | U+0440 vs U+0070 |

**Пример за проблем:**
```toml
# pyproject.toml
[project]
name = "my-pаckage"  # ❌ 'а' е кирилско U+0430, не латинско 'a' U+0061
```

**Решение:**
- Използвай само една азбука в config файлове
- За ASCII-only config файлове: използвай само латиница
- За коментари с кирилица: използвай само кирилица

### 3. Strict Allowlist (Рекомендувано)

**Config файлове трябва да използват само разрешени Unicode символи.**

**Разрешени:**
- ASCII (0x00-0x7F) - винаги разрешен
- Кирилица (U+0400-U+04FF) - само за коментари/описания
- Unicode категории: Lu, Ll, Lt, Lm, Lo, Nd, Nl, Pc, Pd, Ps, Pe, Pi, Pf, Po, Sm, Sc, Sk, So, Zs

**Забранени:**
- Emoji
- Control символи (освен whitespace)
- Bidirectional override символи
- Други скриптове (освен латиница и кирилица)

---

## Валидация

### Скрипт

```bash
# Валидиране на config файл
python scripts/validate_unicode_config.py pyproject.toml

# Строга валидация (strict allowlist)
python scripts/validate_unicode_config.py pyproject.toml --strict-allowlist

# Автоматично поправяне на NFC
python scripts/validate_unicode_config.py pyproject.toml --fix-nfc
```

### CI Integration

**Workflow:** `.github/workflows/unicode-config-check.yml`

Автоматично валидира:
- `pyproject.toml`
- `.github/workflows/*.yml`
- `zpm/**/*.toml`, `zpm/**/*.yaml`, `zpm/**/*.yml`

**Fail Policy:**
- Ако config файл не е в NFC форма → ❌ Fail
- Ако config файл съдържа confusables → ❌ Fail
- Ако config файл използва неразрешени Unicode символи → ❌ Fail (с `--strict-allowlist`)

---

## Примери

### ✅ Валидни

```toml
# pyproject.toml
[project]
name = "zhar"  # ASCII only
description = "Български програмен език"  # ASCII + кирилица в коментар/описание
```

```yaml
# .github/workflows/ci.yml
name: CI
on:
  push:
    branches: [main]  # ASCII only
```

### ❌ Невалидни

```toml
# pyproject.toml
[project]
name = "my-pаckage"  # ❌ Confusable: 'а' е кирилско U+0430
```

```yaml
# .github/workflows/ci.yml
name: CI 🚀  # ❌ Emoji не е разрешен
```

---

## Имплементация

### Python

```python
from scripts.validate_unicode_config import validate_file_unicode
from pathlib import Path

is_valid, errors = validate_file_unicode(
    Path("pyproject.toml"),
    strict_allowlist=True,
    fail_on_confusables=True
)

if not is_valid:
    for error in errors:
        print(f"Error: {error}")
```

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: validate-unicode-config
        name: Validate Unicode in config files
        entry: python scripts/validate_unicode_config.py
        language: system
        files: ^(pyproject\.toml|\.github/workflows/.*\.yml|zpm/.*\.(toml|yaml|yml))$
```

---

## Best Practices

1. ✅ **Винаги използвай NFC нормализация**
   - При създаване на config файл
   - При редактиране на config файл

2. ✅ **Избягвай confusables**
   - Използвай само една азбука
   - За ASCII-only config: само латиница

3. ✅ **Валидирай преди commit**
   - Изпълни `validate_unicode_config.py`
   - Или използвай pre-commit hook

4. ✅ **CI валидация**
   - Всички config файлове се валидират автоматично
   - Fail ако не отговарят на правилата

---

## Troubleshooting

### "File is not in NFC form"

**Решение:**
```bash
python scripts/validate_unicode_config.py file.toml --fix-nfc
```

### "Confusable found"

**Решение:**
- Провери дали използваш правилния символ
- За ASCII-only config: използвай само латиница
- За коментари: използвай само кирилица или само латиница

### "Unallowed Unicode character"

**Решение:**
- Премахни emoji или други неразрешени символи
- Използвай само ASCII + разрешена кирилица

---

## References

- [Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- [UTS #39 - Unicode Security Mechanisms](https://unicode.org/reports/tr39/)
- [NFC Normalization](https://en.wikipedia.org/wiki/Unicode_equivalence#Normalization)

---

**ЖАР** – Българският програмен език 🇧🇬🔥

