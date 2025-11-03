# Спринт 4: Bridges 1.1 — Безопасност и унификация

**Период:** 17 ноември — 23 ноември, 2025  
**Фокус:** Подобряване на безопасността и унификация на FFI мостовете  
**Статус:** 🚧 В процес

---

## 🎯 Цели на спринта

Спринт 4 се фокусира върху подобряването на архитектурата и безопасността на FFI мостовете (Python, Ruby, PHP), като въвежда единен синтаксис, надеждни timeout механизми и многослойна security защита.

### Основни направления:
- **Унификация**: Единен синтаксис за всички мостове
- **Безопасност**: Sandbox изпълнение с resource limits
- **Надеждност**: Timeout система и error handling
- **Тестиране**: Обширни smoke и security тестове

---

## 📋 Deliverables

### 1. 🔗 Единен спецификатор синтаксис
**Цел**: Унифициране на начина за извикване на функции във всички мостове

**Спецификация**:
```zhar
// Модул функции
резултат = БриджВикай("python::math.sqrt", 16)      // math.sqrt(16)
текст = БриджВикай("ruby::String.upcase", "hello")   // "hello".upcase
хаш = БриджВикай("php::hash", "md5", "data")        // hash("md5", "data")

// Класови методи (статични)
обект = БриджВикай("python::datetime.now")          // datetime.now()
стойност = БриджВикай("ruby::Time.now")             // Time.now

// Инстанция методи
обект = БриджВикай("python::datetime.now")
година = БриджВикай("python::datetime.year", обект)  // obj.year

// Нов синтаксис (препоръчан)
резултат = БриджВикай("python::math::sqrt", 16)     // :: разделител
клас = БриджВикай("ruby::Time.now")                 // . за класови методи  
метод = БриджВикай("python::obj#year", обект)       // # за инстанция методи
```

**Имплементация**:
- Разширяване на lexer със `::`, `.`, `#` tokens
- Parser поддръжка за bridge specifiers
- Compiler генериране на правилни bridge calls
- VM routing към съответния мост

### 2. ⏱️ Timeout система по подразбиране
**Цел**: Всички мостови операции имат 5s timeout по подразбиране

**Спецификация**:
```zhar
// Автоматичен timeout 5s
резултат = БриджВикай("python::time.sleep", 3)      // ОК, под 5s
резултат = БриджВикай("python::time.sleep", 10)     // ГрешкаTimeout

// Конфигуриране на timeout
КонфигурирайБридж("python", "timeout", 10)          // 10s за Python
КонфигурирайБридж("ruby", "timeout", 2)             // 2s за Ruby
КонфигурирайБридж("php", "timeout", 1)              // 1s за PHP
```

**Имплементация**:
- Bridge configuration система
- Process timeout monitoring
- Graceful termination при timeout
- Error reporting със специфичните детайли

### 3. 🔒 Sandbox изпълнение (runas)
**Цел**: Всички мостови операции се изпълняват под `zhar_sandbox` user

**Спецификация**:
```bash
# Системна настройка
sudo useradd -r -s /bin/false zhar_sandbox
sudo mkdir -p /var/lib/zhar/sandbox
sudo chown zhar_sandbox:zhar_sandbox /var/lib/zhar/sandbox
sudo chmod 750 /var/lib/zhar/sandbox
```

**Bridge изпълнение**:
```zhar
// Автоматично runas zhar_sandbox
резултат = БриджВикай("python::os.getcwd")          // /var/lib/zhar/sandbox
файлове = БриджВикай("python::os.listdir", ".")     // sandbox съдържание
```

**Имплементация**:
- Process spawning с setuid/setgid
- Working directory в sandbox
- Isolated filesystem view
- User permission validation

### 4. 📊 Resource limits (rlimit/cgroups)
**Цел**: Системно ниво ограничения за memory, CPU, file handles

**Спецификация**:
```yaml
# config/bridge_limits.toml
[python]
max_memory = "128MB"      # RLIMIT_AS
max_cpu_time = "5s"       # RLIMIT_CPU  
max_files = 50            # RLIMIT_NOFILE
max_processes = 1         # RLIMIT_NPROC

[ruby] 
max_memory = "64MB"
max_cpu_time = "3s"
max_files = 25
max_processes = 1

[php]
max_memory = "32MB" 
max_cpu_time = "2s"
max_files = 15
max_processes = 1
```

**Имплементация**:
- setrlimit() calls преди exec
- cgroup v2 integration (опционално)
- ulimit wrapper scripts
- Resource monitoring и reporting

### 5. 🛡️ Python safe-mode
**Цел**: Забрана на subprocess модул и ограничаване на файлов достъп

