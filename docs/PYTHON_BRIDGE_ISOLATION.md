# Python Bridge Process Isolation - Документация

## Преглед

Новата версия на Python bridge (`IsolatedPythonBridge`) използва **process isolation** чрез subprocess за гарантирана сигурност и resource limits. Това решава критичния проблем с in-process execution, който позволява достъп до host process.

## Проблем с старата имплементация

**Старата имплементация** (`core/bridges/python_bridge.py`):
- ❌ In-process execution (директно импортира модули)
- ❌ Няма process isolation
- ❌ Няма гарантирани resource limits
- ❌ Може да компрометира host система

**Новата имплементация** (`core/bridges/python_bridge_isolated.py`):
- ✅ Process isolation (subprocess.Popen)
- ✅ Resource limits (RLIMIT_CPU, RLIMIT_AS, RLIMIT_NOFILE)
- ✅ Timeout enforcement
- ✅ Security profiles интеграция
- ✅ Error handling и recovery

## Архитектура

### Python Server (`python_server.py`)

Изолиран subprocess, който:
- Чете заявки от stdin (JSON lines)
- Пише отговори в stdout (JSON lines)
- Прилага security ограничения (whitelist/blacklist)
- Сериализира резултати

**Protocol:**
```json
// Request
{"method": "call", "args": ["math.sqrt", 16]}
{"method": "import", "args": ["json"]}

// Response
{"ok": true, "result": 4.0}
{"ok": false, "error": "Модулът 'os' е забранен"}
```

### IsolatedPythonBridge

Bridge клас, който:
- Стартира Python server процеса
- Изпраща заявки чрез stdin
- Получава отговори чрез stdout
- Прилага resource limits (preexec_fn)
- Управлява timeout и error handling

## Активиране

### Environment Variable

За да активирате новата изолирана версия, задайте:

```bash
export ZHAR_PYTHON_BRIDGE_ISOLATED=1
```

### Python код

```python
from core.bridges.python_bridge_isolated import IsolatedPythonBridge
from core.bridges.security import STRICT_PROFILE

# Създаване на bridge с security профил
bridge = IsolatedPythonBridge(profile=STRICT_PROFILE)

# Извикване на функция
result = bridge.call("math.sqrt", [16])  # 4.0

# Импортиране на модул
module_info = bridge.import_module("json")
```

## Security Profiles

Новата имплементация поддържа security профили:

```python
from core.bridges.security import STRICT_PROFILE, SANDBOXED_PROFILE, OPEN_PROFILE

# Strict профил (максимална сигурност)
bridge = IsolatedPythonBridge(profile=STRICT_PROFILE)

# Sandboxed профил (балансиран)
bridge = IsolatedPythonBridge(profile=SANDBOXED_PROFILE)

# Open профил (development - НЕ за production!)
bridge = IsolatedPythonBridge(profile=OPEN_PROFILE)
```

## Resource Limits

Resource limits се задават чрез `_preexec_limits`:

- **CPU limit**: `RLIMIT_CPU` (секунди)
- **Memory limit**: `RLIMIT_AS` (bytes)
- **Open files**: `RLIMIT_NOFILE` (брой файлове)

**Забележка:** Resource limits работят само на Linux/Unix системи. На Windows не се прилагат.

## Миграция

### Стара имплементация (in-process)

```python
from core.bridges.python_bridge import PythonBridge

bridge = PythonBridge(safe=True)
result = bridge.call("math.sqrt", [16])
```

### Нова имплементация (isolated)

```python
from core.bridges.python_bridge_isolated import IsolatedPythonBridge
from core.bridges.security import get_default_profile

bridge = IsolatedPythonBridge(profile=get_default_profile())
result = bridge.call("math.sqrt", [16])
```

### Backward Compatibility

За backward compatibility, старата `PythonBridge` клас може да се използва:

```python
from core.bridges.python_bridge_isolated import PythonBridge

# Ако ZHAR_PYTHON_BRIDGE_ISOLATED=1, използва новата имплементация
# Иначе използва старата имплементация
bridge = PythonBridge(safe=True)
result = bridge.call("math.sqrt", [16])
```

## Тестване

### Базов тест

```python
from core.bridges.python_bridge_isolated import IsolatedPythonBridge
from core.bridges.security import STRICT_PROFILE

bridge = IsolatedPythonBridge(profile=STRICT_PROFILE)

# Тест за функция
result = bridge.call("math.sqrt", [16])
assert result == 4.0

# Тест за забранен модул
try:
    bridge.call("os.system", ["rm -rf /"])
    assert False, "Трябва да хвърли грешка"
except RuntimeError as e:
    assert "забранен" in str(e).lower()
```

### Resource Limits тест

```python
import time
from core.bridges.python_bridge_isolated import IsolatedPythonBridge
from core.bridges.security import STRICT_PROFILE

bridge = IsolatedPythonBridge(profile=STRICT_PROFILE)

# Тест за timeout
try:
    bridge.call("time.sleep", [10])  # STRICT_PROFILE има timeout 2s
    assert False, "Трябва да хвърли timeout"
except RuntimeError as e:
    assert "timeout" in str(e).lower()
```

## Ограничения

### Windows

- ❌ Resource limits не работят (не поддържат `resource` модул)
- ⚠️ Process isolation работи, но без limits
- ✅ Security profiles работят

### Linux/Unix

- ✅ Resource limits работят
- ✅ Process isolation работи
- ✅ Security profiles работят

## Производителност

Новата имплементация е по-бавна от старата поради:
- Process overhead (subprocess creation)
- JSON serialization/deserialization
- Inter-process communication

**Препоръка:**
- За production: Използвайте новата имплементация (security > performance)
- За development: Можете да използвате старата имплементация

## Безопасност

### Гаранции

- ✅ Process isolation (не може да компрометира host)
- ✅ Resource limits (CPU, memory, files)
- ✅ Timeout enforcement
- ✅ Security profiles (whitelist/blacklist)
- ✅ Safe value serialization

### Рискове

- ⚠️ JSON serialization може да изтече информация (не сериализираме модули)
- ⚠️ Resource limits не работят на Windows
- ⚠️ Timeout race conditions (thread-based timeout може да не спре процеса)

## Следващи стъпки

1. **Filesystem sandboxing** - Chroot или namespaces
2. **Network sandboxing** - Firewall rules или network namespaces
3. **CPU cgroups** - Guaranteed CPU limits
4. **Memory cgroups** - Guaranteed memory limits
5. **Агресивни тестове** - Security fuzzing, resource exhaustion

## Референции

- **FFI/Bridges Maturity**: `docs/FFI_BRIDGES_MATURITY.md`
- **Security Profiles**: `core/bridges/security.py`
- **Base Bridge**: `core/bridges/base.py`
- **Python Server**: `core/bridges/python_server.py`
- **Isolated Bridge**: `core/bridges/python_bridge_isolated.py`

---

**Последна актуализация:** 2024-11-12  
**Версия:** v1.0.0

