# Changelog

## 2025-10-25 — Bridges & Demos
- Ruby bridge:
  - Добавен `core/bridges/ruby_server.rb` с авто-require за stdlib.
  - Python мост `core/bridges/ruby_bridge.py` + алиаси `get_bridge()`/`available()`.
  - Вградено `RubyВикай` и `RubyЗареди` във VM.
  - Демота: `examples/ruby_demo.zhar` (v1.1, fix `String#upcase`), `examples/ruby_stdlib_demo.zhar` (v1.2).
- Python bridge:
  - Добавен `core/bridges/python_bridge.py` с авто-импорт на модули.
  - Вградени `PythonВикай` и `PythonЗареди`; демо `examples/python_stdlib_demo.zhar`.
- PHP bridge:
  - Добавен `core/bridges/php_server.php` и `core/bridges/php_bridge.py`.
  - Вградени `PHPВикай`, `PHPЗареди`, `PHPСъздай` (handle-базиран OOP).
  - Composer autoload се зарежда автоматично при наличие на `vendor/autoload.php`.
  - Демота: `examples/php_stdlib_demo.zhar`, `examples/php_oop_demo.zhar`.
- VM:
  - Регистрация на новите мостове; съвместимост с предишни импорти.
- Бележка:
  - Демотата избягват вложени списъци в аргументи поради ограничение в quick-лексера.

## 1.0-1α — Parser V1 (2025-10-25)
- Нов Unicode лексер с поддръжка на `()[]{},:` и escape-ни низове.
- Pratt парсер: изрази, списъци, речници, повиквания, присвояване.
- Временен AST изпълнител (dev режим).
- CLI override: при `-E ast` или `ZHAR_ENGINE=ast` се ползва Parser V1.
- Safety wrappers за `_cmd_run()` и `run_source()` за принудително минаване през Parser V1.
- Демота и тестове (към момента 10/40 acceptance).

## 1.0-2α — Hardening & CI (2025-10-25)
- Python bridge: safe-mode (allowlist/denylist) по подразбиране.
- Ruby/PHP bridges: таймаут, rlimits, stderr логове, опционално понижаване на привилегии.
- Smoke тестове + pytest/coverage; CI workflow (.github/workflows/ci.yml).
- Документация: SECURITY.md, BRIDGES.md, RELEASE.md.
