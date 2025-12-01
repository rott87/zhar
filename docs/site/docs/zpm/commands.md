# ZPM Команди

## init

Създава нов проект.

```bash
zpm init [име]
```

Създава:
- `zpm.toml` - манифест
- `src/main.zhar` - входна точка
- `.gitignore`

## add

Добавя зависимост.

```bash
zpm add <пакет>[@версия]
```

Примери:
```bash
zpm add zhar-http
zpm add zhar-json@^1.0.0
zpm add zhar-cli@~2.0
```

## update

Обновява зависимости.

```bash
zpm update [пакет]
```

## lock

Генерира lock файл.

```bash
zpm lock
```

Създава `zpm.lock` с точни версии.

## vendor

Копира зависимостите локално.

```bash
zpm vendor
```

Създава `.zpm/vendor/`.

## publish

Публикува пакет в registry.

```bash
zpm publish [път]
```

Изисква:
- Валиден `zpm.toml`
- Автентикация

## search

Търси пакети.

```bash
zpm search <заявка>
```

```bash
$ zpm search http
Found packages:
  - zhar-http (v1.0.0): HTTP client
  - zhar-http-server (v1.0.0): HTTP server
```

## info

Показва информация за пакет.

```bash
zpm info <пакет>
```

## list

Показва инсталирани пакети.

```bash
zpm list
```

```bash
$ zpm list
Installed packages:
  - zhar-http (v1.0.0)
  - zhar-json (v1.0.0)
```

