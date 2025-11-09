# Автоматична документация в ЖАР 2.1.0

Системата за автоматично генериране на документация осигурява синхронизация между README ↔ docs ↔ wiki с автоматично генерирани таблици и "What's New" секции.

## 🛠️ Възможности

### Автоматично генерирани секции:
- **📊 Статистики**: Кодова база, Git информация, резултати от тестове
- **🆕 What's New**: Последни commits и ключови подобрения
- **🔧 Features Table**: Таблица с функционалности и техния статус
- **📦 Installation**: Актуализирани инсталационни инструкции

### Синхронизирани файлове:
- `README.md` - Основна документация с auto-generated секции
- `docs/wiki/Home.md` - Wiki начална страница
- `docs/wiki/` - Други wiki страници (разширяемо)

## 📋 Използване

### Основни команди:

```bash
# Пълна синхронизация (препоръчва се)
python tools/doc_generator.py --full
# или с make
make docs

# Автоматично обновяване (бързо)  
python scripts/update_docs.py
# или с make
make docs-auto

# Само статистики
python tools/doc_generator.py --stats
# или с make
make docs-stats

# Частични обновявания
make docs-readme    # само README.md
make docs-wiki      # само Wiki страници
```

### Git интеграция:

```bash
# Инсталиране на pre-commit hook
cp scripts/pre-commit-hook .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit

# Ръчно стартиране
.git/hooks/pre-commit
```

## 🎯 Маркери в README.md

Автоматичните секции са ограничени с HTML коментари:

```markdown
<!-- FEATURES_TABLE_START -->
Автоматично генерирана таблица с функционалности
<!-- FEATURES_TABLE_END -->

<!-- STATISTICS_START -->
Автоматично генерирани статистики
<!-- STATISTICS_END -->

<!-- WHATS_NEW_START -->
Автоматично генерирана "What's New" секция
<!-- WHATS_NEW_END -->

<!-- INSTALLATION_START -->
Автоматично генерирани инсталационни инструкции
<!-- INSTALLATION_END -->
```

## 🔧 Конфигурация

### DocGenerator класа:

```python
from tools.doc_generator import DocGenerator

# Базова употреба
generator = DocGenerator()
generator.run_full_sync()

# Настройки
generator = DocGenerator(root_path="/custom/path")
version = generator._get_version()  # Автоматично от pyproject.toml или CLI
```

### Настройка на Git информация:

Системата автоматично извлича:
- Последен commit hash и съобщение
- Брой commits в проекта  
- Активен branch
- Дата на последен commit

### Настройка на статистики:

Автоматично сканиране на:
- `.zhar` файлове (ЖАР код)
- `.py` файлове (Python код)
- Тест файлове (`test_*.py`)
- Примери (`examples/`)
- Документация (`*.md` в `docs/`)

## 📈 CI/CD интеграция

### GitHub Actions пример:

```yaml
name: Update Documentation
on: 
  push:
    branches: [main]

jobs:
  docs:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Setup Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Update docs
      run: |
        python scripts/update_docs.py
        git config --local user.email "action@github.com"
        git config --local user.name "GitHub Action"
        git add README.md docs/wiki/
        git diff --staged --quiet || git commit -m "docs: auto-update documentation"
        git push
```

### GitLab CI пример:

```yaml
update_docs:
  stage: build
  script:
    - python scripts/update_docs.py
    - git config --local user.email "gitlab-ci@gitlab.com"
    - git config --local user.name "GitLab CI"
    - git add README.md docs/wiki/
    - git diff --staged --quiet || git commit -m "docs: auto-update documentation"
    - git push origin main
  only:
    - main
```

## 🚀 Разширяване

### Добавяне на нови секции:

1. Създайте нов метод в `DocGenerator`:

```python
def generate_my_section(self) -> str:
    return "## Моята секция\n\nСъдържание..."
```

2. Добавете секцията в `sync_readme_with_generated_content()`:

```python
markers["MY_SECTION"] = (
    self.generate_my_section(), 
    "<!-- MY_SECTION_START -->", 
    "<!-- MY_SECTION_END -->"
)
```

3. Добавете маркерите в README.md:

```markdown
<!-- MY_SECTION_START -->
<!-- MY_SECTION_END -->
```

### Добавяне на нови Wiki страници:

Разширете `sync_wiki_pages()` метода за генериране на допълнителни страници.

## 🧪 Тестване

```bash
# Тест на основната функционалност
python tools/doc_generator.py --stats

# Тест на автоматизацията
python scripts/update_docs.py

# Проверка на генерираните секции
grep -A 10 -B 2 "FEATURES_TABLE_START" README.md
grep -A 10 -B 2 "STATISTICS_START" README.md
```

## 📝 Забележки

- Системата е идемпотентна - многократно изпълнение дава същия резултат
- Git информацията се извлича в реално време при всяко изпълнение
- Статистиките се пресмятат динамично от файловата система
- Маркерите в README.md са задължителни за работа на системата

## 💡 Полезни съвети

1. **Преди commits**: Винаги изпълнявайте `make docs-auto`
2. **При нови features**: Актуализирайте features таблицата в `generate_features_table()`
3. **При version bump**: Системата автоматично ще прибави новия номер от pyproject.toml
4. **За production**: Използвайте git hooks за автоматично обновяване

## 🔗 Свързани файлове

- `tools/doc_generator.py` - Главният клас за генериране
- `scripts/update_docs.py` - Автоматизационен скрипт
- `scripts/pre-commit-hook` - Git hook за автоматизация
- `Makefile` - Make команди за лесна употреба
- `README.md` - Основен файл с маркери
- `docs/wiki/Home.md` - Wiki начална страница