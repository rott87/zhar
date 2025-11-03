# zpm — пакетен мениджър (скелет)

Цел: локално управление на зависимости за ЖАР проекти, offline-friendly.

## Файлове
- zhar.toml — декларативна конфигурация на проекта и зависимостите
- zpm.lock — заключен списък от зависимости с фиксирани източници/контроли (checksum)
- zharlibs/ — локален vendor кеш (копия на зависимости)

Пример zhar.toml:
```toml
[project]
name = "myapp"
version = "0.1.0"

[deps]
foo = "./vendor/foo.zhar"
bar = "1.2.3"  # бъдеща версияция (планирано)
```

Пример zpm.lock:
```toml
# auto-generated
[[deps]]
name = "foo"
source = "./vendor/foo.zhar"
checksum = "sha256:..."
```

## Команди
- zhar pkg init — създава zhar.toml (ако липсва) и празен zpm.lock
- zhar pkg add NAME=PATH — добавя зависимост (локален път)
- zhar pkg lock — генерира zpm.lock от [deps]
- zhar pkg vendor — копира локалните зависимости в zharlibs/

Забележки:
- Първоначално се поддържат само локални пътища (без мрежа).
- checksum: sha256 на файла (ако съществува) — за детерминистичност.
- В бъдеще: версии/репозитории/подписване.
