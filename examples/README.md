# ЖАР (Zhar) Examples - Примери и демонстрации

Тази директория съдържа организирани примери, демонстрации и тестове за ЖАР програмния език.

## 🚀 ЖАР 1.9 - Математическа версия

### Нова организация по версии

- **`1_9_algebra_mathematics/`** 📐 - 10 основни алгебра и математика програми
- **`1_9_mathematics/`** 🧮 - Разширени математически примери  
- **`1_9_demos/`** 🎯 - Интерактивни демонстрации на 1.9 възможности
- **`legacy_1_8/`** 📜 - Примери от предишни версии

## Структура (Legacy)

### `/basic/` - Основни примери
- `hello.zhar` - "Hello World" пример
- `demo.zhar` - Основна демонстрация на Zhar
- `ex01_hello.zhar` - `ex15_power.zhar` - Систематични примери с `.expect` файлове
- `fib.zhar`, `t1.zhar`, `t2.zhar`, `two.zhar` - Различни малки примери
- `проба*.zhar` - Експериментални примери

### `/bridges/` - Bridge (FFI) примери и тестове
#### Sprint 4 Unified Bridge API:
- `test_bridge_basic.zhar` - Основни bridge тестове (Python/Ruby/PHP)
- `test_bridge_unified.zhar` - Унифициран bridge синтаксис тестове
- `test_new_names.zhar` - Нова наименувания (Извикай/Настрой)
- `test_simple_bridge.zhar` - Прости bridge примери

#### Конкретни bridge демонстрации:
- `python_stdlib_demo.zhar` - Python standard library примери
- `ruby_demo.zhar`, `ruby_stdlib_demo.zhar` - Ruby bridge примери  
- `php_demo.zhar`, `php_oop_demo.zhar`, `php_stdlib_demo.zhar` - PHP bridge примери
- `complex_demo.zhar` - Сложни математически операции
- `linalg_demo.zhar` - Линейна алгебра демонстрации
- `stdlib_demo.zhar` - Zhar standard library примери

### `/tests/` - Функционални тестове
- Файлови операции: `test_files.zhar`, `test_files_simple.zhar`
- Контролни структури: `test_for_simple.zhar`, `test_for_noprint.zhar`
- Индексиране и срезове: `test_indexing.zhar`, `test_simple_slice.zhar`
- Време и криптография: `test_time.zhar`, `test_crypto_json.zhar`
- Грешки и изключения: `test_exceptions.zhar`, `test_auto_errors.zhar`
- PHP специфични: `test_php_direct.zhar`, `test_php_simple.zhar`

### `/advanced/` - Напреднали примери
_(Празна за момента - за бъдещи сложни демонстрации)_

## Изпълнение на примерите

Всички примери могат да се изпълнят със:

```bash
# От root директорията на проекта
python -m cli.zhar examples/basic/hello.zhar
python -m cli.zhar examples/bridges/test_new_names.zhar
python -m cli.zhar examples/tests/test_factorial.zhar
```

## Sprint 4 Bridge Examples

Унифицирания bridge API позволява еднакъв синтаксис за всички мостове:

```zhar
// Python
резултат = Извикай("python::math.sqrt", 16)

// Ruby  
текст = Извикай("ruby::String.upcase", "hello")

// PHP
хеш = Извикай("php::md5", "data")

// Конфигурация
Настрой("python", "timeout", 10)
```

Вижте `bridges/test_new_names.zhar` за пълни примери.