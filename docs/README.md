# ЖАР Documentation

Документация на езика ЖАР и стандартната библиотека.

## Структура

- `stdlib/bg/` - Българска документация на стандартната библиотека
- `stdlib/en/` - English documentation of the standard library
- `stdlib/metadata.json` - Метаданни за програмно използване

## Генериране на документация

Документацията се генерира автоматично с `tools/stdlib_doc_generator.py`:

```bash
python tools/stdlib_doc_generator.py --root . --json
```

## Публикуване на документация

### С MkDocs (препоръчително)

1. Инсталирайте зависимостите:
```bash
pip install mkdocs-material mkdocs-minify-plugin mkdocs-git-revision-date-localized-plugin
```

2. Генерирайте статичен сайт:
```bash
mkdocs build
```

3. Публикувайте на GitHub Pages:
```bash
mkdocs gh-deploy
```

### С GitHub Actions

Документацията се публикува автоматично при промени в `std/**/*.zhar` чрез GitHub Actions workflow (`.github/workflows/docs.yml`).

## Конфигурация

Конфигурацията за MkDocs е в `mkdocs.yml`.

## Локално развитие

За да прегледате документацията локално:

```bash
mkdocs serve
```

След това отворете http://localhost:8000 в браузъра.
