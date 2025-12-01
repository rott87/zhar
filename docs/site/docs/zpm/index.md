# 📦 ZPM Package Manager

ZPM е официалният package manager за ЖАР.

## Команди

| Команда | Описание |
|---------|----------|
| [init](commands.md#init) | Създава нов проект |
| [add](commands.md#add) | Добавя зависимост |
| [update](commands.md#update) | Обновява зависимости |
| [lock](commands.md#lock) | Генерира lock файл |
| [vendor](commands.md#vendor) | Кешира локално |
| [publish](commands.md#publish) | Публикува в registry |
| [search](commands.md#search) | Търси пакети |
| [info](commands.md#info) | Информация за пакет |
| [list](commands.md#list) | Инсталирани пакети |

## Бърз старт

```bash
# Създай проект
zpm init моят_проект
cd моят_проект

# Добави зависимости
zpm add zhar-http
zpm add zhar-json

# Инсталирай
zpm install

# Изпълни
zhar run main.zhar
```

## Документация

- [Инсталация](installation.md)
- [Команди](commands.md)
- [Манифест (zpm.toml)](manifest.md)
- [Публикуване](publishing.md)

