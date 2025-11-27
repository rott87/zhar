# TODO_BACKEND_FULL_UPDATE.md

# Цел: Развитие на backend-а до пълна функционалност без да се закача/чупи текущата разработка

---

## 0. Организация и принципи

- [ ] Създай нов branch за ъпдейта
  - име примерно: `backend-full-update` или `backend-hardening`

- [ ] Всички промени да са **инкрементални**:
  - не се трият стари файлове
  - не се променя публичен API разрушаващо
  - добавяме нови функции, wrapper-и и флагове

- [ ] Обновяваме документацията за версията, но не махаме старите раздели – отбелязваме новото като „v2 backend" или „нов backend слой"

---

## 1. Backend core (Python слой) – безопасно API

### 1.1. Нов резултатен тип и грешки

- [ ] Създай НОВ файл `core/backend/result.py`:
  - [ ] Дефинирай `BackendResult` (NamedTuple или dataclass):
    - `bytecode: Optional[Any]`
    - `native_code: Optional[bytes]`
    - `error: Optional[str]`
    - `diagnostics: Optional[dict]` (по желание)
  - [ ] Дефинирай `BackendError(Exception)` за вътрешна употреба

> Забележка: не мести нищо от съществуващите файлове – това е чисто нов модул.

### 1.2. Разширение на BackendCompiler – без чупене

- [ ] В `core/backend/compiler.py`:
  - [ ] Остави съществуващия метод `compile(...)` непроменен като подпис
  - [ ] Добави НОВ метод `compile_with_result(...)`:
    - вход: `typed_ir`, `target`
    - връща `BackendResult`
  - [ ] Направи стария `compile(...)` да използва вътрешно `compile_with_result(...)`:
    - ако има `bytecode` → връща (bytecode, None, None)
    - ако има `native_code` → връща (None, native_code, None)
    - ако има `error` → връща (None, None, error)

### 1.3. По-строги грешки без breaking changes

- [ ] В новия метод `compile_with_result(...)`:
  - [ ] Премахни „празен binary" fallback – не връщай `b""` като „успех"
  - [ ] При липса на Rust backend:
    - `BackendResult(bytecode=None, native_code=None, error="Rust backend не е наличен ...")`
  - [ ] При exception вътре в `_compile_to_native`:
    - лог с traceback
    - `BackendResult(..., error="Грешка при AOT компилация: ...")`

- [ ] Старият код `_compile_to_native(...)`:
  - [ ] Не го трий
  - [ ] Само адаптирай връщаните стойности да са по-ясни (по желание)
  - [ ] Всички промени да са съвместими със стария `compile(...)`

### 1.4. IR сериализация с версия (ненарушаваща)

- [ ] В `typed_ir.program.serialize()` или в backend слоя:
  - [ ] Добави малко wrapper ниво:
    - ако `serialize()` връща `dict`, обогати с поле: `"ir_version": "1"`
  - [ ] Не променяй съществуващия формат на ключове, само добави още едно поле

- [ ] Добави малка helper-функция в `core/backend/utils.py` (НОВ файл):
  - например `def serialize_ir(typed_ir) -> bytes: ...`
  - вътре да слага `ir_version`
  - backend да използва този helper, вместо да serialize-ва директно

---

## 2. Rust core – стабилен AOT API (v2), без да пипаме старото

### 2.1. Нов AOT входен API

- [ ] В `rust_core`:
  - [ ] Остави сегашния `compile_aot(...)` както си е
  - [ ] Създай НОВА функция `compile_aot_v2(...)`:
    - аргументи: `ir_json: &[u8]`, `target: &str`, `optimize: bool`, `output_path: Option<&str>`
    - връща `Result<Vec<u8>, CompileError>`
  - [ ] Ако е нужно, създай нов модул `aot_v2` и го експортирай през `lib.rs`

- [ ] Функцията v2 да валидира `ir_version` и при несъвпадение да връща грешка

### 2.2. Python ↔ Rust интеграция (нов слой)

- [ ] В `core/rust_integration.py` (или аналогичния файл):
  - [ ] Остави съществуващите импорти/функции
  - [ ] Добави НОВ wrapper `compile_aot_v2(...)`:
    - вика Rust `compile_aot_v2`
    - мапва Rust грешките към Python `BackendError` или string

- [ ] В новия метод `BackendCompiler.compile_with_result(...)` използвай v2 API:
  - [ ] А старата логика да остане за съвместимост през стария `compile(...)` ако е нужно

### 2.3. Rust тестове (нови, не пипат старите)

- [ ] Добави нов тестов файл в `rust_core/tests/`:
  - име: `aot_v2_tests.rs`

- [ ] Тестове:
  - [ ] Подай фиксиран IR JSON (hello world) → провери, че `compile_aot_v2` връща `Ok(Vec<u8>)` с дължина > 0
  - [ ] Подай IR JSON с грешна `ir_version` → очаквай `Err`

---

## 3. CLI интеграция – нови опции, без да чупим старите

### 3.1. Нов под-команда или флагове

- [ ] В `cli`:
  - Вариант А (по-безопасен): НОВА подкоманда `backend-compile`
    - `zhar backend-compile file.zhar --target native-exe --backend rust`
  - Вариант Б: нови флагове към `compile` (но да НЕ махаме съществуващите)
    - `zhar compile file.zhar --backend=rust --target=native-exe`

