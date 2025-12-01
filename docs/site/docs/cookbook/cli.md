# CLI рецепти

## File Processor

```zhar
импортирай { ArgParser } от zhar-cli
импортирай { прочети, запиши } от файлове

нека parser = нов ArgParser("File Processor")
parser.add("input", "Входен файл")
parser.add("output", "Изходен файл", optional=истина)
parser.add("--upper", "Главни букви", flag=истина)

нека args = parser.parse()

нека съдържание = прочети(args.input)

ако args.upper тогава
    нека съдържание = съдържание.големи()
край

ако args.output тогава
    запиши(args.output, съдържание)
иначе
    печат съдържание
край
```

## Progress Bar

```zhar
импортирай { ProgressBar } от zhar-cli

нека items = диапазон(0, 100)
нека progress = нов ProgressBar(items.дължина())

за i в items
    # Работа...
    progress.update()
край

progress.finish()
```

## Colored Output

```zhar
импортирай { Colors } от zhar-cli

печат Colors.green("✅ Успех!")
печат Colors.red("❌ Грешка!")
печат Colors.yellow("⚠️ Предупреждение")
печат Colors.blue("ℹ️ Информация")
```

## Interactive Menu

```zhar
импортирай { Menu } от zhar-cli

нека menu = нов Menu("Изберете опция:")
menu.add("1", "Създай нов")
menu.add("2", "Редактирай")
menu.add("3", "Изтрий")
menu.add("q", "Изход")

нека избор = menu.show()
```

