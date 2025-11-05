# ЖАР 2.0 - Deployment Guide

## PyPI Deployment

За да активираш автоматично deployment към PyPI при release:

### 1. Генериране на API Token

1. Отиди на [pypi.org](https://pypi.org) и влез в профила си
2. Отиди на Account Settings → API tokens
3. Кликни "Add API token"
4. Име: `zhar-deployment`  
5. Scope: `Entire account` или конкретен проект
6. Копирай токена (само веднъж ще го видиш!)

### 2. Конфигуриране в GitHub

1. Отиди в GitHub репото: Settings → Secrets and variables → Actions
2. Кликни "New repository secret"
3. Name: `PYPI_API_TOKEN`
4. Value: `pypi-...` (твоят токен)
5. Запази

### 3. Създаване на Release

```bash
# Тагване на версия
git tag v2.0.0
git push origin v2.0.0

# Или създай release през GitHub UI
# https://github.com/your-repo/releases/new
```

### 4. Manual Deployment (ако GitHub Actions не работи)

```bash
# Инсталиране на build tools
pip install build twine

# Build
python -m build

# Test deployment (препоръчително)
twine upload --repository testpypi dist/*

# Production deployment  
twine upload dist/*
```

## Локално тестване

```bash
# Инсталиране в dev режим
pip install -e .[dev]

# Пускане на тестове
pytest

# Build проверка
python -m build
twine check dist/*
```

## Версиониране

ЖАР използва semantic versioning:
- `Major.Minor.Patch` (напр. 2.0.0)
- Bump-ни версията в `pyproject.toml` преди release
- Тагвай с `v` prefix (напр. `v2.0.0`)

## Status

- ✅ GitHub Actions CI configured
- ⚠️ PyPI deployment зависи от PYPI_API_TOKEN secret
- ✅ Manual deployment работи с twine