- [ ] За този ъпдейт е по-безопасно:
  - [ ] Да добавим НОВА подкоманда `backend-compile`, без да пипаме текущата `compile`

### 3.2. Използване на новия BackendCompiler API

- [ ] НОВАТА подкоманда да:
  - [ ] Създава `CompilationTarget` от аргументите
  - [ ] Използва `compile_with_result(...)`
  - [ ] При `error` да показва ясно съобщение и exit code ≠ 0
  - [ ] При успех:
    - ако има `bytecode` → запис в `.zbc`
    - ако има `native_code` → запис в `build/<име>.exe|.so|.dll|.dylib`

### 3.3. Config и env flags (ненарушаващо)

- [ ] Добави опционална env променлива, напр. `ZHAR_NEW_BACKEND=1`:
  - [ ] Ако е сетната, CLI може вътрешно да предпочете новия API
  - [ ] Ако не е сетната – поведението да остане както досега

---

## 4. Тестове и CI – само добавяме нови job-ове

### 4.1. Unit тестове за BackendCompiler (нови)

- [ ] В `tests/backend/test_backend_compiler.py` (НОВ файл):
  - [ ] Тест „VM bytecode":
    - използвай фиктивен или реален малък `typed_ir`
    - `compile_with_result` → очаквай `bytecode != None`, `error is None`
  - [ ] Тест „липсва Rust backend":
    - monkeypatch `_check_rust_backend` да върне False
    - `native_exe` target → очаквай `error` да е зададено
  - [ ] Тест „симулиран AOT success":
    - monkeypatch `compile_aot_v2` да върне фиктивен `Vec<u8>`
    - очаквай `native_code` да е непразен

### 4.2. Интеграционен тест end-to-end (нов)

- [ ] НОВ файл `tests/integration/test_backend_aot.py`:
  - [ ] Стартира `zhar backend-compile examples/hello.zhar --target native-exe`
  - [ ] Проверява, че binary файлът съществува
  - [ ] Стартира binary-то и проверява stdout

### 4.3. CI pipeline – нови job-ове

- [ ] В CI конфигурацията (GitHub Actions / Forgejo):
  - [ ] Добави нов job „Backend v2 tests":
    - build на `rust_core` с AOT v2
    - `pytest tests/backend/`
    - `pytest tests/integration/test_backend_aot.py`
  - [ ] Не махай старите job-ове – само добавяй

---

## 5. Документация – добавяне на нови секции

### 5.1. Док в `core/backend/README.md`

- [ ] Добави раздел „Backend v2 (non-breaking update)":
  - [ ] Обясни `BackendResult`
  - [ ] Обясни `compile_with_result`
  - [ ] Опиши Rust `compile_aot_v2` накратко

### 5.2. Главен README / docs

- [ ] В главния `README.md`:
  - [ ] Добави кратка секция „Компилация до native код (backend v2)"
  - [ ] Покажи пример с `zhar backend-compile ...`

- [ ] В docs (MkDocs):
  - [ ] Нов документ „backend-v2.md" под раздел „За разработчици"
  - [ ] Описан pipeline: `.zhar → Typed IR → BackendCompiler → Rust AOT`

---

## 6. Статус и матрици – само допълване

### 6.1. STABILITY_MATRIX.md

- [ ] Добави редове:
  - „Backend v2 API (Python) – статус: Beta/Stable"
  - „Rust AOT v2 – статус: Beta/Stable"
  - „CLI backend-compile – статус: Experimental/Beta"

### 6.2. GOLDEN_TESTS_REPORT.md

- [ ] Добави секция „Backend AOT tests":
  - брой end-to-end тестове през новия backend
  - текущ статус (passed/failed)

### 6.3. STABILIZATION_STATUS.txt (ако ползваш за този ъпдейт)

- [ ] Нова секция за `backend-full-update`:
  - какво е завършено
  - какво още остава (ако има)

---

## 📊 Прогрес

| Секция | Статус | Бележки |
|--------|--------|---------|
| 0. Организация | ✅ Done | Branch `backend-full-update` |
| 1. Backend Python | ✅ Done | result.py, utils.py, compiler.py |
| 2. Rust AOT v2 | ✅ Done | compile_aot_v2 в rust_integration.py |
| 3. CLI | ✅ Done | backend-compile команда |
| 4. Тестове | ✅ Done | tests/backend/test_backend_compiler.py |
| 5. Документация | ✅ Done | core/backend/README.md |
| 6. Статус матрици | ✅ Done | STABILITY_MATRIX.md обновен |

---

## 🎯 Приоритет на изпълнение

1. **Първо**: Секция 0 (branch) + Секция 1.1 (result.py)
2. **Второ**: Секция 1.2-1.4 (BackendCompiler разширение)
3. **Трето**: Секция 2 (Rust AOT v2)
4. **Четвърто**: Секция 3 (CLI)
5. **Пето**: Секция 4 (тестове)
6. **Шесто**: Секция 5-6 (документация, статус)

---

*Създаден: Ноември 2025*
*Последна актуализация: —*

