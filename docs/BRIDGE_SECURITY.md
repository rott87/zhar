# ЖАР Bridge Security Profiles - Документация v2.1.0

## 🛡️ Преглед

ЖАР Bridge системата предлага **3 предефинирани security профила** за различни use cases - от максимална сигурност до development удобство.

**Дефолт**: `strict` профил за максимална сигурност в production.

## 📋 Профили Overview

| Профил | Сигурност | Performance | Use Case | Production Ready |
|:-------|:----------|:------------|:---------|:-----------------|
| `strict` | 🔴 Максимална | 🟡 Ограничена | Public APIs, Critical systems | ✅ Yes |
| `sandboxed` | 🟡 Висока | 🟢 Добра | Standard production | ✅ Yes |  
| `open` | 🔴 Минимална | 🟢 Максимална | Development, Testing | ❌ **NO** |

---

## 🔐 Strict Profile

**Максимална сигурност** - само основни математически операции.

### ⚙️ Настройки

```python
timeout: 2.0s
max_memory_mb: 32MB
max_calls_per_second: 10
sandbox_enabled: True
filesystem_access: False
network_access: False
eval_allowed: False
```

### 📦 Позволени модули (само)
```python
math, random, datetime, decimal, fractions,
statistics, collections, itertools, operator
```

### 🚫 Блокирани операции
- Всички file I/O операции
- Network calls
- Dynamic code execution (eval, exec)  
- System calls и subprocess
- Import на external модули

### 💼 Use Cases
✅ **Подходящ за:**
- Public API endpoints
- Обработка на недоверени данни
- Educational sandboxes
- Critical production системи

❌ **НЕ използвайте за:**
- ML inference с external libraries
- File processing workflows
- Development и debugging

### 🔧 Активиране

```bash
# Environment variable
export ZHAR_SECURITY_PROFILE=strict

# Python код
from core.bridges.security import get_profile
config = get_profile("strict").to_bridge_config()
bridge = PythonBridge(config)
```

---

## 🏗️ Sandboxed Profile

**Балансиран режим** със sandbox - подходящ за повечето production случаи.

### ⚙️ Настройки

```python
timeout: 5.0s
max_memory_mb: 128MB
max_calls_per_second: 50  
sandbox_enabled: True
filesystem_access: False
network_access: False
eval_allowed: False
```

### 📦 Позволени модули
```python
# Всички от strict +
numpy, pandas, scipy, matplotlib, sklearn,
json, csv, base64, hashlib, hmac
```

### 🚫 Блокирани операции
- File I/O (освен temporary)
- Network calls
- Dynamic code execution
- Dangerous system modules

### 💼 Use Cases
✅ **Подходящ за:**
- Standard production deployment
- ML inference в controlled среда
- Data processing pipelines
- Semi-trusted code execution

❌ **НЕ използвайте за:**
- Web scraping (blocked network)
- File system operations
- Dynamic module loading

### 🔧 Активиране

```bash
export ZHAR_SECURITY_PROFILE=sandboxed
```

```python
from core.bridges.security import apply_security_profile

@apply_security_profile(profile_name="sandboxed")
class MyBridge(PythonBridge):
    pass
```

---

## 🚨 Open Profile

**Development режим** - минимални ограничения (**НЕ за production!**)

### ⚠️ ВНИМАНИЕ
> **OPEN профил НЕ е подходящ за production среди!**  
> Използвайте САМО за development и testing!

### ⚙️ Настройки

```python
timeout: 30.0s
max_memory_mb: 512MB  
max_calls_per_second: 1000
sandbox_enabled: False
filesystem_access: True
network_access: True
eval_allowed: True
```

### 📦 Модули
- **Всички модули позволени** (освен explicit dangerous)
- Dynamic imports разрешени
- Full stdlib access

### 💼 Use Cases
✅ **Подходящ за:**
- Local development
- Testing и debugging
- Prototyping  
- Internal tools

❌ **НИКОГА не използвайте за:**
- Production deployment
- Public APIs
- Processing untrusted data
- Multi-tenant systems

### 🔧 Активиране

```bash
# ⚠️ САМО за development!
export ZHAR_SECURITY_PROFILE=open
```

---

## 🛠️ Custom Profiles

Създавайте custom профили базирани на съществуващи:

```python
from core.bridges.security import create_custom_profile

# Базиран на sandboxed, но с повече memory
custom_profile = create_custom_profile(
    base_profile="sandboxed",
    name="ml_production", 
    max_memory_mb=256,
    allowed_modules=["torch", "tensorflow"]  # Добави ML frameworks
)

config = custom_profile.to_bridge_config()
```

### Environment Override
```bash
# Custom profile през environment
export ZHAR_SECURITY_PROFILE=sandboxed
export ZHAR_MAX_MEMORY_MB=256
export ZHAR_TIMEOUT=10
```

---

## 🔍 Profile Documentation & Validation

### Получаване на пълна документация
```python
from core.bridges.security import get_profile_documentation

docs = get_profile_documentation()
for profile_name, info in docs.items():
    print(f"{profile_name}: {info['description']}")
    print(f"Use cases: {info['use_cases']}")
    print(f"Warnings: {info['warnings']}")
```

### Валидиране на профили
```python
from core.bridges.security import validate_profile, get_profile

profile = get_profile("open")
warnings = validate_profile(profile)

if warnings:
    for warning in warnings:
        print(warning)
```

---

## 🔐 Препоръки за Production

### ✅ Best Practices

1. **Винаги започвайте с `strict`**
   ```python
   # Default поведение
   export ZHAR_SECURITY_PROFILE=strict
   ```

2. **Upgrade до `sandboxed` при нужда**
   ```python
   # Само ако strict е твърде ограничителен
   export ZHAR_SECURITY_PROFILE=sandboxed  
   ```

3. **Валидирайте профили преди deployment**
   ```python
   warnings = validate_profile(get_default_profile())
   if any("production" in w for w in warnings):
       raise SecurityError("Unsafe для production!")
   ```

4. **Мониторирайте security events**
   ```python
   profile = get_profile("strict")
   profile.log_denied_operations = True  # Enable security logging
   ```

### ❌ Избягвайте

1. **НИКОГА не използвайте `open` в production**
2. **НЕ правете `custom` профили по-слаби от `strict`**
3. **НЕ disabling sandbox в multi-tenant средах**

---

## 📊 Performance Impact

| Операция | Strict | Sandboxed | Open |
|:---------|:-------|:----------|:-----|
| Simple math calls | ~0.1ms | ~0.1ms | ~0.1ms |
| NumPy operations | ❌ Blocked | ~1-5ms | ~1-2ms |  
| File I/O | ❌ Blocked | ❌ Blocked | ~5-20ms |
| Network calls | ❌ Blocked | ❌ Blocked | ~100-1000ms |
| Security validation | ~0.01ms | ~0.05ms | ~0.001ms |

## 🆘 Troubleshooting

### "Module blocked" грешки
```python
# Проверете allowed_modules
profile = get_profile("strict")
print("Позволени модули:", profile.allowed_modules)

# Upgrade профил или създайте custom
custom = create_custom_profile(
    "strict",
    allowed_modules=profile.allowed_modules + ["your_module"]
)
```

### Timeout грешки
```python
# Увеличете timeout
custom = create_custom_profile("sandboxed", timeout=10.0)
```

### Memory limit грешки  
```python
# Увеличете memory limit
custom = create_custom_profile("sandboxed", max_memory_mb=256)
```

---

**📖 За повече детайли**: [ЖАР Bridge System Documentation](../BRIDGES.md)