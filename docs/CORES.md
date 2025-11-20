# CORES

Ядрата са ясно дефинирани изпълнителни среди, които поддържаме по време на стабилизацията в `core-stable-update`. Този документ описва обхвата и отговорностите на всяко ядро и служи като източник на истина при спиране на нови фийчъри и фокус върху поправки.

## Манифест

| Име | Основен път | Роля | Бележки |
| --- | --- | --- | --- |
| `core/simple_runtime` | `core/runtime/`, `core/reference_runtime.py`, `core/runtime/interp.py` | Най-изчистеният Python интерпретатор. Дава референтно поведение, включено по подразбиране в тестовете. | Без JIT/VM оптимизации. Използва `VM` от `core/vm.py` в safe режим и е основа за регресионни тестове. |
| `core/optimized_runtime` | `core/optimized_runtime.py`, `core/vm_optimized.py`, `core/zir_v3_*`, `core/performance_optimizations.py` | Байткод/IR + VM стек с профилиране, кеширане, адаптивен JIT и memory оптимизатор. | Целеви runtime за production; поддържа execution режими `safe`, `performance` и `hot-path`. |
| `core/native/*` | `core/native/cpp`, `core/native/go`, `core/native/Makefile` | C++/native backend-и (VM, компилатори, kernels). Използват се за high-performance и embedded сценарии. | Включва C++ VM, Go kernels и FFI слой (`core/native/ffi.py`, `cpp_adapter.py`). Следим ги отделно за ABI промени. |
| `core/sandbox_core` | `core/sandbox.py` | Capability-based sandbox за изпълнение в ограничена среда (CLI, playground). | Управлява режими `SAFE/TRUSTED/SANDBOX`, филтрира импорти и системни повиквания. |
| `core/repl_core` | `core/repl.py` | Самостоятелен REPL/launcher без dependencies към пакета `runtime`. | Включва собствен парсер + VM wiring. Ползва се за демонстрации и smoke тестове на езиковата повърхност. |

## Насоки за стабилизация

- Нови фийчъри са стопирани за всички ядра; позволени са само bugfix-и, security patches и документални корекции.
- Крос-ядрени промени задължително се описват тук (добавяне/премахване на ядро или промяна в ролята му).
- Линк към релевантни ръководства: `docs/NATIVE_BACKENDS.md`, `docs/VM_RUNTIME_COMPLETION.md`, `docs/EXECUTION_MODES.md` – използвайте ги при triage.

Поддържай този файл актуален при всяка промяна на списъка с ядра или техните отговорности.




