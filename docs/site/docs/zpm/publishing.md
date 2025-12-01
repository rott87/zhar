# Публикуване на пакети

## Подготовка

### 1. Валиден манифест

```toml
[package]
name = "моят-пакет"
version = "1.0.0"
description = "Описание"
authors = ["Име <email@example.com>"]
license = "MIT"
```

### 2. README.md

```markdown
# моят-пакет

Описание на пакета.

## Инсталация

\`\`\`bash
zpm add моят-пакет
\`\`\`

## Използване

\`\`\`zhar
импортирай { функция } от моят-пакет
\`\`\`
```

### 3. Структура

```
моят-пакет/
├── zpm.toml
├── README.md
├── LICENSE
└── src/
    └── main.zhar
```

## Автентикация

```bash
zpm login
# Въведете API ключ от registry.zhar-lang.org
```

## Публикуване

```bash
# Проверка
zpm publish --dry-run

# Публикуване
zpm publish
```

## Версиониране

Следвайте [Semantic Versioning](https://semver.org/):

- **MAJOR** (1.0.0 → 2.0.0): Breaking changes
- **MINOR** (1.0.0 → 1.1.0): Нови features
- **PATCH** (1.0.0 → 1.0.1): Bug fixes

## Best Practices

1. ✅ Добра документация
2. ✅ Тестове
3. ✅ Changelog
4. ✅ Semantic versioning
5. ✅ Минимални зависимости

