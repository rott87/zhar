# Golden File Tests

## 📋 Преглед

Golden file тестовете са канонични примери за regression testing. Те валидират че:
- ✅ Всички golden файлове се парсират правилно
- ✅ Всички golden файлове се изпълняват под 1 секунда
- ✅ Покритието на EBNF граматиката е минимум 80%

## 📁 Структура

```
tests/golden/
├── test_golden_files.py          # Основни golden file тестове
├── test_golden_performance.py    # Performance тестове (< 1s)
├── ebnf_coverage.py              # EBNF граматика coverage
├── v3_acceptance_suite.py        # V3 acceptance suite
└── README.md                     # Тази документация

examples/golden/
├── hello_world.zhar              # Основни golden файлове
├── arithmetic.zhar
├── functions.zhar
└── ... (50+ файла)
```

## 🎯 Цели

### ✅ Постигнати
- ✅ 50+ golden файла в `examples/golden/`
- ✅ Golden file тестове: `test_golden_files.py`
- ✅ EBNF coverage тестове: `ebnf_coverage.py`
- ✅ V3 acceptance suite: `v3_acceptance_suite.py`
- ✅ Performance тестове: `test_golden_performance.py`

### 📊 Статистика

**Golden файлове:**
- Минимум: 50 файла
- Текущо: 50+ файла ✅

**Performance:**
- Lex: < 0.05s
- Parse: < 0.1s
- Execute: < 1.0s

**EBNF Coverage:**
- Минимум: 80%
- Текущо: Валидира се автоматично

## 🚀 Изпълнение

### Всички golden тестове
```bash
pytest tests/golden/ -v -m golden
```

### Само performance тестове
```bash
pytest tests/golden/test_golden_performance.py -v -m performance
```

### EBNF coverage
```bash
pytest tests/golden/ebnf_coverage.py -v -m ebnf
```

### V3 acceptance suite
```bash
pytest tests/golden/v3_acceptance_suite.py -v
```

## 📝 Добавяне на нови golden файлове

### Автоматично
```bash
python3 scripts/expand_golden_files.py
```

Скриптът автоматично:
- Намира най-добрите примери от `examples/`
- Копира ги в `examples/golden/`
- Следва приоритети (basic > quickstart > tutorial)

### Ръчно
1. Създай `.zhar` файл в `examples/golden/`
2. Увери се че файлът:
   - Парсира без грешки
   - Изпълнява се под 1 секунда
   - Има поне един statement

## 🔍 Performance Thresholds

| Операция | Максимално време |
|----------|------------------|
| Lex      | 0.05s            |
| Parse    | 0.1s             |
| Execute  | 1.0s             |

## 📚 Допълнителна информация

- [Golden Files Guide](../../docs/GOLDEN_FILES.md)
- [EBNF Grammar](../../docs/grammar/grammar.ebnf)
- [Performance Benchmarks](../../benchmarks/)

---

**Последна актуализация:** 2025-01-27

