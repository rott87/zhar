# Управление на версиите

## Единен източник на версията

**Canonical Source:** `pyproject.toml` → `[project]` → `version`

Всички останали файлове се синхронизират автоматично от този източник.

## Автоматична синхронизация

Използвайте скрипта `scripts/sync_all_versions.py` за синхронизация на версиите:

```bash
python3 scripts/sync_all_versions.py
```

### Какво прави скриптът:

1. **Чете версията** от `pyproject.toml` (canonical source)
2. **Извлича датата** от последния git commit
3. **Обновява следните файлове:**
   - `README.md` - badges и версия в секциите
   - `DEVELOPMENT_STATUS.md` - версия и дата (commit date)
   - `CHANGELOG.md` - проверка на версията (не променя автоматично)

### Използване:

```bash
# Синхронизира всички версии
python3 scripts/sync_all_versions.py

# Или с права за изпълнение
./scripts/sync_all_versions.py
```

### Преди да направите release:

1. Обновете версията в `pyproject.toml`
2. Изпълнете `python3 scripts/sync_all_versions.py`
3. Проверете че всички файлове са синхронизирани
4. Направете commit на промените

## Ръчна синхронизация

Ако трябва да обновявате версията ръчно, не забравяйте да обновявате:

- ✅ `pyproject.toml` - **canonical source**
- ✅ `README.md` - badge и секции
- ✅ `DEVELOPMENT_STATUS.md` - версия и дата
- ✅ `CHANGELOG.md` - нова версия секция (ръчно)

## Проверка на синхронизацията

За да проверите дали всички версии са синхронизирани:

```bash
# Проверка на версията в pyproject.toml
python3 -c "import tomli; f=open('pyproject.toml','rb'); d=tomli.load(f); print('Version:', d['project']['version'])"

# Проверка на версията в README.md
grep -E "version.*3\.[0-9]+\.[0-9]+" README.md | head -1

# Проверка на версията в DEVELOPMENT_STATUS.md
grep -E "Версия.*3\.[0-9]+\.[0-9]+" DEVELOPMENT_STATUS.md
```

## Дата в DEVELOPMENT_STATUS.md

Датата в `DEVELOPMENT_STATUS.md` се обновява автоматично от последния git commit:

- **Дата:** YYYY-MM-DD (от последния commit)
- **Последно обновен:** YYYY-MM-DD (commit date)

Ако искате да използвате текущата дата вместо commit date, редактирайте скрипта.

