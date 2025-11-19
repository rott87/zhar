# Contributing to ЖАР

Благодарим ви за интереса към проекта! 🎉

## Кодекс на поведение

- Бъдете уважителни и толерантни
- Насърчавайте конструктивна критика
- Фокус върху подобрението на проекта
- Приемайте различни мнения

## Как да помогнете?

### 🐛 Докладване на бъгове

1. Проверете дали бъгът [вече не е докладван](https://github.com/yourusername/zhar/issues)
2. Създайте нов issue с:
   - **Заглавие**: Кратко описание
   - **Описание**: Детайлно обяснение
   - **Стъпки за възпроизвеждане**: 1, 2, 3...
   - **Очаквано поведение**: Какво трябва да стане
   - **Реално поведение**: Какво се случва
   - **Среда**: OS, Python версия, ЖАР версия
   - **Код пример**: Минимален reprocase

Шаблон:
```markdown
## Описание
[Кратко описание на проблема]

## Стъпки за възпроизвеждане
1. Създай файл `test.zhar` с:
   ```zhar
   Печат("тест")
   ```
2. Изпълни `zhar test.zhar`
3. Виж грешка

## Очаквано поведение
Трябва да принтира "тест"

## Реално поведение
ValueError: ...

## Среда
- OS: Fedora 39
- Python: 3.11.5
- ЖАР: 0.2.0-alpha
```

### ✨ Предлагане на нови функции

1. Проверете [roadmap](README.md#-roadmap)
2. Отворете issue с етикет "enhancement":
   - **Мотивация**: Защо е нужна тази функция?
   - **Use case**: Конкретни примери за употреба
   - **Предложен синтаксис**: Как би изглеждал кодът?
   - **Алтернативи**: Други подходи, които сте разгледали

### 🔨 Код принос

#### Първи стъпки

```bash
# 1. Fork на репото в GitHub

# 2. Clone на вашия fork
git clone https://github.com/YOUR_USERNAME/zhar.git
cd zhar

# 3. Добави upstream remote
git remote add upstream https://github.com/yourusername/zhar.git

# 4. Създай виртуална среда
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\Activate.ps1  # Windows

# 5. Инсталирай в editable режим
pip install -e .

# 6. Инсталирай dev зависимости
pip install pytest pytest-cov black ruff mypy
```

#### Работен процес

```bash
# 1. Синхронизирай с upstream
git fetch upstream
git checkout main
git merge upstream/main

# 2. Създай нов клон
git checkout -b feature/my-feature
# или
git checkout -b fix/bug-description

# 3. Прави промени
# Редактирай файлове...

# 4. Добави тестове
# В tests/ директория

# 5. Тествай
pytest
pytest --cov=core --cov=cli

# 6. Форматирай код
black .
ruff check . --fix

# 7. Commit (следвай Conventional Commits)
git add .
git commit -m "feat: добави функция X"
# или
git commit -m "fix: поправи грешка Y"

# 8. Push
git push origin feature/my-feature

# 9. Отвори Pull Request в GitHub
```

#### Conventional Commits

Използваме [Conventional Commits](https://www.conventionalcommits.org/) формат:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Типове:**
- `feat`: Нова функция
- `fix`: Поправка на бъг
- `docs`: Промени в документацията
- `style`: Форматиране, без логически промени
- `refactor`: Рефакторинг без функционални промени
- `perf`: Подобрение на производителността
- `test`: Добавяне/коригиране на тестове
- `chore`: Maintenance задачи

**Примери:**
```bash
feat(vm): добави tail-call оптимизация
fix(parser): коригирай precedence на операторите
docs(readme): обнови roadmap секцията
test(compiler): добави тестове за edge cases
```

### Issues, Milestones & Projects

- Създавайте issues чрез шаблоните (Bug / Feature / Tech Debt) и задавайте **labels**, **milestone** и **Project column** (`Public Roadmap`).
- В commit съобщенията и PR описанията използвайте ключови думи за автоматична връзка:
  - `Fixes #123`, `Closes #123`, `Resolves #123` – issue се затваря при merge.
  - `Refs #123` – частичен напредък без автоматично затваряне.
- Всеки PR трябва да има секция `## Linked Issues` в описанието (пример: `Fixes #205`).
- Преди merge проверете, че Project картата е преместена в `Review`/`Done` и milestone е настроен правилно.
- За по-големи работни пакети използвайте GitHub Projects view „Public Roadmap“ с колони `Backlog → Ready → In Progress → Review → Blocked → Done`.

#### Кодови стандарти

**Python код:**
- Следвай [PEP 8](https://peps.python.org/pep-0008/)
- Използвай `black` за форматиране
- Използвай `ruff` за linting
- Type hints навсякъде (`mypy --strict`)
- Docstrings за публични функции

```python
def parse_expression(tokens: list[Token]) -> Expr:
    """
    Парсва израз от списък от токени.
    
    Args:
        tokens: Списък от Token обекти
        
    Returns:
        AST Expr нода
        
    Raises:
        ParseError: При синтактична грешка
    """
    ...
```

**ЖАР код:**
- Кирилица за идентификатори и ключови думи
- 4 spaces индентация
- Коментари на български
- Ясни имена на функции/променливи

```zhar
// Добре
функция ИзчислиСума(числа) {
    сума = 0
    за всяко число в числа {
        сума = сума + число
    }
    връщай сума
}

// Лошо
функция f(x) {
    s=0
    за y в x{s=s+y}
    връщай s
}
```

#### Тестове

Всяка нова функция трябва да има тестове:

```python
# tests/test_my_feature.py
import pytest
from core.vm import VM

def test_new_feature():
    """Тества новата функция."""
    vm = VM()
    result = vm.execute("Печат('тест')")
    assert result == "тест"

def test_edge_case():
    """Тества edge case."""
    vm = VM()
    with pytest.raises(RuntimeError):
        vm.execute("невалиден код")
```

Минимално покритие: **80%** за нов код

#### Pull Request процес

1. **Опиши промените**:
   - Какво прави PR-а?
   - Защо е необходимо?
   - Как работи?

2. **Reference issues**:
   ```markdown
   Fixes #123
   Closes #456
   ```

3. **Checklist**:
   - [ ] Тестовете минават (`pytest`)
   - [ ] Добавени нови тестове
   - [ ] Документацията е обновена
   - [ ] Код е форматиран (`black`, `ruff`)
   - [ ] Commit съобщения следват Conventional Commits

4. **Code review**:
   - Отговаряй на коментари
   - Приемай конструктивна критика
   - Бъди търпелив

### 📚 Документация

Помощ с документация е винаги добре дошла:

- Подобрения в `docs/`
- Примери в `examples/`
- Коментари и docstrings
- Tutorials и ръководства
- Преводи на английски

### 🌍 Преводи

Помощ с преводи:

- Съобщения за грешки
- CLI help текст
- Документация на английски
- Интернационализация (i18n)

## Структура на тестове

```
tests/
├── test_lexer.py         # Лексикален анализатор
├── test_parser.py        # Парсър
├── test_compiler_bc.py   # Байткод компилатор
├── test_vm.py            # Виртуална машина
├── test_semantic.py      # Семантична проверка
├── test_typecheck.py     # Типова проверка
├── test_cli.py           # CLI интерфейс
├── test_bridges.py       # FFI мостове
├── test_examples.py      # Примерни програми
└── fixtures/             # Тестови файлове
```

## Често задавани въпроси

**Q: Колко опит ми трябва за да допринеса?**  
A: Всякакъв! Има задачи за начинаещи с етикет "good first issue".

**Q: Мога ли да работя по функция от roadmap?**  
A: Да! Отвори issue да координираш с другите.

**Q: Какво да правя при конфликти в git?**  
A: Синхронизирай с upstream и направи rebase:
```bash
git fetch upstream
git rebase upstream/main
```

**Q: Как да тествам локално?**  
A: `pytest` за всички тестове или `pytest tests/test_specific.py` за конкретен файл.

**Q: Колко време отнема code review?**  
A: Обикновено 2-7 дни. Бъди търпелив!

## Поддръжка на контрибутори

- GitHub Discussions за въпроси
- Discord канал (скоро)
- Email: your.email@example.com

## Признание

Всички контрибутори се появяват в:
- GitHub Contributors страница
- CHANGELOG.md за релийз ноти
- Евентуално "Hall of Fame" секция

Благодарим за вашето време и усилия! 🚀
