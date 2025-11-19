# 🔗 ABI / FFI Policy

Този документ описва как поддържаме стабилност на ЖАР ABI-то и какви гаранции даваме за външните мостове (Python / C++ / Go).

---

## 1. Semantic Versioning на FFI

| Вид промяна | Пример | Какво правим |
|-------------|--------|--------------|
| 🟥 **Breaking** | Променен подпис на `zhar_vm_run`, премахнат export, различен layout на `ZharValue` | Повишаваме **major** версия (`2.x → 3.0`) и отбелязваме в release notes / ABI changelog |
| 🟧 **Additive** | Нов export, ново поле с default в struct (запазен layout) | Повишаваме **minor** (`2.2 → 2.3`), документираме feature flag / capability |
| 🟩 **Patch** | Bugfix без промяна на ABI, вътрешна оптимизация | Повишаваме **patch** (`2.2.23 → 2.2.24`) |

**Правила:**

1. публичните headers (`rust_core/include/zhar_core_abi.h`, `core/native/cpp/zhar_cpp_core.h`) са източник на истина;
2. `cbindgen` генерира Rust ABI header; commit трябва да съдържа актуалния артефакт;
3. всички външни crate/мостове получават release notes при breaking промяна;
4. commits трябва да реферират issue с етикет `abi` и да описват ефекта върху мостовете.

---

## 2. Capability Matrix

| Capability | Python Bridge (`zhar_core` bindings) | C++ API (`zhar_core_v3` / `zhar_cpp_core`) | Go Bridge (`bindings/go`) |
|------------|--------------------------------------|--------------------------------------------|---------------------------|
| Call ЖАР код → host | ✅ `zhar_core.run()` | ✅ `zhar_core_v3_run` / VM API | ✅ `RunScript` |
| Host функции → ЖАР | ✅ Callbacks чрез `PyFunction` и `@bridge` декоратори | ✅ C ABI hooks (`zhar_register_native_fn`) | ⚠️ Частична – само sync функции |
| Sandbox / Capabilities | ✅ BaseBridge profiles (`strict`, `sandboxed`, `open`) | ✅ Capability flags в VM config | ⚠️ Planned (`#221`) |
| Streaming I/O | ✅ `read` / `write` bindings + asyncio adapters | ✅ Custom IO handlers (`ZharIOCallbacks`) | ❌ Не е имплементирано |
| Error propagation | ✅ Python exceptions ↔ `ZharError` | ✅ `std::expected` стил + error codes | ✅ Go `error` + sentinel values |
| Unicode & locale | ✅ Full UTF-8, NFC | ✅ UTF-8 enforced in CMake | ✅ Basic UTF-8, pending locale (#203) |
| Async execution | ✅ asyncio bridge (beta) | ⚠️ Experimental `parallel_vm` | ❌ Not yet |

> Ако capability липсва или е експериментална, issue трябва да реферира таблицата (пример: `⚠️ Planned (#221)`).

---

## 3. CI Compatibility Gates

### 3.1 cargo-deny

- Конфигурация: `rust_core/deny.toml`
- Проверява лицензите, забранени зависимости, security advisories
- Стартира се в GitHub Actions (`abi-check.yml`) при push / PR към `rust_core/**`

### 3.2 cbindgen diff

- Конфигурация: `rust_core/cbindgen.toml`
- `cbindgen` генерира `include/zhar_core_abi.generated.h`
- CI сравнява с комитнатия `include/zhar_core_abi.h`
  - ако има разлика → build failed → трябва да commit-нем новия header и увеличим версията според политиката

### 3.3 Manual checklist (release)

- Удостоверяваме в release notes:
  - нови/премахнати символи
  - промени в layout-ите на structs
  - бележки за мостовете (Python/C++/Go capability matrix)
- `docs/RELEASE_CHECKLIST.md` получава нов чекбокс: “ABI headers regenerated & committed”.

---

## 4. Как да обновиш ABI

1. **Направи промяната** (Rust crate / C++ ядро);
2. **Regenerate** headers:
   ```bash
   cd rust_core
   cbindgen --config cbindgen.toml --crate zhar_core --output include/zhar_core_abi.h
   ```
3. **Bump версията** съгласно таблицата от секция 1;
4. **Обнови capability matrix** (ако добавяш/премахваш функционалност);
5. **Добави release notes** + linked issue;
6. **Пусни тестовете**: `cargo deny check`, `cargo test`, `./scripts/create_release.sh --channel alpha`.

---

## 5. Future work

- 🔄 Автоматична синхронизация на capability matrix с документацията на мостовете;
- 🧪 Contract тестове за Python/C++/Go bridges (golden headers + integration suites);
- 📦 Публикуване на ABI artifacts (`zhar_core_abi.h`, `libzhar_core.so`, `.dll`) към GitHub Releases.

