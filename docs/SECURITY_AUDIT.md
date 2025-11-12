# Security Audit Documentation

## Преглед

ЖАР използва автоматизирани security scanning инструменти за откриване на потенциални security vulnerabilities в кода.

## Инструменти

### Python Security Scanning

#### Bandit

**Описание:** Bandit е security linter за Python код, който открива common security issues.

**Използване:**
```bash
# Ръчно сканиране
bandit -r . -f json -o bandit-report.json --severity-level high

# С наш security audit script
python scripts/security_audit.py
```

**Интеграция в CI:**
- Автоматично се изпълнява в `quality-gates` job
- Фейлва build-а ако се намерят HIGH/CRITICAL issues
- Генерира JSON отчет за анализ

### Rust Security Scanning

#### cargo-audit

**Описание:** cargo-audit проверява Rust dependencies за известни vulnerabilities.

**Използване:**
```bash
# Инсталиране
cargo install cargo-audit --locked

# Изпълняване
cargo audit --deny warnings
```

**Интеграция в CI:**
- Автоматично се изпълнява в `rust-security.yml` workflow
- Проверява `Cargo.lock` за vulnerabilities
- Фейлва build-а ако се намерят CRITICAL/HIGH vulnerabilities

#### cargo-deny

**Описание:** cargo-deny проверява licenses, bans, и sources на dependencies.

**Използване:**
```bash
# Инсталиране
cargo install cargo-deny --locked

# Изпълняване
cargo deny check licenses
cargo deny check bans
cargo deny check sources
```

**Интеграция в CI:**
- Автоматично се изпълнява в `rust-security.yml` workflow
- Проверява license compatibility
- Проверява забранени dependencies
- Проверява sources на dependencies

#### Clippy Security Lints

**Описание:** Clippy предоставя security-focused lints за Rust код.

**Използване:**
```bash
# Изпълняване на security lints
cargo clippy --all-targets --all-features -- \
  -W clippy::unwrap_used \
  -W clippy::expect_used \
  -W clippy::panic \
  -W clippy::unreachable
```

**Интеграция в CI:**
- Автоматично се изпълнява в `rust-security.yml` workflow
- Предупреждава за unwrap()/expect() използване
- Предупреждава за panic! използване

### C++ Security Scanning

#### Manual Audit

**Описание:** Ръчна проверка за небезопасни C++ функции.

**Проверявани patterns:**
- `malloc` / `free` (без проверка)
- `strcpy` (използвайте `strncpy`)
- `sprintf` (използвайте `snprintf`)
- `gets` (опасно!)

**Използване:**
```bash
# С наш security audit script
python scripts/security_audit.py
```

## Security Audit Script

### Описание

`scripts/security_audit.py` е комплексен security audit script, който:

1. **Проверява Rust код:**
   - Намира всички `unwrap()` и `expect()` calls
   - Намира всички `unsafe` блокове
   - Игнорира тестове и benchmarks

2. **Проверява Python код:**
   - Изпълнява Bandit scan
   - Парсва и анализира резултатите

3. **Проверява C++ код:**
   - Намира небезопасни функции (malloc, strcpy, etc.)
   - Предупреждава за потенциални security issues

4. **Генерира отчет:**
   - JSON отчет с всички намерени issues
   - Summary с броя issues по категории
   - Препоръки за подобряване

### Използване

```bash
# Ръчно изпълняване
python scripts/security_audit.py

# В CI (автоматично)
# Изпълнява се в quality-gates job
```

### Резултати

Script-ът генерира `security-audit-report.json` с:
- Summary на всички issues
- Детайлен списък на unwrap() calls
- Детайлен списък на unsafe блокове
- Bandit отчет
- C++ issues

### Exit Codes

- `0`: Security audit passed (малко issues)
- `1`: Security audit failed (много issues > 100)
- `>1`: Warnings (среден брой issues 50-100)

## CI/CD Integration

### Python Security

