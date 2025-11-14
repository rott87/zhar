# Вграден AI асистент в ЖАР

## 1. Визия
Асистентът да разбира ЖАР проекти (AST, IR, git история) и да предлага:
- рефакторинг/оптимизации
- lint и безопасност
- генериране на примери, тестове, документация
- насоки към observability/перформанс
Всичко на български, интегрирано в CLI/IDE и runtime.

---

## 2. Архитектура

```
┌────────────────────────────┐
│ zhar assistant (CLI / LSP) │
└───────────┬────────────────┘
            │ prompt + context
┌───────────▼────────────────┐
│ Context Builder           │
│  - AST/IR snapshot        │
│  - Git history/testing    │
│  - Observability metrics  │
└───────────┬────────────────┘
            │ structured payload
┌───────────▼────────────────┐
│ AI Runtime                │
│  - local LLM (ggml)       │
│  - remote API (OpenAI)    │
└───────────┬────────────────┘
            │ response + actions
┌───────────▼────────────────┐
│ Output Processor          │
│  - suggestions            │
│  - patches (optional)     │
└────────────────────────────┘
```

### Компоненти
- `assistant/context.py`: събира AST, Typed IR, тестови резултати, git diff.
- `assistant/runtime.py`: плъгин за локален/remote модел (LLM). Конфигурира се през `zhar.toml` (`[assistant] provider=local|openai`).
- `assistant/actions.py`: дефинира стандартни действия (refactor, generate_tests, summarize_changes). CLI/IDE могат да изпълняват предложените действия.

---

## 3. CLI & IDE интеграция

### CLI (`zhar assistant`)
- `zhar assistant lint file.zhar` – анализ + предложения.
- `zhar assistant refactor file.zhar --span 10:20` – контекстна промяна.
- `zhar assistant doc module` – описва/превежда.

### IDE (LSP)
- Команди/quick fixes: „Асистент → обясни функция“, „Асистент → генерирай тест“.
- Inline предложения, използвайки същия backend (възможен websocket/IPC).

---

## 4. Context Builder Детайли
1. **AST/IR** – сериализирани структури от `core/syntax/ast` и `core/frontend/typed_ir`.
2. **Git** – последни diff-ове, commit history, blame.
3. **Tests** – резултати от `pytest`, coverage (`coverage.xml`).
4. **Observability** – метрики/трасета (например „къде е най-бавно“).
5. **Configuration** – feature flags, dependencies, zhar.toml.

Всичко се пакетира във формат JSON, подаван към модела (през `assistant/runtime.py`).

---

## 5. Безопасност и практика
- Валидация на предложените промени (diff review).
- Обяснение на предложението (chain-of-thought summary)
- Възможност за работа офлайн (локален модел) – важен за сигурни среди.
- Configurable privacy: кои данни могат да напуснат машината.

---

## 6. План за реализация
1. **CLI scaffold** (`zhar assistant ...`) с dummy отговор.
2. **Context builder** (AST, git diff, tests) → JSON payload.
3. **Runtime plugin** – local LLM (llama.cpp) и HTTP API (OpenAI/Azure/etc.).
4. **Action handler** – convert response → предложения/патчове.
5. **IDE hooks / docs / examples**.

---

## 7. TODOs
- [ ] `assistant/context.py` + unit тестове.
- [ ] `assistant/runtime.py` (local + remote provider).
- [ ] CLI команда `zhar assistant ...` (basic prompt).
- [ ] Security policy (data privacy, opt-in for remote calls).
- [ ] IDE integration (LSP extension).
