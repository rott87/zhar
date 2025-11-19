# 📚 Documentation Sync Policy

## 1. Single Source of Truth

- `docs/` (MkDocs) е каноничният източник.
- `README.md`, wiki и релийз бележки реферират или се генерират от съдържанието в `docs/`.
- Всички промени първо се правят в `docs/` и след това се синхронизират.

## 2. Автоматизирани синхронизации

| Артефакт | Източник | Инструмент |
|----------|----------|------------|
| README Quick Start | `docs/QUICK_START_GUIDE.md` | `python scripts/sync_quickstart.py` |
| Wiki / MkDocs site | `docs/` | `mkdocs build` + публикация (CI) |
| Release Notes (WIP) | `docs/releases/*.md` | `scripts/create_release.sh` |

### Quick Start Sync

```bash
# Редактирай docs/QUICK_START_GUIDE.md
python scripts/sync_quickstart.py
git add README.md docs/QUICK_START_GUIDE.md
```

Това заменя съдържанието между маркерите `<!-- quickstart:... -->` в README.

### Wiki / Docs

- Използваме [MkDocs](../mkdocs.yml). За локална проверка:
  ```bash
  mkdocs serve
  ```
- CI публикува HTML към GitHub Pages / docs.zhar.bg (виж `docs/README.md`).

## 3. Workflow

1. Промяна в документация → редактирай `docs/`.
2. Стартирай релевантните sync скриптове ( Quick Start, release notes, др.).
3. Добави README/wiki само като референции към `docs/` (линкове, кратки TL;DR секции).
4. При PR: включи `docs/`, README и всички auto-generated файлове, за да се вижда diff-а.

## 4. TODO / Future work

- Script за синхронизиране на changelog/Release Notes.
- Wiki automation (push към `gh-pages`).
- CI gate, който проверява, че `python scripts/sync_quickstart.py` е изпълнен (no diff).

