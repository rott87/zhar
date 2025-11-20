# Тестови Зависимости

## Проблем

Някои тестове изискват допълнителни зависимости, които не са инсталирани по подразбиране:
- `hypothesis` - за property-based тестове и fuzzing
- Други dev dependencies

## Решение

### Инсталация на всички dev dependencies

```bash
pip install -e ".[dev]"
```

Или само за тестове:

```bash
pip install hypothesis pytest
```

### Тестови файлове, които изискват `hypothesis`

1. `tests/fuzz/test_parser_fuzz.py` - Fuzz тестове за parser
2. `tests/property_tests/test_vm_properties.py` - Property тестове за VM
3. `tests/property_tests/test_vm_fuzz_properties.py` - Fuzz property тестове
4. `tests/property_tests/test_parser_fuzz_properties.py` - Parser fuzz properties
5. `tests/property_tests/test_parser_compiler_properties.py` - Parser/compiler properties
6. `tests/property_tests/test_grammar_properties.py` - Grammar properties
7. `tests/property_tests/test_cpp_python_diff.py` - C++/Python diff тестове
8. `tests/property_tests/test_bytecode_properties.py` - Bytecode properties

### Проверка на инсталацията

```bash
python3 -c "import hypothesis; print('hypothesis OK')"
```

### CI/CD

В CI/CD скриптовете, добави:

```yaml
# .github/workflows/tests.yml (пример)
- name: Install test dependencies
  run: pip install -e ".[dev]"
```

## Забележки

- `hypothesis` е в `[project.optional-dependencies.dev]` в `pyproject.toml`
- Тестовете могат да се пропуснат ако `hypothesis` не е наличен (но това не е препоръчително)
- За production не е нужен `hypothesis`

## Референции

- Issue: CROSS-001 в `docs/STABILIZATION_ISSUES.md`
- [Hypothesis Documentation](https://hypothesis.readthedocs.io/)

