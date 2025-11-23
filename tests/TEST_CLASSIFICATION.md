# Класификация на тестовете за версия 3.0.1

## Преглед

Тестовете са разделени логически в три нива за версия 3.0.1:

- **Level 0 - Critical**: Критични тестове, които трябва да са 100% зелени
- **Level 1 - Extended**: Разширени тестове, които трябва да са 100% зелени
- **Level 2 - Examples**: Примери и експериментални тестове

---

## Level 0 - Critical (100% зелени изискване)

### Golden Tests
- `tests/golden/test_golden_files.py` - Основни golden file тестове (Python)
- `tests/golden/test_golden_files_go.py` - Golden file тестове (Go)
- `tests/golden/test_golden_performance.py` - Performance тестове (< 1s)
- `tests/golden/ebnf_coverage.py` - EBNF граматика coverage
- `tests/golden/v3_acceptance_suite.py` - V3 acceptance suite
- C++ golden tests (когато core-ът е наличен)

### VM Tests
- `tests/test_vm.py` - Основни VM тестове
- `tests/test_vm_memory.py` - VM памет тестове
- `tests/test_vm_memory_advanced.py` - Разширени VM памет тестове
- `tests/test_vm_tracing.py` - VM tracing тестове
- `tests/performance/test_vm_performance.py` - VM performance тестове

### Basic Tests
- `tests/test_quickstart.py` - Quickstart тестове
- `tests/test_modules_basic.py` - Основни модулни тестове
- `tests/test_performance_basic.py` - Основни performance тестове
- `tests/test_mathematics_simple.py` - Прости математически тестове
- `tests/test_algebra_simple.py` - Прости алгебрични тестове
- `tests/test_1_9_edge_cases_simple.py` - Прости edge case тестове

### Type Inference Tests
- `tests/type_inference/test_function_inference.py` - Функционална type inference
- `tests/type_inference/test_type_inference_errors.py` - Type inference грешки

### IR Tests
- `tests/ir/test_ir_function_registration.py` - IR функционална регистрация

### Execution Modes
- `tests/test_execution_modes.py` - Режими на изпълнение

### LSP Gating Tests
- `tests/lsp/test_unknown_construct_validation.py` - Валидация на неизвестни конструкции
- `tests/lsp/test_lsp_integration.py` - LSP интеграция

### Syntax Tests
- `tests/syntax/tokens/test_lexer.py` - Lexer тестове
- `tests/syntax/tokens/test_parser.py` - Parser тестове

### Semantic Tests
- `tests/semantic/test_semantic_check.py` - Семантични проверки

---

## Level 1 - Extended (100% зелени изискване)

### Property-Based Tests
- `tests/property_tests/test_bytecode_properties.py` - Bytecode properties
- `tests/property_tests/test_cpp_python_diff.py` - C++/Python разлики
- `tests/property_tests/test_grammar_properties.py` - Grammar properties
- `tests/property_tests/test_parser_compiler_properties.py` - Parser/compiler properties
- `tests/property_tests/test_parser_fuzz_properties.py` - Parser fuzz properties
- `tests/property_tests/test_vm_fuzz_properties.py` - VM fuzz properties
- `tests/property_tests/test_vm_properties.py` - VM properties

### Integration Tests
- `tests/integration/test_semantic_pipeline.py` - Семантичен pipeline
- `tests/runtime/test_reference_runtime_smoke.py` - Reference runtime smoke tests
- `tests/reference_runtime/test_reference_flow.py` - Reference runtime flow

### Additional Extended Tests
- `tests/test_core_stabilization.py` - Core стабилизация
- `tests/test_type_system.py` - Type system
- `tests/test_type_safety.py` - Type safety
- `tests/test_rust_integration.py` - Rust интеграция
- `tests/test_zhar_lib_integration.py` - Zhar lib интеграция

---

## Level 2 - Examples (Експериментални)

### Example Test Scripts
- `scripts/test_all_examples_comprehensive.py` - Комплексен тест на всички примери
- `scripts/test_all_examples.py` - Тест на всички примери

### Example Reports
- `docs/reports/EXAMPLES_TEST_SUMMARY.md`
- `docs/reports/EXAMPLES_TEST_RESULTS.md`
- `docs/reports/EXAMPLES_FIXES_REPORT.md`
- `docs/status/EXAMPLES_TEST_REPORT.md`
- `docs/status/EXAMPLES_MIGRATION_PROGRESS.md`

### Example Tests
- `tests/syntax/examples/test_real_examples.py` - Реални примери

### Other Experimental Tests
- `tests/test_demo_programs.py` - Demo програми
- `tests/test_ml_smoke.py` - ML smoke tests
- `tests/test_eda_canary.py` - EDA canary tests
- `tests/test_eda_pipeline.py` - EDA pipeline tests
- `tests/test_contracts/test_bridge_contracts.py` - Bridge contracts

**Забележка**: Level 2 тестове могат да имат известни проблеми. Критичните примери трябва да се изчистят, а "твърдите" да останат като експериментални.

---

## Статус на изпълнение

### Level 0 - Critical
- [ ] Golden Tests
- [ ] VM Tests
- [ ] Basic Tests
- [ ] Type Inference Tests
- [ ] IR Tests
- [ ] Execution Modes
- [ ] LSP Gating Tests
- [ ] Syntax Tests
- [ ] Semantic Tests

### Level 1 - Extended
- [ ] Property-Based Tests
- [ ] Integration Tests
- [ ] Additional Extended Tests

### Level 2 - Examples
- [ ] Example Test Scripts
- [ ] Example Reports Review
- [ ] Example Tests

---

**Последна актуализация:** 2025-01-27
**Версия:** 3.0.1

