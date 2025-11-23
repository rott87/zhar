# Reference Runtime (Core v3)

Този документ описва еталонния начин на изпълнение на ЖАР и служи като източник на истина за всички останали ядра (Rust, C++, sandbox и др.). Той дефинира pipeline-а, очакваната семантика и граничните случаи, които трябва да са идентични навсякъде.

## 1. Фази на изпълнение

| Фаза | Модул | Вход | Изход | Бележки |
|------|------|------|-------|---------|
| Lexer | `core/lexer.py` | UTF-8 изход от `SourceProvider` | `TokenStream` със стабилни идентификатори | Unicode нормализация (NFC) преди токенизация |
| Parser | `core/parser.py` | `TokenStream` + grammar rules (`syntax/`) | AST (`core/zhar_ast.py`) | Фатални грешки → `PARSE_ERROR` |
| Semantic/Type | `core/enhanced_type_checker.py` + `core/type_system.py` | AST + символна таблица | Annotated AST + diagnostics | Всички грешки трябва да имат BG/EN съобщения |
| IR Builder | `core/zir_v3_builder.py` | Annotated AST | ZIR v3 (опкодове + дебъг инфо) | Това е минимумът, който всяко ядро трябва да разбира |
| VM/Executor | `core/vm.py` | ZIR v3 + runtime контекст | Резултат (value/exception) | Отговаря за determinism и observability |

## 2. Договор за вход/изход

* **Source** – винаги UTF-8, LF newlines.
* **Diagnostics** – структура `{code, message, message_bg, line, column, length, suggestion?}`.
* **ZIR v3** – стабилен набор от инструкции (описани в `core/zir_v3.py`). Нито едно ядро не може да пропуска/разширява опкод без version bump.
* **Execution result** – стойност (JSON serializable) или грешка `RuntimeError` със stack trace.

## 3. Семантика

* Типовата система е строгa: няма implicit conversions, освен дефинираните в `type_integration.py`.
* Контролни конструкции (`ако`, `докато`, `за`) следват Python-подобна short-circuit логика.
* `край` е задължителен за всички блокове в референтния runtime; другите ядра трябва да поддържат същото правило.
* Времето за изпълнение трябва да е детерминистично за фиксиран вход (без случайни оптимизации).

## 4. API на reference runtime

```python
from core import reference_runtime

result = reference_runtime.compile_and_run(
    source: str,
    *,
    module_name: str,
    execution_mode: Literal["safe", "performance", "system"] = "safe",
    features: Sequence[str] = (),
) -> ExecutionResult
```

`ExecutionResult`:
```python
TypedDict(
    "ExecutionResult",
    {
        "success": bool,
        "diagnostics": List[Diagnostic],
        "result": Optional[Any],
        "version": str,        # "reference-runtime/3.0.0"
        "core_api": int,       # 3
    },
)
```

## 5. Тестове

* Всеки стабилен тест първо минава през reference runtime.
* Parity тестовете сравняват `ExecutionResult` (без `version` полето) между reference и алтернативно ядро.
* Нестабилните оптимизации (JIT, async, experimental) са маркирани с `@pytest.mark.unstable`.

## 6. Минимални изисквания към алтернативно ядро

1. Декларира `CORE_API_VERSION = 3`.
2. Приема ZIR v3 и връща `ExecutionResult`.
3. Поддържа всички диагностични кодове от reference.
4. Има smoke тест `tests/core_parity/test_<engine>.py`, който сравнява с reference.

## 7. Следващи стъпки

* Публикуване на API спецификация (`core_api.md`).
* Въвеждане на автоматичен handshake при зареждане на ядро.
* Разделяне на stable/unstable тестови комплекти в CI.












