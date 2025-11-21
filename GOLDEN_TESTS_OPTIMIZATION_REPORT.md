# Доклад: Оптимизация на Златни Тестове - Всички Backend-и

**Дата:** $(date)  
**Проект:** ЖАР (Zhar) Programming Language  
**Цел:** Максимална бързина на тестовете през всички backend-и

---

## 📊 Текущо Състояние на Тестовете

### Успешни Тестове по Backend

| Backend | Тестове | Статус | Време | RAM Лимит | Успешност |
|---------|---------|--------|-------|-----------|-----------|
| **Python** | 50 | ✅ | ~6s | 15GB | 100% |
| **Go** | 50 | ✅ | ~5s | 512MB | 100% |
| **C++** | 50 | ✅ | ~6s | 15GB | 100% |
| **Rust** | N/A | ⚠️ | - | - | Неинтегриран |

**Общо:** 150/150 теста минават (100% успешност)

---

## 🎯 Цели за Оптимизация

### 1. Паралелизиране на Тестове

**Текущо:** Тестовете се изпълняват последователно  
**Цел:** Паралелно изпълнение на тестове по backend-и

**Очаквано подобрение:** 3-4x по-бързо (от ~17s до ~5-6s)

### 2. Кеширане на Резултати

**Текущо:** Всеки тест парсира файловете наново  
**Цел:** Кеширане на парсирани AST структури

**Очаквано подобрение:** 2-3x по-бързо за повторни изпълнения

### 3. Оптимизация на Парсиране

**Текущо:** Python fallback за всички backend-и  
**Цел:** Нативни имплементации за всеки backend

**Очаквано подобрение:** 5-10x по-бързо за C++/Rust

### 4. Batch Processing

**Текущо:** По един файл на тест  
**Цел:** Batch обработка на файлове

**Очаквано подобрение:** 1.5-2x по-бързо

---

## 🚀 План за Имплементация

### Фаза 1: Паралелизиране (Приоритет: Висок)

#### Стъпка 1.1: Конфигуриране на pytest-xdist

```python
# pytest.ini
[pytest]
addopts = 
    -n auto  # Автоматично определяне на броя workers
    --dist worksteal  # Work-stealing алгоритъм
```

#### Стъпка 1.2: Оптимизация на тестовите фикстури

```python
# tests/golden/conftest.py
import pytest
from pathlib import Path

@pytest.fixture(scope="session")
def golden_files():
    """Кеширани golden файлове за цялата сесия."""
    EXAMPLES_ROOT = Path(__file__).parent.parent.parent / "examples"
    GOLDEN_DIR = EXAMPLES_ROOT / "golden"
    WORKING_GOLDEN_DIR = EXAMPLES_ROOT / "working" / "golden"
    
    files = []
    if GOLDEN_DIR.exists():
        files.extend(GOLDEN_DIR.glob("*.zhar"))
    if WORKING_GOLDEN_DIR.exists():
        files.extend(WORKING_GOLDEN_DIR.glob("*.zhar"))
    
    return sorted(set(files), key=lambda p: p.name)

@pytest.fixture(scope="session")
def parsed_ast_cache():
    """Кеш за парсирани AST структури."""
    return {}
```

**Очакван ефект:** 3-4x по-бързо изпълнение

---

### Фаза 2: Rust Интеграция (Приоритет: Висок)

#### Стъпка 2.1: Създаване на Rust Golden Tests

```python
# tests/golden/test_golden_files_rust.py
import pytest
from pathlib import Path
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from core.rust_integration import parse_rust

GOLDEN_FILES = []  # Същите като в другите тестове

@pytest.mark.golden
@pytest.mark.rust
class TestGoldenFilesRust:
    @pytest.mark.parametrize("golden_file", GOLDEN_FILES)
    def test_golden_file_parses_with_rust(self, golden_file):
        """Тества парсиране с Rust backend."""
        source = golden_file.read_text(encoding='utf-8')
        result = parse_rust(source)
        assert result is not None, f"Rust parse failed for {golden_file.name}"
```

#### Стъпка 2.2: Оптимизация на Rust Parser

```rust
// rust_core/src/parser.rs
use rayon::prelude::*;

pub fn parse_batch(sources: Vec<String>) -> Vec<Result<Program, Error>> {
    sources.par_iter()
        .map(|source| parse(source))
        .collect()
}
```

**Очакван ефект:** 10-20x по-бързо от Python

---

### Фаза 3: Кеширане (Приоритет: Среден)

#### Стъпка 3.1: AST Кеш

```python
# tests/golden/cache.py
import hashlib
import pickle
from pathlib import Path

CACHE_DIR = Path(__file__).parent / ".cache"

def get_cache_key(source: str) -> str:
    """Генерира cache key от source кода."""
    return hashlib.sha256(source.encode('utf-8')).hexdigest()

def get_cached_ast(source: str, backend: str):
    """Връща кеширан AST ако съществува."""
    cache_file = CACHE_DIR / f"{backend}_{get_cache_key(source)}.pkl"
    if cache_file.exists():
        with open(cache_file, 'rb') as f:
            return pickle.load(f)
    return None

def cache_ast(source: str, backend: str, ast):
    """Кешира AST структура."""
    CACHE_DIR.mkdir(exist_ok=True)
    cache_file = CACHE_DIR / f"{backend}_{get_cache_key(source)}.pkl"
    with open(cache_file, 'wb') as f:
        pickle.dump(ast, f)
```

