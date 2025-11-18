# Стандарти за междуплатформена комуникация - ЖАР Bridges

## Общ преглед

ЖАР разполага с мостови модули (bridges), които позволяват комуникация с различни езици за програмиране. Този документ описва стандартите за междуплатформена комуникация и как да се използват bridge-овете правилно.

## Поддържани езици

- **Python** - Пълна поддръжка
- **Ruby** - Пълна поддръжка  
- **PHP** - Пълна поддръжка
- **C/C++** - Чрез FFI
- **Java** - В разработка
- **JavaScript** - В разработка
- **C#** - В разработка

## Унифициран API за string операции

### Python Bridge

#### Instance методи (препоръчително)
```python
# Използвай str#method синтаксис
bridge.call("str#upper", ["hello"])      # → "HELLO"
bridge.call("str#lower", ["WORLD"])      # → "world"
bridge.call("str#strip", ["  text  "])    # → "text"
```

#### Модулни функции (съвместимост)
```python
# Използвай str.method синтаксис
bridge.call("str.upper", ["hello"])      # → "HELLO"
bridge.call("str.lower", ["WORLD"])      # → "world"
bridge.call("str.strip", ["  text  "])   # → "text"
```

### Ruby Bridge

#### Instance методи
```ruby
# Използвай Class#method синтаксис
bridge.call("String#upcase", ["hello"])   # → "HELLO"
bridge.call("String#downcase", ["WORLD"]) # → "world"
bridge.call("String#strip", ["  text  "]) # → "text"
```

### PHP Bridge

#### Глобални функции
```php
// Използвай стандартни PHP функции
bridge.call("strtoupper", ["hello"])      # → "HELLO"
bridge.call("strtolower", ["WORLD"])      # → "world"
bridge.call("trim", ["  text  "])         # → "text"
```

## Стандарти за типова конвертация

### Автоматична конвертация

| ЖАР тип | Python | Ruby | PHP |
|---------|--------|------|-----|
| `Низ` | `str` | `String` | `string` |
| `Число` | `int`/`float` | `Integer`/`Float` | `int`/`float` |
| `Булево` | `bool` | `TrueClass`/`FalseClass` | `bool` |
| `Списък` | `list` | `Array` | `array` |
| `Речник` | `dict` | `Hash` | `array` (associative) |

### Unicode поддръжка

Всички bridge-ове поддържат UTF-8 encoding:
- Python: Автоматично UTF-8
- Ruby: UTF-8 по подразбиране (frozen_string_literal)
- PHP: JSON_UNESCAPED_UNICODE

## Сигурност и профили

### Security Profiles

1. **strict** - Максимална сигурност
   - Timeout: ≤ 2.0s
   - Memory: ≤ 32MB
   - Ограничени модули

2. **sandboxed** - Балансирана сигурност
   - Timeout: ≤ 5.0s
   - Memory: ≤ 128MB
   - Умерени ограничения

3. **open** - Минимални ограничения
   - Timeout: ≤ 30.0s
   - Memory: ≤ 512MB
   - Повечето модули разрешени

### Rate Limiting

- Максимум 100 извиквания/секунда по подразбиране
- Конфигурируемо чрез `BridgeConfig.max_calls_per_second`

## Error Handling

### Унифицирани грешки

Всички bridge-ове използват същите exception типове:

```python
from core.exceptions import (
    ZharBridgeError,      # Обща bridge грешка
    ZharSecurityError,    # Сигурностна грешка
    ZharTimeoutError      # Timeout грешка
)
```

### Error Response Format

```json
{
  "ok": false,
  "error": "Error message here"
}
```

## Best Practices

### 1. Винаги проверявай наличността на bridge-а

```python
from core.bridges.python_bridge import available

if available():
    bridge = get_python_bridge()
    result = bridge.call("str.upper", ["hello"])
```

### 2. Използвай правилния синтаксис за всеки език

- Python: `str.upper` или `str#upper`
- Ruby: `String#upcase`
- PHP: `strtoupper`

### 3. Обработвай грешки правилно

```python
try:
    result = bridge.call("str.upper", ["hello"])
except ZharBridgeError as e:
    logger.error(f"Bridge error: {e}")
except ZharSecurityError as e:
    logger.warning(f"Security restriction: {e}")
except ZharTimeoutError as e:
    logger.error(f"Timeout: {e}")
```

### 4. Използвай security профили

```python
from core.bridges.security import get_profile

config = get_profile("strict").to_bridge_config()
bridge = PythonBridge(config)
```

## Автоматично преобразуване на код

### Планирана функционалност

1. **Transpiler модул** - Автоматично преобразуване на ЖАР код към други езици
2. **Bidirectional mapping** - Двупосочно преобразуване
3. **Type inference** - Автоматично определяне на типове при преобразуване

### Пример (планирано)

```zhar
# ЖАР код
функция Здравей(име: Низ) -> Низ:
    връщай "Здравей, " + име.горен()

# Автоматично преобразуване към Python
def Здравей(име: str) -> str:
    return "Здравей, " + str.upper(име)
```

## Тестване

### Contract Tests

Всички bridge-ове имат contract тестове в `tests/contracts/test_bridge_contracts.py`:

- Тестват string операции под различни security профили
- Използват golden files за очаквани резултати
- Проверяват сигурностни ограничения

### Запускане на тестове

```bash
pytest tests/contracts/test_bridge_contracts.py -v
```

## Документация по езици

- [Python Bridge API](core/bridges/python_bridge.py)
- [Ruby Bridge API](core/bridges/ruby_bridge.py)
- [PHP Bridge API](core/bridges/php_bridge.py)

## Roadmap

- [x] Python bridge - string операции
- [x] Ruby bridge - string операции
- [x] PHP bridge - string операции
- [x] Security profiles
- [x] Error handling стандарти
- [ ] Java bridge
- [ ] JavaScript bridge
- [ ] C# bridge
- [ ] Автоматично преобразуване на код
- [ ] Bidirectional mapping
- [ ] Type inference при преобразуване

