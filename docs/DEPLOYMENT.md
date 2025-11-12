# Деплой на документацията

> 💡 **Бърз старт**: Вижте [QUICKSTART.md](QUICKSTART.md) за бърза инструкция за активиране.

## GitHub Pages

Документацията се публикува автоматично на GitHub Pages чрез GitHub Actions workflow.

### Активация на GitHub Pages

1. Отидете в repository settings
2. Намерете "Pages" секцията
3. Изберете "GitHub Actions" като source
4. Запазете настройките

### Настройка на CNAME

За да използвате custom domain (docs.zhar.bg):

1. ✅ CNAME файлът е създаден в `docs/CNAME` с съдържание:
```
docs.zhar.bg
```

2. Настройте DNS запис:
   - Тип: CNAME
   - Име: docs
   - Стойност: username.github.io (или вашето GitHub Pages URL)
   - TTL: 3600 (или по подразбиране)

3. След като GitHub Pages активира сайта, CNAME файлът ще бъде автоматично деплоен

### Локално тестване

```bash
# Инсталирайте зависимостите
pip install mkdocs-material mkdocs-minify-plugin mkdocs-git-revision-date-localized-plugin

# Стартирайте локалния сървър
mkdocs serve

# Отворете http://localhost:8000 в браузъра
```

### Генериране на статичен сайт

```bash
# Генерирайте статичния сайт
mkdocs build

# Сайтът ще бъде в директорията `site/`
```

## Алтернативни хостове

### Netlify

1. Свържете repository с Netlify
2. Настройте build command: `mkdocs build`
3. Настройте publish directory: `site`
4. Деploy!

### Vercel

1. Свържете repository с Vercel
2. Настройте build command: `mkdocs build`
3. Настройте output directory: `site`
4. Деploy!

### Self-hosted

1. Генерирайте статичния сайт: `mkdocs build`
2. Копирайте `site/` директорията на вашия сървър
3. Настройте web сървър (nginx, Apache, etc.) да обслужва `site/` директорията

## Автоматично генериране

Документацията се генерира автоматично при:
- Промени в `std/**/*.zhar` файлове
- Промени в `tools/stdlib_doc_generator.py`
- Промени в `.github/workflows/docs.yml`
- Ежедневно в 2:00 AM (schedule)

## Ръчно генериране

```bash
# Генерирайте документация
python tools/stdlib_doc_generator.py --root . --json

# Генерирайте сайт
mkdocs build

# Публикувайте (ако използвате GitHub Pages)
mkdocs gh-deploy
```