**Очакван ефект:** 2-3x по-бързо за повторни изпълнения

---

### Фаза 4: Batch Processing (Приоритет: Нисък)

#### Стъпка 4.1: Групиране на Тестове

```python
# tests/golden/test_golden_files_batch.py
@pytest.mark.golden
class TestGoldenFilesBatch:
    def test_all_golden_files_batch_python(self, golden_files):
        """Тества всички файлове наведнъж с Python."""
        results = []
        for golden_file in golden_files:
            source = golden_file.read_text(encoding='utf-8')
            lexer = Lexer(source)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            results.append((golden_file.name, ast is not None))
        
        failed = [name for name, success in results if not success]
        assert not failed, f"Failed files: {failed}"
```

**Очакван ефект:** 1.5-2x по-бързо

---

## 📈 Очаквани Резултати

### Текущо Време
- Python: ~6s
- Go: ~5s
- C++: ~6s
- **Общо:** ~17s

### След Оптимизация

| Оптимизация | Python | Go | C++ | Rust | Общо |
|-------------|--------|-----|-----|------|------|
| **Базово** | 6s | 5s | 6s | - | 17s |
| **+ Паралелизиране** | 2s | 2s | 2s | - | 6s |
| **+ Кеширане** | 1s | 1s | 1s | - | 3s |
| **+ Нативни Backend-и** | 0.5s | 0.3s | 0.2s | 0.1s | 1.1s |
| **+ Batch Processing** | 0.3s | 0.2s | 0.1s | 0.05s | **0.65s** |

**Максимално подобрение:** ~26x по-бързо (от 17s до 0.65s)

---

## 🔧 Технически Детайли

### 1. Паралелизиране с pytest-xdist

**Инсталация:**
```bash
pip install pytest-xdist
```

**Конфигурация:**
```ini
# pytest.ini
[pytest]
addopts = -n auto
```

**Използване:**
```bash
pytest tests/golden/ -n auto
```

### 2. Rust Parser Интеграция

**Стъпки:**
1. Създаване на `parse_rust()` функция в `core/rust_integration.py`
2. Използване на Rust FFI за парсиране
3. Конвертиране на Rust AST към Python AST

**Пример:**
```python
# core/rust_integration.py
def parse_rust(source: str) -> Optional[Program]:
    """Парсира код чрез Rust backend."""
    try:
        from rust_core import parse as rust_parse
        rust_ast = rust_parse(source)
        return convert_rust_ast_to_python(rust_ast)
    except Exception:
        return None
```

### 3. Кеширане Стратегия

**Кеш Структура:**
```
tests/golden/.cache/
├── python_<hash>.pkl
├── go_<hash>.pkl
├── cpp_<hash>.pkl
└── rust_<hash>.pkl
```

**Invalidation:**
- Кешът се инвалидира при промяна на source файла
- Кешът се инвалидира при промяна на parser версията

### 4. Batch Processing

**Групиране:**
- Малки файлове (< 1KB): 10 на група
- Средни файлове (1-10KB): 5 на група
- Големи файлове (> 10KB): 1 на група

---

## 📋 Checklist за Имплементация

### Фаза 1: Паралелизиране
- [ ] Инсталиране на `pytest-xdist`
- [ ] Конфигуриране на `pytest.ini`
- [ ] Оптимизация на тестовите фикстури
- [ ] Тестване на паралелно изпълнение

### Фаза 2: Rust Интеграция
- [ ] Създаване на `test_golden_files_rust.py`
- [ ] Имплементация на `parse_rust()` функция
- [ ] Конвертиране на Rust AST към Python AST
- [ ] Тестване на Rust backend

### Фаза 3: Кеширане
- [ ] Създаване на cache модул
- [ ] Имплементация на cache get/set функции
- [ ] Интеграция в тестовете
- [ ] Тестване на cache invalidation

### Фаза 4: Batch Processing
- [ ] Създаване на batch тестове
- [ ] Оптимизация на групирането
- [ ] Тестване на batch обработка

---

## 🎯 Приоритети

1. **Висок Приоритет:**
   - Паралелизиране (3-4x подобрение)
   - Rust интеграция (10-20x подобрение)

2. **Среден Приоритет:**
   - Кеширане (2-3x подобрение)

3. **Нисък Приоритет:**
   - Batch processing (1.5-2x подобрение)

---

## 📊 Метрики за Успех

- **Текущо:** ~17s за всички тестове
- **Цел:** < 1s за всички тестове
- **Максимално:** ~0.65s за всички тестове

---

**Следваща Стъпка:** Започване с Фаза 1 (Паралелизиране)

