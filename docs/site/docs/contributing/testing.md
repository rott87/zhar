# Testing

## Python тестове

```bash
# Всички
pytest

# Конкретен файл
pytest tests/test_parser.py

# С coverage
pytest --cov=core
```

## Rust тестове

```bash
cd rust_core
cargo test
```

## Golden тестове

```bash
# Изпълни golden тестове
zhar test examples/golden/
```

## Писане на тестове

```python
import pytest
from core.parser import Parser

def test_parse_function():
    source = """
    функция тест()
        връщай 42
    край
    """
    parser = Parser(source)
    ast = parser.parse()
    
    assert len(ast.statements) == 1
```

## CI

- Python: pytest
- Rust: cargo test
- Linting: ruff, clippy
- Types: mypy