**Спецификация**:
```python
# Забранени модули
BLOCKED_MODULES = [
    'subprocess', 'os.system', 'popen', 'spawn',
    'socket', 'urllib', 'requests',          # мрежа  
    'multiprocessing', 'threading',          # паралелизъм
    'ctypes', 'cffi', '_cffi_backend',      # C extensions
    'imp', 'importlib._bootstrap',           # dynamic imports
    'sys.exit', 'quit', 'exit'              # изход
]

# Позволени файлове (whitelist)
ALLOWED_PATHS = [
    '/var/lib/zhar/sandbox/',               # работна директория
    '/usr/lib/python3.*/site-packages/',   # стандартни библиотеки
    '/tmp/zhar_*',                          # временни файлове  
]
```

**Имплементация**:
- Custom import hook система
- sys.meta_path modification
- Filesystem access control
- Restricted builtins namespace

### 6. 🧪 Smoke тестове за мостовете  
**Цел**: 10+ smoke теста за всеки мост, покриващи основни операции

**Python тестове**:
```zhar
// test_bridge_python_smoke.zhar
// Тест 1: Основни математически операции
резултат = БриджВикай("python::math::sqrt", 16)
Очаквай(резултат, 4.0)

// Тест 2: String операции  
текст = БриджВикай("python::str::upper", "hello")
Очаквай(текст, "HELLO")

// Тест 3: List операции
дължина = БриджВикай("python::len", [1, 2, 3])
Очаквай(дължина, 3)

// Тест 4: DateTime
сега = БриджВикай("python::datetime::now")
година = БриджВикай("python::datetime#year", сега)
Очаквай(година >= 2025, истина)

// Тест 5: JSON операции
json = БриджВикай("python::json::dumps", {"key": "value"})
обратно = БриджВикай("python::json::loads", json)
Очаквай(обратно["key"], "value")
```

**Ruby тестове**:
```zhar  
// test_bridge_ruby_smoke.zhar
// Подобни тестове за Ruby специфични операции
```

**PHP тестове**:
```zhar
// test_bridge_php_smoke.zhar  
// Подобни тестове за PHP специфични операции
```

### 7. ⚠️ Негативни тестове
**Цел**: Тестове за timeout и забранени операции, които трябва да минават

**Timeout тестове**:
```zhar
// test_bridge_timeout.zhar
опитай {
    резултат = БриджВикай("python::time.sleep", 10)  // > 5s timeout
    Печат("ГРЕШКА: timeout не работи!")
} хвани ГрешкаTimeout като е {
    Печат("ОК: timeout хванат правилно")
    Очаквай(е["timeout"], 5.0)
}
```

**Security тестове**:
```zhar
// test_bridge_security.zhar  
опитай {
    резултат = БриджВикай("python::subprocess.run", ["ls", "/"])
    Печат("ГРЕШКА: subprocess не е блокиран!")
} хвани ГрешкаБезопасност като е {
    Печат("ОК: subprocess блокиран правилно")
}

опитай {
    файл = БриджВикай("python::open", "/etc/passwd", "r")
    Печат("ГРЕШКА: системен файл достъпен!")  
} хвани ГрешкаФайл като е {
    Печат("ОК: системен файл блокиран")
}
```

---

## 🎯 Definition of Done (DoD)

### Функционални критерии:
- [ ] **Единен синтаксис**: `МОДУЛ::функция`, `Клас.метод`, `Клас#метод` работи за всички мостове
- [ ] **5s timeout**: Всички мостови операции имат автоматичен timeout  
- [ ] **Sandbox изпълнение**: Процесите се стартират като `zhar_sandbox` user
- [ ] **Resource limits**: rlimit/cgroups/ulimit ограничават memory/CPU/files
- [ ] **Python safe-mode**: subprocess забранен, whitelist файлови операции

### Тестови критерии:
- [ ] **10+ smoke теста/мост**: Основни операции покрити за Python/Ruby/PHP
- [ ] **Негативни тестове минават**: Timeout и security ограничения работят правилно
- [ ] **Performance тестове**: Мостовете работят под определените resource limits
- [ ] **Integration тестове**: Единен синтаксис работи във всички сценарии

### Технически критерии:
- [ ] **Документация**: Пълна спецификация на bridge API и security model  
- [ ] **Configuration**: Bridge settings като TOML конфигурация
- [ ] **Error handling**: Ясни съобщения за timeout, security и resource грешки
- [ ] **Backwards compatibility**: Старите bridge извиквания работят

---

## 🗺️ Работен план

### Ден 1-2 (17-18 ноември): Архитектура и планиране
- [x] Създаване на Sprint 4 документация
- [ ] Проектиране на единен спецификатор синтаксис
- [ ] Bridge configuration система дизайн
- [ ] Security model спецификация

### Ден 3-4 (19-20 ноември): Core имплементация  
- [ ] Lexer/Parser разширения за bridge синтаксис
- [ ] Compiler поддръжка за нови bridge calls
- [ ] VM routing система за мостовете
- [ ] Timeout механизъм имплементация

