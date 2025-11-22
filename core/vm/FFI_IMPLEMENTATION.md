# Безопасен FFI и Sandbox - Реализация

## Резюме

Успешно е имплементиран безопасен FFI (Foreign Function Interface) слой и sandbox режими за защита от опасни операции.

## Създадени файлове

1. **`vm/ffi.py`** - FFI модул с бял/черен списък и sandbox поддръжка
2. **`FFI_IMPLEMENTATION.md`** - Този документ (резюме на реализацията)

## Реализирани компоненти

### 1. FFI Слой ✅

#### SandboxConfig клас
Конфигурация за sandbox режим:
- `no_fs`: Забрана за файлов достъп
- `no_net`: Забрана за мрежови операции
- `no_subprocess`: Забрана за subprocess
- `no_system`: Забрана за системни команди
- `allowed_paths`: Разрешени пътища за достъп
- `max_file_size`: Максимален размер на файл

#### FFI клас
- **Бял списък**: Разрешени безопасни функции (print, len, str, int, etc.)
- **Черен списък**: Забранени опасни функции (os.system, eval, exec, open, etc.)
- **Регистрирани функции**: Потребителски функции чрез `register()`
- **Централизирано извикване**: Всички операции през `ffi.call()`

#### Поддържани операции

**Файлови операции** (ако не са забранени):
- `read_file(path, encoding="utf-8")` - Чете файл с проверки
- `write_file(path, content, encoding="utf-8")` - Записва файл с проверки
- `file_exists(path)` - Проверява дали файл съществува
- `list_dir(path=".")` - Изброява файлове в директория

**Мрежови операции** (ако не са забранени):
- `http_get(url, timeout=10.0)` - HTTP GET заявка
- `http_post(url, data, timeout=10.0)` - HTTP POST заявка

### 2. Sandbox Режими ✅

#### Режими
- **`--no-fs`** / `ZHAR_NO_FS=1`: Забрана за файлов достъп
- **`--no-net`** / `ZHAR_NO_NET=1`: Забрана за мрежови операции
- **`--sandbox`** / `ZHAR_SANDBOX=1`: Пълен sandbox режим (всички забрани)

#### Проверки
- Проверка на пътища (забранени `..` и абсолютни пътища в sandbox)
- Проверка на URL (само http/https)
- Проверка на размера на файлове
- Проверка на права за достъп

### 3. Интеграция в VM ✅

- FFI се инициализира в `VM.__init__()` с sandbox конфигурация
- CALL инструкцията проверява за опасни функции и ги пренасочва към FFI
- Всички външни операции минават през FFI слой

## Environment Variables

```bash
# Sandbox режими
export ZHAR_NO_FS=1          # Забрана за файлов достъп
export ZHAR_NO_NET=1         # Забрана за мрежови операции
export ZHAR_SANDBOX=1        # Пълен sandbox режим

# Разрешени пътища (бъдеща функционалност)
export ZHAR_ALLOWED_PATHS="/tmp,/var/tmp"
```

## Примерна употреба

```python
from core.vm import VM
from core.vm.ffi import SandboxConfig, FFI

# Създаване на VM с sandbox режим
vm = VM()  # Автоматично чете ZHAR_SANDBOX environment variable

# Използване на FFI
result = vm.ffi.call("read_file", "data.txt")
vm.ffi.call("write_file", "output.txt", "Hello World")

# Регистриране на custom функция
def my_function(x, y):
    return x + y

vm.ffi.register("my_function", my_function)
result = vm.ffi.call("my_function", 10, 20)
```

## Защита от проблеми

### Опасни операции
- `os.system`, `subprocess` - Винаги забранени
- `eval`, `exec` - Винаги забранени
- Директен `open()` - Забранен, използвай `ffi.call("read_file", ...)`

### Файлов достъп
- Проверка за `..` в пътища
- Проверка за абсолютни пътища в sandbox режим
- Проверка за размер на файлове
- Проверка за права за достъп

### Мрежови операции
- Проверка за валидни URL (само http/https)
- Timeout защита
- Error handling

## Бял списък (разрешени функции)

- Безопасни вградени функции: `print`, `len`, `str`, `int`, `float`, `bool`, `list`, `dict`, `tuple`, `set`
- Математически: `abs`, `round`, `pow`, `divmod`, `min`, `max`, `sum`
- Итератори: `range`, `enumerate`, `zip`, `sorted`, `reversed`

## Черен списък (забранени функции)

- Системни: `os.system`, `os.popen`, `os.exec`, `subprocess`
- Динамичен код: `eval`, `exec`, `compile`, `__import__`
- Файлове: `open`, `file` (използвай FFI методи)

## Error Handling

Всички FFI операции:
- Хващат конкретни грешки (PermissionError, FileNotFoundError, OSError)
- Конвертират ги в `ZharVmError` или `ZharSecurityError`
- Предоставят ясни съобщения за грешки

## CLI Опции (бъдеща работа)

В бъдеще може да се добавят CLI опции:
- `--no-fs` → забрана за файлов достъп
- `--no-net` → забрана за мрежови операции
- `--sandbox` → пълен sandbox режим
- `--allowed-paths <paths>` → разрешени пътища

## Бележки

- FFI слойът осигурява централизирана точка за контрол
- Всички опасни операции са изолирани в FFI модула
- Sandbox режимът може да се конфигурира динамично
- Error handling осигурява ясни съобщения за грешки