**Workflow:** `.github/workflows/zhar-ci.yml`

**Job:** `quality-gates`

**Steps:**
1. Run Bandit scan
2. Run comprehensive security audit
3. Upload security reports

### Rust Security

**Workflow:** `.github/workflows/rust-security.yml`

**Jobs:**
1. `security-audit` - Security audit на Rust код
2. `dependency-scan` - Dependency vulnerability scan

**Steps:**
1. Run cargo-audit
2. Run cargo-deny
3. Check for unwrap() calls
4. Check for unsafe blocks
5. Run clippy with security lints
6. Generate security report

## Best Practices

### Rust

1. **Избягвайте unwrap() в критични пътеки:**
   ```rust
   // ❌ Лошо
   let value = result.unwrap();
   
   // ✅ Добре
   let value = result?;
   // или
   let value = result.map_err(|e| ZharError::runtime(...))?;
   ```

2. **Използвайте safe error handling:**
   ```rust
   // Използвайте SafeUnwrap trait
   use crate::safe_error_handling::SafeUnwrap;
   let value = result.safe_unwrap("context")?;
   ```

3. **Документирайте unsafe блокове:**
   ```rust
   // SAFETY: Този блок е безопасен защото...
   unsafe {
       // код
   }
   ```

4. **Избягвайте panic!:**
   ```rust
   // ❌ Лошо
   panic!("Error!");
   
   // ✅ Добре
   return Err(ZharError::runtime(...));
   ```

### Python

1. **Избягвайте eval() и exec():**
   ```python
   # ❌ Лошо
   eval(user_input)
   
   # ✅ Добре
   # Използвайте безопасни алтернативи
   ```

2. **Валидирайте input:**
   ```python
   # ✅ Добре
   if not isinstance(value, str):
       raise ValueError("Expected string")
   ```

3. **Използвайте безопасни функции:**
   ```python
   # ❌ Лошо
   subprocess.call(["rm", "-rf", user_path])
   
   # ✅ Добре
   # Валидирайте и sanitize user_path
   ```

### C++

1. **Избягвайте небезопасни функции:**
   ```cpp
   // ❌ Лошо
   strcpy(dest, src);
   
   // ✅ Добре
   strncpy(dest, src, dest_size - 1);
   dest[dest_size - 1] = '\0';
   ```

2. **Използвайте smart pointers:**
   ```cpp
   // ❌ Лошо
   int* ptr = malloc(sizeof(int));
   
   // ✅ Добре
   auto ptr = std::make_unique<int>();
   ```

3. **Проверявайте bounds:**
   ```cpp
   // ✅ Добре
   if (index >= 0 && index < array_size) {
       array[index] = value;
   }
   ```

## Регулярни Security Audits

### Schedule

- **Weekly:** Автоматичен security audit (GitHub Actions schedule)
- **On PR:** Security audit за всички PR-и
- **On Release:** Пълна security audit преди release

### Manual Audits

```bash
# Пълна security audit
python scripts/security_audit.py

# Rust-specific audit
cargo audit --deny warnings
cargo deny check

# Python-specific audit
bandit -r . -f json -o bandit-report.json
```

## Reporting

### Security Issues

Ако намерите security vulnerability:

1. **НЕ създавайте public issue**
2. **Създайте private security advisory** в GitHub
3. **Опишете проблема детайлно**
4. **Предложете fix** (ако е възможно)

### Security Reports

Security reports се генерират автоматично в CI:

- `security-audit-report.json` - Пълен security audit отчет
- `bandit-report.json` - Bandit scan отчет
- `audit-report.json` - Rust dependency audit отчет

## Референции

- **Bandit:** https://bandit.readthedocs.io/
- **cargo-audit:** https://github.com/rustsec/cargo-audit
- **cargo-deny:** https://github.com/EmbarkStudios/cargo-deny
- **Clippy:** https://github.com/rust-lang/rust-clippy
- **Security Audit Script:** `scripts/security_audit.py`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v1.0.0

