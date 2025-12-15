# Test Gates - Задължителни тестове за stable

## Преглед

Test Gates системата гарантира, че всички критични тестове минават преди merge в stable канал (main/develop).

## Gate структура

### Gate 1: 🎲 Fuzz Tests
**Директория:** `tests/fuzz/`  
**Маркер:** `@pytest.mark.fuzz`  
**Цел:** Тества parser с произволни входове за откриване на edge cases и бъгове

**Изпълнение:**
```bash
pytest tests/fuzz/ -m fuzz -v
```

**Очаквано време:** ~5 минути  
**Статус:** Задължителен gate за stable

### Gate 2: 📜 Golden Tests
**Директория:** `tests/golden/`  
**Маркер:** `@pytest.mark.golden`  
**Цел:** Регресионни тестове срещу canonical примери (golden files)

**Изпълнение:**
```bash
pytest tests/golden/ -m golden -v
```

**Очаквано време:** ~3 минути  
**Статус:** Задължителен gate за stable

### Gate 3: 🔗 Integration Tests
**Директория:** `tests/integration/`  
**Маркер:** `@pytest.mark.integration`  
**Цел:** End-to-end тестове на целия pipeline (parsing → semantic → IR → execution)

**Изпълнение:**
```bash
pytest tests/integration/ -m integration -v
```

**Очаквано време:** ~3 минути  
**Статус:** Задължителен gate за stable

### Gate 4: 📊 Coverage (80% + Critical Paths)
**Цел:** Гарантира минимално покритие от 80% и критични пътища ≥85%

**Изпълнение:**
```bash
# Общо покритие
pytest tests/ --cov=core --cov=cli --cov-fail-under=80

# Critical paths проверка
python scripts/check_critical_paths_coverage.py --coverage-xml=coverage.xml
```

**Critical Paths модули:**
- `core/vm` - ≥90% (VM е критичен за изпълнение)
- `core/syntax/parser` - ≥90% (Parser е критичен)
- `core/syntax/lexer` - ≥90% (Lexer е критичен)
- `core/compiler` - ≥85% (Compiler е критичен)
- `core/optimizer` - ≥85% (Optimizer е критичен)
- `core/bridges` - ≥80% (Bridges са важни)
- `core/std_loader` - ≥85% (Std loader е критичен)
- `core/convert` - ≥85% (Convert е критичен)

**Очаквано време:** ~10 минути  
**Статус:** Задължителен gate за stable

## CI Integration

### Workflow: `.github/workflows/test-gates.yml`

**Triggers:**
- Push към `main`, `develop`
- Pull requests към `main`, `develop`
- Ръчно изпълнение (`workflow_dispatch`)

**Jobs:**
1. `gate-fuzz` - Fuzz тестове
2. `gate-golden` - Golden тестове
3. `gate-integration` - Integration тестове
4. `gate-coverage` - Coverage проверка
5. `gate-summary` - Финален summary (fail ако някой gate fail-не)

**Fail Policy:**
- Ако някой gate fail-не, целия workflow fail-ва
- PR не може да се merge-не ако gates fail-ват

## Локално изпълнение

### Всички gates

```bash
# Изпълни всички gates
pytest tests/fuzz/ -m fuzz -v
pytest tests/golden/ -m golden -v
pytest tests/integration/ -m integration -v
pytest tests/ --cov=core --cov=cli --cov-fail-under=80
python scripts/check_critical_paths_coverage.py
```

### Скрипт за всички gates

```bash
# Създай скрипт
cat > scripts/run_test_gates.sh << 'EOF'
#!/bin/bash
set -e

echo "🎲 Running Fuzz Tests..."
pytest tests/fuzz/ -m fuzz -v || exit 1

echo "📜 Running Golden Tests..."
pytest tests/golden/ -m golden -v || exit 1

echo "🔗 Running Integration Tests..."
pytest tests/integration/ -m integration -v || exit 1

echo "📊 Running Coverage Check..."
pytest tests/ --cov=core --cov=cli --cov-fail-under=80 --cov-report=xml || exit 1

echo "📊 Checking Critical Paths..."
python scripts/check_critical_paths_coverage.py --coverage-xml=coverage.xml || exit 1

echo "✅ All test gates passed!"
EOF

chmod +x scripts/run_test_gates.sh
./scripts/run_test_gates.sh
```

## Coverage Reporting

### HTML Report

```bash
pytest tests/ --cov=core --cov=cli --cov-report=html
# Отвори htmlcov/index.html
```

### XML Report

```bash
pytest tests/ --cov=core --cov=cli --cov-report=xml
# coverage.xml се използва от CI и critical paths checker
```

### Critical Paths Report

```bash
python scripts/check_critical_paths_coverage.py --coverage-xml=coverage.xml
```

## Best Practices

1. ✅ **Преди PR** - Изпълни всички gates локално
2. ✅ **Преди merge** - Уверете се че всички gates минават
3. ✅ **Coverage** - Поддържайте ≥80% общо и ≥85% за critical paths
4. ✅ **Golden files** - Добавяйте нови golden files за нови features
5. ✅ **Fuzz tests** - Разширявайте fuzz тестове за нови компоненти

## Troubleshooting

### Gate fail-ва

1. Провери грешките в CI логовете
2. Изпълни gate-а локално
3. Поправи проблемите
4. Commit и push отново

### Coverage под прага

1. Провери кои модули имат ниско покритие
2. Добави тестове за тези модули
3. Провери critical paths отделно

### Critical path fail-ва

1. Провери конкретния модул
2. Добави тестове за непокритите части
3. Провери дали модулът е наистина critical path

## Допълнителни ресурси

- `pytest.ini` - Pytest конфигурация и маркери
- `pyproject.toml` - Coverage настройки
- `scripts/check_critical_paths_coverage.py` - Critical paths checker
- `.github/workflows/test-gates.yml` - CI workflow

