# 📚 ЖАР Wiki Access Guide

## 🔗 Как да достъпите wiki документацията

### 🌐 Online достъп:

1. **📖 Основна документация в repository:**
   - [docs/wiki/ директория](docs/wiki/)  
   - [Главна wiki страница](docs/wiki/Home.md)
   - [Бърза навигация](WIKI.md)

2. **🌍 GitLab Pages (ако са активни):**
   - `https://orion.vi-lab.eu/zhar/` (GitLab Pages URL)
   - `https://orion.vi-lab.eu/zhar/wiki/` (Wiki секция)

3. **📱 Direct GitHub/GitLab интерфейс:**
   - Browse файловете директно в browser
   - Markdown се визуализира автоматично

### 🏠 Local достъп:

```bash
# Клониране на repository
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Преглед на wiki в браузър (с Jekyll)
bundle install
bundle exec jekyll serve
# Отворете http://localhost:4000

# Или просто четете markdown файловете
cd docs/wiki
ls *.md
```

### 📋 Wiki структура:

```
📂 docs/wiki/
├── 🏠 Home.md              # Welcome страница  
├── 📖 README.md            # Главна навигация
├── ⚙️ installation.md      # Инсталация  
├── 📚 language-reference.md # Езиков справочник
├── ⚡ native-backends.md    # C++/Go performance
├── 🧠 machine-learning.md  # ML framework
├── 🏗️ architecture.md      # Система архитектура  
└── ❓ faq.md               # FAQ
```

## 🚀 За contributors:

### Как да редактирате wiki:
```bash
# 1. Редактирайте markdown файловете 
vim docs/wiki/language-reference.md

# 2. Commit промените
git add docs/wiki/
git commit -m "Update wiki: [описание]" 
git push

# 3. GitLab Pages ще се обновят автоматично
```

### Wiki стандарти:
- **🇧🇬 Български примери** за кода
- **📝 Markdown format** за всички страници  
- **🔗 Cross-references** между секциите
- **💻 Работещи примери** - тестван код

---

**ЖАР Wiki е готово за ползване! 📚✨**

*Happy documenting! Щастливо документиране! 🇧🇬📖*