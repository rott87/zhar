# Инсталация на ZPM

ZPM се инсталира автоматично с ЖАР.

## Проверка

```bash
zpm --version
# zpm 2.0.0
```

## Конфигурация

### Глобална конфигурация

```bash
~/.zpm/config.toml
```

```toml
[registry]
default = "https://registry.zhar-lang.org"

[cache]
path = "~/.zpm/cache"
max_size = "1GB"

[security]
verify_signatures = true
```

### Проектна конфигурация

```bash
./zpm.toml
```

## Директории

| Път | Описание |
|-----|----------|
| `~/.zpm/cache/` | Кеш на пакетите |
| `~/.zpm/packages/` | Глобални пакети |
| `./.zpm/` | Локални пакети |

