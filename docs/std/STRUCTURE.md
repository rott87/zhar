# Стандартна библиотека на ЖАР — Структура

**Версия:** 0.2 (стабилизация)  
**Дата:** ноември 2025

## Философия

Една, стабилна, унифицирана стандартна библиотека в `std/`.

**zharlibs/** е САМО за vendor (външни зависимости чрез `zhar pkg vendor`).

## Структура на std/

```
std/
├── core/              # Базови типове, функции
│   ├── types.zhar     # Типови проверки
│   ├── builtins.zhar  # Разширени builtins
│   └── utils.zhar     # Помощни
│
├── math/              # Математика
│   ├── arithmetic.zhar
│   ├── algebra.zhar
│   ├── geometry.zhar
│   ├── trig.zhar
│   ├── stats.zhar
│   └── complex.zhar
│
├── strings/           # Операции върху низове
│   ├── format.zhar
│   ├── parse.zhar
│   └── regex.zhar
│
├── collections/       # Структури от данни
│   ├── lists.zhar
│   ├── dicts.zhar
│   ├── sets.zhar
│   ├── queues.zhar
│   └── trees.zhar
│
├── io/                # Вход/Изход
│   ├── files.zhar
│   ├── streams.zhar
│   ├── buffers.zhar
│   └── console.zhar
│
├── time/              # Време и дата
│   ├── clock.zhar
│   ├── date.zhar
│   ├── timer.zhar
│   └── sleep.zhar
│
├── net/               # Мрежа
│   ├── http.zhar
│   ├── tcp.zhar
│   └── url.zhar
│
├── async/             # Асинхронност
│   ├── events.zhar
│   ├── await.zhar
│   └── timers.zhar
│
├── graphics/          # Графика (експериментално)
│   ├── draw.zhar
│   └── animation.zhar
│
├── system/            # Системни
│   ├── os.zhar
│   ├── env.zhar
│   └── process.zhar
│
├── errors/            # Грешки
│   ├── try_except.zhar
│   └── traceback.zhar
│
└── bridges/           # FFI мостове
    ├── Python.zhar
    ├── Ruby.zhar
    └── PHP.zhar
```

## Правила за импортиране

### От ЖАР код:

```zhar
# Импортиране на цял модул
импортирай std/math/arithmetic

# Използване
arithmetic.Събери(2, 3)
```

### От VM (Python):

```python
# core/runtime/loader.py търси в:
# 1. cwd (текуща директория)
# 2. std/ (стандартна библиотека)
# 3. zharlibs/ (vendored зависимости)
```

## Миграция

1. ✅ Създаване на нова структура в std/
2. ⏳ Преместване на модули от zharlibs/ → std/ (с преименуване)
3. ⏳ Обновяване на loader логиката
4. ⏳ Изчистване на zharlibs/ (само за vendor)
5. ⏳ Обновяване на тестовете

## Vendor (zharlibs/)

- **САМО** за външни зависимости инсталирани чрез `zhar pkg vendor`
- Не е част от стандартната библиотека
- `.gitignore` по подразбиране

## Статус

- [x] Документация на структурата
- [ ] Унифициране на std/
- [ ] Почистване на zharlibs/
- [ ] Обновяване на loader
- [ ] Тестове
