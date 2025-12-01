# zpm.toml Манифест

## Структура

```toml
[package]
name = "моят-пакет"
version = "1.0.0"
description = "Описание на пакета"
authors = ["Име <email@example.com>"]
license = "MIT"
repository = "https://github.com/user/repo"

[dependencies]
zhar-http = "^1.0.0"
zhar-json = "~1.0"

[dev-dependencies]
zhar-test = "^1.0.0"

[scripts]
test = "zhar test"
build = "zhar build"
```

## Полета

### [package]

| Поле | Задължително | Описание |
|------|--------------|----------|
| `name` | ✅ | Име на пакета |
| `version` | ✅ | Версия (semver) |
| `description` | ❌ | Описание |
| `authors` | ❌ | Автори |
| `license` | ❌ | Лиценз |
| `repository` | ❌ | URL към repo |
| `keywords` | ❌ | Ключови думи |

### [dependencies]

Формати за версии:

| Формат | Описание |
|--------|----------|
| `"1.0.0"` | Точна версия |
| `"^1.0.0"` | Compatible (>=1.0.0 <2.0.0) |
| `"~1.0.0"` | Patch updates (>=1.0.0 <1.1.0) |
| `">=1.0"` | Минимална версия |
| `"*"` | Всяка версия |

### [scripts]

```toml
[scripts]
test = "zhar test tests/"
lint = "zhar check src/"
build = "zhar build --release"
```

Изпълнение:
```bash
zpm run test
zpm run build
```

