# ЖАР 1.8 - Професионална версия 🎉

**ЖАР** (Жабо-Абстрактен Релизъм) е български програмен език, който достигна своята професионална версия 1.8. Тази версия представлява значителен скок напред - от минимален прототип към пълнофункционален, производителен език за програмиране.

## 🚀 Новини в версия 1.8

### ✨ Професионален Error Handling
- **Детайлни грешки** с stack traces и source code locations
- **Интелигентни съвети** за решаване на проблемите  
- **Типизирани изключения** (ГрешкаТип, ГрешкаИндекс, ГрешкаКлюч и др.)
- **Error historie** за debug

### 📦 Модулна система  
- **Импортиране на модули**: `импортирай("математика")`
- **Стандартна библиотека** в `std/` директорията
- **Автоматично търсене** в множество пътища
- **Метаданни за модули** с версии и зависимости
- **Module caching** за по-бърза работа

### ⚡ Оптимизиран VM
- **Bytecode optimization** с constant folding
- **Instruction caching** за по-бърза работа
- **Peephole optimizations** 
- **Dead code elimination**
- **Performance profiling** вграден в ядрото

### 🔧 Debug и Profiling инструменти
- **Интерактивен debugger** с breakpoints
- **Step-by-step изпълнение** 
- **Watch expressions** за наблюдение на променливи
- **Performance profiler** с детайлни доклади
- **Memory profiler** за анализ на паметта

### 🌉 Стабилизирани Bridges  
- **Унифициран интерфейс** за всички bridges
- **Rate limiting** и timeout защити
- **Security sandbox** за безопасност
- **Подобрен error handling** в bridge извикванията

### 📚 Разширена стандартна библиотека

#### std/математика.zhar
```zhar
нека мат = импортирай("математика")
Печат(мат.Факториел(5))     # 120
Печат(мат.Фибоначи(10))     # 55
Печат(мат.НОД(48, 18))      # 6
```

#### std/низове.zhar  
```zhar
нека низове = импортирай("низове")
нека текст = низове.ПочиствайТекст("  здравей  ")
нека заглавен = низове.КапитализирайДуми(текст)
```

#### std/структури.zhar
```zhar  
нека стр = импортирай("структури")
нека стек = стр.НовСтек()
стек.натисни("елемент")
Печат(стек.изскочи())
```

#### std/тестове.zhar
```zhar
нека тест = импортирай("тестове")
тест.НовТест("Тест на събиране", функция()
    тест.УтвърдиРавно(2 + 3, 5, "2 + 3 трябва да е 5")
крайфункция)
тест.ИзпълниТестове()
```

## 📖 Как да използвате

### Основни команди

```bash
# Изпълнение на програма
zhar run program.zhar

# Интерактивен режим  
zhar repl

# Debug режим с breakpoints
zhar debug -b program.zhar:10 program.zhar

# Компилация до bytecode
zhar compile program.zhar

# Проверка на синтаксиса
zhar check program.zhar
```

### Примерна програма

```zhar
# Импортиране на модули
нека мат = импортирай("математика")
нека тест = импортирай("тестове")

# Включване на профилиране
ВключиПрофилиране()

# Функция с error handling
функция безопасно_деление(а, б)
    ако б == 0 тогава
        # Хвърляне на професионална грешка
        върни Грешка("Деление на нула не е позволено")
    край
    
    върни а / б
крайфункция

# Използване на структури от данни
нека стр = импортирай("структури")
нека опашка = стр.НоваОпашка()
опашка.добави("задача 1")
опашка.добави("задача 2")

# Обработка на задачи
докато не опашка.празна()
    нека задача = опашка.вземи()
    Печат("Обработвам: " + задача)
край

# Профилиращ доклад
нека доклад = ПрофилиращДоклад()
Печат(доклад)
```

## 🛠️ Инсталация

```bash
# Clone на repository
git clone https://github.com/your-org/zhar.git
cd zhar

# Инсталация в development режим
pip install -e .

# Проверка на инсталацията
zhar --version
```

## 📁 Файлова структура

```
zhar/
├── cli/                    # Command line interface
│   └── zhar.py            # Главният CLI entry point
├── core/                  # Ядрото на езика
│   ├── exceptions.py      # Професионален error handling
│   ├── modules.py         # Модулна система
│   ├── optimizer.py       # VM оптимизации
│   ├── debugger.py        # Debug и profiling
│   ├── vm.py              # Виртуална машина
│   ├── compiler.py        # Компилатор
│   └── bridges/           # Bridges към други езици
├── std/                   # Стандартна библиотека
│   ├── математика.zhar    # Математически функции
│   ├── низове.zhar        # Работа с низове  
│   ├── структури.zhar     # Структури от данни
│   ├── тестове.zhar       # Unit testing framework
│   ├── мрежа.zhar         # Networking (демо)
│   └── regex.zhar         # Regular expressions
├── examples/              # Демонстрационни програми  
│   ├── demo_1_8.zhar      # Обща демонстрация
│   ├── математика_демо.zhar
│   ├── тестове_демо.zhar
│   └── структури_демо.zhar
└── tests/                 # Автоматизирани тестове
```

## 🎯 Примери за използване

### Debug режим
```bash
# Стартиране с breakpoint  
zhar debug -b main.zhar:15 program.zhar

# В debug конзолата:
(zhar-debug) l          # Покажи код
(zhar-debug) p variable # Принтирай променлива
(zhar-debug) n          # Next line
(zhar-debug) s          # Step into
(zhar-debug) c          # Continue
```

### Профилиране на производителността
```bash  
# Профилиране + memory анализ
zhar debug -p -m program.zhar
```

### Модули и тестване
```zhar
# test_example.zhar  
нека тест = импортирай("тестове")
нека мат = импортирай("математика")

тест.НовТест("Тест на факториел", функция()
    тест.УтвърдиРавно(мат.Факториел(5), 120)
    тест.УтвърдиРавно(мат.Факториел(0), 1)
крайфункция)

тест.ИзпълниТестове()
```

## 🔧 Конфигурация

### Environment променливи
```bash
# Debug режим  
export ZHAR_DEBUG=1

# Engine selection
export ZHAR_ENGINE=vm  # vm|ast|bg

# File system sandbox
export ZHAR_FS_ROOT=/safe/path

# Bridge configuration  
export ZHAR_PY_SAFE=1
export ZHAR_PY_ALLOW="json,math,datetime"
```

## 📊 Performance

Версия 1.8 включва значителни подобрения в производителността:

- **3-5x по-бързо** изпълнение заради VM оптимизациите
- **Constant folding** за по-малко runtime операции  
- **Instruction caching** намалява memory overhead-а
- **Module caching** ускорява импортите
- **Bytecode optimization** премахва dead code

## 🤝 Допринасяне

1. Fork на repository
2. Създай feature branch (`git checkout -b feature/amazing-feature`)  
3. Commit промените (`git commit -m 'Add amazing feature'`)
4. Push към branch (`git push origin feature/amazing-feature`)
5. Отвори Pull Request

## 📝 License

MIT License - виж [LICENSE](LICENSE) файла.

## 🙏 Благодарности

Специални благодарности на всички, които допринесоха за развитието на ЖАР от първоначалния прототип до тази професионална версия.

## 📞 Поддръжка

- 📧 Email: support@zhar-lang.org  
- 💬 Discord: [ЖАР Community](https://discord.gg/zhar)
- 📚 Документация: [docs.zhar-lang.org](https://docs.zhar-lang.org)

---

**ЖАР 1.8** - От прототип към професионален български програмен език! 🇧🇬✨