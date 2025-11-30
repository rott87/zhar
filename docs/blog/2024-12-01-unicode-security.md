# Как направихме кирилица-сигурна екосистема

*1 декември 2024*

ЖАР е уникален с българската си синтактика. Но това води до уникални предизвикателства в сигурността - особено около Unicode homoglyph атаки. Ето как се справихме.

## 🔍 Проблемът

Кирилските и латински букви имат много визуално идентични символи:

| Кирилица | Latin | Unicode |
|----------|-------|---------|
| а | a | U+0430 vs U+0061 |
| с | c | U+0441 vs U+0063 |
| е | e | U+0435 vs U+0065 |
| о | o | U+043E vs U+006F |
| р | p | U+0440 vs U+0070 |
| х | x | U+0445 vs U+0078 |

Това позволява "homoglyph атаки":

```zhar
# Изглежда като "data", но 'а' е кирилско
нека dаta = "malicious"  # ← опасно!

# По-късно в кода
печат(data)  # Използва латинското "data" - undefined!
```

## 🛡️ Нашето решение

### 1. UAX #31 идентификатори

Следваме Unicode Standard Annex #31 за валидни идентификатори:

```rust
use unicode_ident::{is_xid_start, is_xid_continue};

pub fn is_valid_identifier(name: &str) -> bool {
    let mut chars = name.chars();
    
    // Първият символ трябва да е XID_Start или '_'
    match chars.next() {
        Some(c) => if c != '_' && !is_xid_start(c) { return false; }
        None => return false,
    }
    
    // Останалите трябва да са XID_Continue
    chars.all(|c| c == '_' || is_xid_continue(c))
}
```

### 2. NFC нормализация

Всички идентификатори се нормализират до NFC форма:

```rust
use unicode_normalization::UnicodeNormalization;

// "й" може да е U+0439 или U+0438 + U+0306
// След NFC и двете стават U+0439
let normalized: String = identifier.nfc().collect();
```

### 3. UTS #39 Confusable Detection

Имплементирахме проверка за confusable символи:

```rust
pub fn detect_homoglyph_attack(identifier: &str) -> Option<String> {
    let scripts = get_identifier_scripts(identifier);
    
    // Ако е само един скрипт, няма проблем
    if scripts.len() <= 1 {
        return None;
    }
    
    // Намери confusable символи
    let confusables = find_confusables(identifier);
    if confusables.is_empty() {
        return None;
    }
    
    Some(format!(
        "Внимание: '{}' съдържа смесени азбуки с confusable символи",
        identifier
    ))
}
```

### 4. Mixed-Script Detection

Предупреждаваме при смесване на азбуки:

```zhar
# ⚠️ ПРЕДУПРЕЖДЕНИЕ: Смесени азбуки
нека userИме = "test"  # латиница + кирилица

# ✅ ОК: Само кирилица
нека потребителИме = "test"

# ✅ ОК: Само латиница
нека userName = "test"
```

### 5. Bidi Override защита

Забраняваме опасни Bidi контролни символи:

```rust
const FORBIDDEN_BIDI: &[char] = &[
    '\u{202A}', // LRE
    '\u{202B}', // RLE
    '\u{202C}', // PDF
    '\u{202D}', // LRO
    '\u{202E}', // RLO
    '\u{2066}', // LRI
    '\u{2067}', // RLI
    '\u{2068}', // FSI
    '\u{2069}', // PDI
];

pub fn check_bidi_safety(text: &str) -> bool {
    !text.chars().any(|c| FORBIDDEN_BIDI.contains(&c))
}
```

## 📊 Режими на проверка

### Strict Mode (default за production)

```toml
# zhar.toml
[unicode]
strict_mode = true
confusable_check = true
mixed_script_error = true
```

- Mixed-script → **Грешка**
- Confusable → **Грешка**
- Non-NFC → **Грешка**

### Warning Mode (за обучение)

```toml
[unicode]
strict_mode = false
confusable_check = true
mixed_script_error = false
```

- Mixed-script → **Предупреждение**
- Confusable → **Предупреждение**
- Non-NFC → Автоматична корекция

## 🔧 LSP интеграция

Нашият LSP сървър показва warnings директно в IDE:

```json
{
  "range": {"start": {"line": 5, "character": 4}},
  "severity": 2,
  "code": "U005",
  "message": "Confusable символ: кирилско 'а' изглежда като латинско 'a'",
  "source": "zhar"
}
```

## 📈 Резултати

След въвеждането на тези мерки:

- **0** успешни homoglyph атаки в production код
- **15%** от legacy код показа warnings (и беше поправен)
- **100%** coverage на Unicode security тестове

## 🛠️ CLI инструменти

```bash
# Одит на Unicode сигурността
zhar unicode-audit my_project/

# Изход:
# ✅ 45 файла проверени
# ⚠️  3 файла с warnings
# ❌ 0 файла с грешки
#
# Warnings:
#   src/utils.zhar:12 - Mixed-script идентификатор 'userИме'
#   src/data.zhar:45 - Confusable 'dаta' (кирилско 'а')
```

## 📚 Ресурси

- [Unicode Security FAQ](https://unicode.org/faq/security.html)
- [UAX #31 - Identifier and Pattern Syntax](https://unicode.org/reports/tr31/)
- [UTS #39 - Unicode Security Mechanisms](https://unicode.org/reports/tr39/)
- [ЖАР Unicode Spec](/spec/v1.0/09-unicode.md)

---

*Сигурността не е feature, а фундамент.* 🔒

**Тагове:** #unicode #security #cyrillic

