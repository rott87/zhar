# 🐍 Python Core

Референтното ядро на ЖАР.

## Статус

🔵 **Reference Implementation**

## Характеристики

- ✅ Пълна спецификация
- ✅ Лесно за разбиране
- ✅ Добро за обучение
- ✅ Бърз development цикъл
- ⚠️ По-бавно от Rust

## Използване

```bash
zhar --runtime=python run script.zhar
```

## Кога да използвате?

- 🎓 Обучение
- 🔧 Прототипиране
- 🐛 Debugging
- 📚 Изучаване на имплементацията

## Структура

```
core/
├── lexer.py      # Токенизация
├── parser.py     # AST
├── compiler.py   # Bytecode
├── vm.py         # Virtual Machine
└── types.py      # Типова система
```

## Разработка

```bash
# Тестове
pytest tests/

# Type checking
mypy core/
```

