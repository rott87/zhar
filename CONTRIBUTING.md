# 🤝 Принос към ЖАР

Благодарим ви за интереса да допринесете към ЖАР! Този документ обяснява как да участвате.

## 📋 Съдържание

- [Код на поведение](#код-на-поведение)
- [Как да помогна?](#как-да-помогна)
- [Настройка на среда](#настройка-на-среда)
- [Работен процес](#работен-процес)
- [Стил на кода](#стил-на-кода)
- [Тестване](#тестване)
- [Документация](#документация)
- [Pull Requests](#pull-requests)

## 📜 Код на поведение

Очакваме всички участници да следват нашия [Код на поведение](CODE_OF_CONDUCT.md).

**Накратко:**
- Бъдете уважителни и приобщаващи
- Приемайте конструктивна критика
- Фокусирайте се върху това, което е най-добро за общността

## 🙋 Как да помогна?

### 🐛 Докладване на бъгове

1. Проверете дали бъгът вече е докладван в [Issues](https://github.com/zhar-lang/zhar/issues)
2. Ако не, създайте нов issue с:
   - Кратко и ясно заглавие
   - Стъпки за възпроизвеждане
   - Очаквано vs. действително поведение
   - Версия на ЖАР
   - Операционна система

### 💡 Предложения за нови функции

1. Отворете [Discussion](https://github.com/zhar-lang/zhar/discussions/new)
2. Опишете функцията и защо е полезна
3. Дайте примери за употреба
4. Изчакайте feedback от общността

### 📝 Документация

- Поправете правописни грешки
- Подобрете обясненията
- Добавете примери
- Преведете на други езици

### 💻 Код

- Погледнете issues с етикет `good first issue`
- Поправете бъгове
- Имплементирайте нови функции (след одобрение)

## 🛠️ Настройка на среда

### Изисквания

- Python 3.10+
- Rust 1.70+ (за Rust core)
- Node.js 18+ (за VS Code extension)
- Git

### Клониране и настройка

```bash
# Клониране
git clone https://github.com/zhar-lang/zhar.git
cd zhar

# Създаване на виртуална среда
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Инсталиране на зависимости
pip install -e ".[dev]"

# Настройка на pre-commit hooks
pre-commit install

# Компилиране на Rust core (опционално)
cd rust_core
cargo build --release
```

### Проверка на инсталацията

```bash
# Изпълнете тестовете
pytest

# Проверете linting
ruff check .
mypy core/

# Изпълнете ЖАР интерпретатор
python -m zhar examples/hello.zhar
```

## 🔄 Работен процес

### 1. Създайте branch

```bash
git checkout -b feature/my-feature
# или
git checkout -b fix/bug-description
```

**Конвенции за имена:**
- `feature/` - нови функции
- `fix/` - поправки на бъгове
- `docs/` - документация
- `refactor/` - преструктуриране
- `test/` - тестове

### 2. Направете промени

- Пишете чист, четим код
- Следвайте стила на проекта
- Добавете тестове за нов код
- Обновете документацията

### 3. Commit-нете

**Формат на commit съобщения:**

```
<тип>(<обхват>): <описание>

[опционално тяло]

[опционален footer]
```

**Типове:**
- `feat` - нова функция
- `fix` - поправка на бъг
- `docs` - документация
- `style` - форматиране
- `refactor` - преструктуриране
- `test` - тестове
- `chore` - поддръжка

**Примери:**

```
feat(parser): добавена поддръжка за ламбда изрази

fix(lexer): коригиран Unicode идентификатор parsing
Closes #123

docs(readme): обновени инструкции за инсталация
```

### 4. Push и PR

```bash
git push origin feature/my-feature
```

След това отворете Pull Request в GitHub.

## 📐 Стил на кода

### Python

- Следвайте PEP 8
- Използвайте type hints
- Максимална дължина на ред: 100 символа
- Docstrings за публични функции

```python
def parse_expression(tokens: list[Token], pos: int = 0) -> tuple[Expression, int]:
    """Парсва израз от списък с токени.
    
    Args:
        tokens: Списък с токени
        pos: Начална позиция
        
    Returns:
        Tuple от (израз, нова позиция)
        
    Raises:
        ParseError: При невалиден синтаксис
    """
    ...
```

### Rust

- Следвайте Rust API Guidelines
- `cargo fmt` преди commit
- `cargo clippy` без warnings

```rust
/// Парсва ЖАР изходен код.
///
/// # Arguments
///
/// * `source` - Изходният код като UTF-8 низ
///
/// # Returns
///
/// Резултат с AST или грешка
pub fn parse(source: &str) -> Result<Ast, ParseError> {
    ...
}
```

### ЖАР код (примери)

```zhar
# Използвайте български ключови думи
функция изчисли_площ(ширина, височина)
    връщай ширина * височина
край

# Смислени имена на променливи
нека общ_брой = 0
нека име_на_потребител = "Иван"

# Коментари на български
# Тази функция изчислява факториел
```

## 🧪 Тестване

### Изпълнение на тестове

```bash
# Всички тестове
pytest

# Конкретен файл
pytest tests/test_parser.py

# С coverage
pytest --cov=core --cov-report=html
```

### Писане на тестове

```python
import pytest
from core.parser import Parser

class TestParser:
    def test_parse_function(self):
        """Тества парсване на функция."""
        source = """
        функция тест()
            връщай 42
        край
        """
        parser = Parser(source)
        ast = parser.parse()
        
        assert len(ast.statements) == 1
        assert ast.statements[0].type == "function"
    
    @pytest.mark.parametrize("input,expected", [
        ("1 + 2", 3),
        ("10 - 5", 5),
        ("3 * 4", 12),
    ])
    def test_arithmetic(self, input, expected):
        """Тества аритметични операции."""
        result = evaluate(input)
        assert result == expected
```

## 📚 Документация

### Docstrings

Използвайте Google стил:

```python
def function(arg1: str, arg2: int = 0) -> bool:
    """Кратко описание.
    
    По-дълго описание, ако е нужно.
    
    Args:
        arg1: Описание на arg1
        arg2: Описание на arg2. Default: 0
        
    Returns:
        Описание на връщаната стойност
        
    Raises:
        ValueError: Описание кога се хвърля
        
    Example:
        >>> function("test", 5)
        True
    """
```

### README и guides

- Markdown формат
- Кратки, ясни изречения
- Много примери
- Актуални screenshots/demos

## 📬 Pull Requests

### Checklist преди PR

- [ ] Кодът компилира/работи
- [ ] Тестовете минават
- [ ] Linting минава
- [ ] Документацията е обновена
- [ ] Commit съобщенията са правилни
- [ ] Branch е rebase-нат върху main

### PR Template

```markdown
## Описание

Кратко описание на промените.

## Тип на промяната

- [ ] Нова функция
- [ ] Поправка на бъг
- [ ] Документация
- [ ] Преструктуриране

## Как е тествано?

Опишете как сте тествали промените.

## Checklist

- [ ] Тестовете минават
- [ ] Документацията е обновена
- [ ] Следвам стила на проекта
```

### Review процес

1. Автоматични проверки (CI)
2. Code review от maintainer
3. Адресиране на коментари
4. Одобрение и merge

## ❓ Въпроси?

- 💬 Discord: #contributing
- 📧 Email: contribute@zhar-lang.org
- 📚 Docs: docs.zhar-lang.org/contributing

---

**Благодарим за приноса!** 🔥