### Ден 5-6 (21-22 ноември): Security и sandbox
- [ ] zhar_sandbox user setup система
- [ ] Resource limits (rlimit/cgroups) 
- [ ] Python safe-mode с import hooks
- [ ] Filesystem access control

### Ден 7 (23 ноември): Тестиране и финализиране
- [ ] Smoke тестове за всички мостове  
- [ ] Негативни тестове за security/timeout
- [ ] Performance тестове
- [ ] Документация и integration

---

## 🏗️ Архитектурни промени

### Файлова структура:
```
core/bridges/
├── __init__.py
├── bridge_manager.py      # Централно управление  
├── security.py           # Security/sandbox логика
├── config.py             # Configuration management
├── timeout.py            # Timeout handling
├── python/
│   ├── __init__.py
│   ├── interpreter.py    # Python изпълнение
│   ├── safe_mode.py      # Import restrictions  
│   └── sandbox.py        # Python-specific sandbox
├── ruby/
│   ├── __init__.py  
│   ├── interpreter.py    # Ruby изпълнение
│   └── sandbox.py        # Ruby-specific sandbox
└── php/
    ├── __init__.py
    ├── interpreter.py    # PHP изпълнение  
    └── sandbox.py        # PHP-specific sandbox
```

### Нови VM операции:
- `BRIDGE_CALL_UNIFIED`: Единен bridge call с specifier parsing
- `BRIDGE_CONFIGURE`: Конфигуриране на bridge параметри
- `BRIDGE_TIMEOUT_CHECK`: Проверка на timeout статус

### Configuration файлове:
- `config/bridge.toml`: Bridge settings и limits
- `config/security.toml`: Security policies и whitelists  
- `config/sandbox.toml`: Sandbox configuration

---

## 🧪 Тестова стратегия

### Smoke тестове (30+ теста общо):
- **Python**: 10 теста (math, string, list, dict, datetime, json, etc.)
- **Ruby**: 10 теста (string, array, hash, time, etc.)  
- **PHP**: 10 теста (string, array, hash, date, etc.)

### Security тестове (15+ теста):
- **Timeout тестове**: 5 теста за различни timeout сценарии
- **Sandbox тестове**: 5 теста за filesystem/process ограничения  
- **Python safe-mode**: 5 теста за забранени модули/операции

### Performance тестове (10+ теста):
- **Memory limits**: Тестове за memory ограничения
- **CPU limits**: Тестове за CPU time ограничения
- **File limits**: Тестове за file handle ограничения
- **Process limits**: Тестове за process count ограничения

---

## 📊 Успех метрики  

### Функционални метрики:
- ✅ **100% bridge compatibility**: Всички съществуващи bridge операции работят
- ✅ **0 security bypasses**: Негативните security тестове не минават  
- ✅ **<5s timeout 99%**: 99% от операциите завършват под timeout
- ✅ **<10MB memory/bridge**: Всеки мост използва под 10MB memory по подразбиране

### Производителност метрики:
- ✅ **<100ms bridge overhead**: Новият синтаксис добавя <100ms overhead
- ✅ **<1s startup penalty**: Security setup добавя <1s на старт время
- ✅ **99% uptime**: Bridge system има 99% availability под нагрузка

### Качество метрики:  
- ✅ **55+ passing tests**: Всички smoke + security + performance тестове минават
- ✅ **0 critical bugs**: Няма критични security или stability проблеми
- ✅ **Пълна документация**: Bridge API и security model документирани

---

## 🔗 Dependencies

### Системни зависимости:
- Linux user management (useradd, usermod)
- rlimit system calls  
- cgroups v2 (опционално)
- Python 3.10+ с import hooks поддръжка

### Python dependencies:
```toml
[tool.poetry.dependencies]
python = "^3.10"
toml = "^0.10.2"           # Configuration parsing
psutil = "^5.9.0"          # Process monitoring  
setproctitle = "^1.3.2"    # Process title setting
resource = "*"             # Built-in rlimit support
```

### Нови testing dependencies:
```toml
[tool.poetry.group.test.dependencies]  
pytest-timeout = "^2.1.0"     # Timeout testing
pytest-mock = "^3.10.0"       # Mock testing
pytest-security = "^0.1.0"    # Security testing
```

---

## 🚀 Post-Sprint интеграция

След завършването на Sprint 4, bridges ще имат:

1. **Единен API**: Всички мостове използват същия синтаксис
2. **Security-first design**: Многослойна защита по подразбиране  
3. **Robust error handling**: Ясни съобщения за всички failure modes
4. **Comprehensive testing**: 55+ теста покриващи всички сценарии
5. **Production readiness**: Готови за production environment

Това ще позволи на следващите спринтове да се фокусират върху:
- Advanced language features (closures, modules)
- Performance оптимизации
- Developer experience подобрения  
- Ecosystem разширения

---

**Статус**: 🚧 Спринт в процес  
**Следващо обновление**: 18 ноември, 2025
**Отговорник**: Zhar Core Team