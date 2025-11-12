# Security Audit Guide

## Преглед

Този документ описва security audit процеса за ЖАР проект, включително инструменти, методики и best practices.

## Инструменти

### Python Security

#### Bandit

**Описание:** Static security scanner за Python код

**Използване:**
```bash
bandit -r . -f json -o bandit-report.json --severity-level high
```

**Интеграция в CI:**
- `.github/workflows/security-scan.yml` - Python Security Scan job
- `.github/workflows/zhar-ci.yml` - Quality Gates job (Bandit scan)

**Конфигурация:**
- Skip: `B101` (assert_used), `B601` (shell_injection_subprocess)
- Severity level: High
- Confidence level: High

#### Safety

**Описание:** Dependency vulnerability scanner

**Използване:**
```bash
safety check --json --output safety-report.json
```

**Интеграция в CI:**
- `.github/workflows/security-scan.yml` - Dependency Security job

### Rust Security

#### cargo-audit

**Описание:** Dependency vulnerability scanner за Rust

**Използване:**
```bash
cd rust_core
cargo audit --json > cargo-audit-report.json
```

**Интеграция в CI:**
- `.github/workflows/security-scan.yml` - Rust Security Audit job

#### unwrap() Audit

**Описание:** Custom script за аудит на `unwrap()` използвания

**Използване:**
```bash
python3 scripts/audit_unwrap.py
```

**Интеграция в CI:**
- `.github/workflows/security-scan.yml` - Rust unwrap() Audit job

## Security Best Practices

### Python

#### 1. Избягване на опасни операции

**❌ Лошо:**
```python
eval(user_input)
exec(user_code)
subprocess.call(user_command, shell=True)
```

**✅ Добре:**
```python
# Използване на безопасни алтернативи
import ast
ast.literal_eval(user_input)  # Само литерали

# Безопасен subprocess
subprocess.run([command, arg1, arg2], shell=False)

# Използване на bridge система с security profiles
from core.bridges.python_bridge_isolated import IsolatedPythonBridge
from core.bridges.security import STRICT_PROFILE

bridge = IsolatedPythonBridge(profile=STRICT_PROFILE)
result = bridge.call("math.sqrt", [16])
```

#### 2. Валидация на входни данни

**❌ Лошо:**
```python
def process_file(filename):
    with open(filename, 'r') as f:
        return f.read()
```

**✅ Добре:**
```python
from pathlib import Path

def process_file(filename):
    # Валидация на пътя
    path = Path(filename).resolve()
    if not path.is_relative_to(ALLOWED_DIR):
        raise SecurityError("Access denied")
    
    with open(path, 'r') as f:
        return f.read()
```

#### 3. Безопасно съхранение на секрети

**❌ Лошо:**
```python
API_KEY = "secret-key-12345"  # Hardcoded secret
```

**✅ Добре:**
```python
import os

API_KEY = os.getenv("API_KEY")  # Environment variable
if not API_KEY:
    raise ValueError("API_KEY not set")
```

### Rust

#### 1. Избягване на unwrap() в production код

**❌ Лошо:**
```rust
let value = result.unwrap();
```

**✅ Добре:**
```rust
// Използване на proper error handling
let value = result.map_err(|e| ZharError::runtime(
    format!("Operation failed: {}", e),
    format!("Грешка при операция: {}", e),
))?;

// Или използване на safe_unwrap helper
use zhar_core::safe_error_handling::SafeUnwrap;
let value = result.safe_unwrap("operation")?;
```

#### 2. Изолация на unsafe код

**❌ Лошо:**
```rust
// unsafe в business logic
unsafe {
    let ptr = raw_ptr as *mut T;
    *ptr = value;
}
```

**✅ Добре:**
```rust
// unsafe само в FFI слой
mod ffi {
    extern "C" {
        pub fn c_function(ptr: *mut c_char) -> i32;
    }
}

// Safe wrapper
pub fn safe_function(data: &str) -> Result<i32, Error> {
    let c_str = CString::new(data)?;
    unsafe {
        let result = ffi::c_function(c_str.as_ptr());
        if result == 0 {
            Ok(result)
        } else {
            Err(Error::from_code(result))
        }
    }
}
```

#### 3. Safety коментари за unsafe блокове

**✅ Добре:**
```rust
// SAFETY: This is safe because:
// 1. We validate the pointer before use
// 2. The lifetime is guaranteed by the caller
// 3. No concurrent access (single-threaded context)
unsafe {
    let value = *ptr;
}
```

## Security Scanning Workflow

### Автоматичен scanning

Security scanning се извършва автоматично при:
- Push към `main` или `develop` branches
- Pull requests към `main` или `develop`
- Weekly schedule (неделен scan)
- Manual trigger (`workflow_dispatch`)

### Резултати

Security scan резултатите се качват като artifacts:
- `bandit-security-report` - Bandit scan results
- `cargo-audit-report` - Rust dependency audit
- `rust-unwrap-audit-report` - unwrap() usage audit
- `safety-report` - Python dependency audit

### Failure Conditions

Build failва ако:
- Bandit намери HIGH или CRITICAL issues
- cargo-audit намери CRITICAL vulnerabilities
- Safety намери HIGH или CRITICAL vulnerabilities
- unwrap() calls в critical paths

## Remediation

### Python Security Issues

1. **Identify issue:** Проверка на Bandit report
2. **Understand risk:** Прочитане на issue description
3. **Fix issue:** Прилагане на security best practices
4. **Verify fix:** Re-run Bandit scan
5. **Document:** Документиране на fix в commit message

### Rust Security Issues

1. **Identify issue:** Проверка на cargo-audit или unwrap() audit
2. **Understand risk:** Прочитане на advisory или context
3. **Fix issue:** 
   - За dependencies: `cargo update` или `cargo audit fix`
   - За unwrap(): Замяна с proper error handling
4. **Verify fix:** Re-run security scan
5. **Document:** Документиране на fix в commit message

## Continuous Improvement

### Regular Audits

- **Weekly:** Automated security scans
- **Monthly:** Manual security review
- **Quarterly:** Penetration testing
- **Annually:** Full security audit

### Metrics

- **Security Issues Found:** Track over time
- **Time to Fix:** Average time to fix issues
- **Coverage:** Percentage of code covered by security scans
- **Compliance:** Adherence to security best practices

## Референции

- **Bandit Documentation:** https://bandit.readthedocs.io/
- **cargo-audit Documentation:** https://github.com/rustsec/rustsec
- **Safety Documentation:** https://pyup.io/safety/
- **Security Best Practices:** `docs/SECURITY.md`
- **FFI/Bridges Security:** `docs/FFI_BRIDGES_MATURITY.md`
- **Python Bridge Isolation:** `docs/PYTHON_BRIDGE_ISOLATION.md`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v1.0.0

