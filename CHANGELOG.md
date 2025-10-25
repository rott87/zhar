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
