# Core API v3 Specification

Тази спецификация дефинира стабилния интерфейс между ЖАР tooling-а и различните изпълнителни ядра. Всички имплементации (Python, Rust, C++) трябва да покриват описаното тук, за да бъдат считани за „stable“.

## 1. Версиониране

- `CORE_API_VERSION = 3`
- Всяко ядро експортира `get_core_capabilities() -> CoreCapabilities`, съдържащo поне:
  - `core_api_version: int`
  - `engine_name: str`
  - `engine_version: str`
  - `supports_features: List[str]` (например `["jit", "async", "sandbox"]`)
- При несъвпадение на версиите tooling-ът отказва да стартира ядрото.

## 2. Основни функции

### `compile(source: str, *, module_name: str, execution_mode: str, features: Sequence[str]) -> CompileResult`

`CompileResult`:
```json
{
  "success": true,
  "diagnostics": [],
  "zir": "<base64 | bytes>",
  "telemetry": {
    "duration_ms": 12.3
  }
}
```

### `execute(zir: bytes, *, inputs: Optional[dict] = None) -> ExecutionResult`

`ExecutionResult` трябва да съвпада със структурата в reference runtime (диагностици, резултат, версия).

### `diagnostics_for(source: str) -> List[Diagnostic]`

По избор, но ако се имплементира трябва да връща същите diagnostics като reference.

## 3. Diagnostics

```json
{
  "code": "PARSE_MISSING_END",
  "message": "Missing 'край'",
  "message_bg": "Липсва 'край'",
  "line": 12,
  "column": 5,
  "length": 3,
  "suggestion": "Добави 'край' на нов ред"
}
```

* Кодове са описани в `docs/errors/diagnostics.md`.
* Алтернативно ядро не може да въвежда нов код без да го документира и добави към тестовете.

## 4. Execution modes

| Mode | Описание | Изисквания |
|------|----------|------------|
| `safe` | За IDE/LSP. Без JIT, без sandbox bypass. | Детерминистичен, ограничен достъп до FS/мрежа. |
| `performance` | За локални бенчове. Позволява JIT и SIMD. | Същата семантика; side effects трябва да са контролирани. |
| `system` | Пълен достъп (CLI/runner). | Отговорността е на потребителя. |

## 5. Error handling

Всички функции връщат `Result<T, CoreError>`. `CoreError` съдържа:
```json
{
  "kind": "Runtime" | "Compile" | "Internal",
  "message": "...",
  "bulgarian_message": "...",
  "context": {
    "module": "...",
    "call_stack": [],
    "engine": "rust-core"
  }
}
```

## 6. Feature detection

`supports_features` може да съдържа:
- `jit`
- `async`
- `profiling`
- `hot_paths`
- `services`
- `sandbox`

Tooling-ът активира дадена функционалност само ако ядрото я декларира.

## 7. Тестов пакет

1. **Reference compliance** – `tests/reference_runtime/test_reference_flow.py`
2. **Parity** – `tests/core_parity/test_<engine>.py`
3. **Stable suite** – `pytest -m stable`
4. **Unstable suite** – `pytest -m unstable` (xfail/skip)

Всеки PR, който променя API-то, трябва да обнови този документ и да bump-не `CORE_API_VERSION`.












