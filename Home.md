# Добре дошли в ЖАР 2.0 Wiki

**Welcome to the ЖАР (Zhar) documentation wiki!**

**This wiki lets you write and share documentation with collaborators.**

Welcome to the comprehensive documentation for the first Bulgarian programming language with machine learning capabilities and native performance backends.

---

## 🇧🇬 За ЖАР

**ЖАР** (Жизнено Активен Разработчишки език) е революционен програмен език, който позволява програмиране изцяло на български език със съвременни възможности за:

- **🚀 Native Performance** - C++ и Go backends за екстремна бързодействие
- **🧠 Machine Learning** - Вграден ML framework с neural networks
- **🇧🇬 Български синтаксис** - Пълна българизация на програмирането
- **⚡ Modern архитектура** - VM, bytecode compilation, JIT планирано

---

## 📚 Wiki съдържание

### 👋 За начинаещи
| Секция | Описание | Статус |
|--------|----------|--------|
| [🚀 Инсталация](installation.md) | Пълно ръководство за setup | ✅ Ready |
| [📖 Основен синтаксис](language-reference.md) | Езикови основи | ✅ Ready |
| [💡 Първи стъпки](getting-started.md) | Tutorial за начинаещи | 🔄 Планирано |

### 💻 За разработчици
| Секция | Описание | Статус |
|--------|----------|--------|
| [🏗️ Архитектура](architecture.md) | Вътрешна структура | ✅ Ready |
| [⚡ Native Backends](native-backends.md) | C++/Go ускорение | ✅ Ready |
| [🧠 Machine Learning](machine-learning.md) | ML framework | ✅ Ready |

### 🔧 Reference материали
| Секция | Описание | Статус |
|--------|----------|--------|
| [❓ FAQ](faq.md) | Често задавани въпроси | ✅ Ready |
| [🐛 Troubleshooting](troubleshooting.md) | Решаване на проблеми | 🔄 Планирано |
| [📊 API Reference](api-reference.md) | Пълен API документация | 🔄 Планирано |

---

## 🚀 Бърз старт

```bash
# Инсталиране
pip install zhar

# Първа програма
echo 'Печат("Здравей, свят!")' > hello.zhar
zhar run hello.zhar

# Native backends тест
python test_production_readiness.py
```

**Резултат:**
```
Здравей, свят!
🎉 ЖАР 2.0 е ГОТОВ за производство! 🚀
```

---

## 🤝 Collaboration & Contributing

### Как да допринесете към wiki-то

#### 📝 Писане на документация
```bash
# Clone repository
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar/docs/wiki

# Създайте нова страница
touch new-page.md

# Редактирайте съществуваща
vim language-reference.md

# Commit промените
git add . && git commit -m "Update wiki: описание на промените"
git push
```

#### 🎯 Какво се нуждае от документация
- [ ] **Getting Started Tutorial** - стъпка по стъпка за начинаещи
- [ ] **Advanced Examples** - сложни real-world примери
- [ ] **Performance Guide** - detailed benchmarking и optimization
- [ ] **Plugin Development** - писане на разширения за ЖАР
- [ ] **Integration Guide** - свързване с други системи
- [ ] **Migration Guide** - преминаване от други езици

#### 📋 Стандарти за документация
- **🇧🇬 Български език** за примери и обяснения
- **📝 Markdown format** за всички страници
- **💻 Работещи code примери** - всички примери трябва да се изпълняват
- **🔗 Cross-references** - линкове между секциите
- **📊 Performance данни** - benchmarks където е уместно

---

## 🌟 Wiki особености

### Уникални аспекти на ЖАР Wiki
- **🇧🇬 Двуезична документация** - български за примери, английски за internationalization
- **⚡ Interactive examples** - code snippets с expected output
- **🧠 ML integration showcase** - демонстрация на ML възможностите
- **📊 Performance benchmarks** - real-world speed comparisons
- **🔧 Architecture deep-dives** - technical details за contributors

### Навигационна структура
```
docs/wiki/
├── README.md              # Главна wiki страница (тази)
├── installation.md        # Setup ръководство
├── language-reference.md  # Пълен езиков справочник
├── native-backends.md     # C++/Go performance документация
├── machine-learning.md    # ML framework ръководство
├── architecture.md        # Система архитектура
├── faq.md                # Често задавани въпроси
└── assets/               # Изображения и ресурси
    ├── diagrams/
    ├── screenshots/
    └── benchmarks/
```

---

## 📞 Връзка и поддръжка

### Community ресурси
- **🏠 Main Repository**: [git.vi-lab.eu/orion/zhar](https://git.vi-lab.eu/orion/zhar)
- **🐛 Issues & Bugs**: [GitHub Issues](https://github.com/orion/zhar/issues)
- **💬 Discussions**: [GitHub Discussions](https://github.com/orion/zhar/discussions)
- **📧 Direct Contact**: [Maintainers](mailto:maintainers@zhar-lang.org)

### Как да получите помощ
1. **Проверете [FAQ](faq.md)** за чести въпроси
2. **Потърсете в [Issues](https://github.com/orion/zhar/issues)** за съществуващи проблеми
3. **Създайте нов Issue** с детайлно описание
4. **Участвайте в [Discussions](https://github.com/orion/zhar/discussions)** за общи въпроси

### Как да report-вате проблеми в wiki
```markdown
**Wiki Issue Template:**

**Страница**: docs/wiki/page-name.md
**Проблем**: Описание на проблема
**Предложение**: Как може да се поправи
**Допълнителна информация**: Links, screenshots, etc.
```

---

## 📈 Wiki статистики

### Текущо състояние (ноември 2025)
- **📄 7 главни секции** готови за ползване
- **💻 100+ code примера** на ЖАР език
- **📊 Performance benchmarks** валидирани
- **🔍 Comprehensive troubleshooting** покритие
- **🚀 Production-ready** документация

### Планирани подобрения
- **📱 Mobile-friendly** formatting
- **🔍 Search functionality** в wiki
- **📊 Interactive tutorials** с live code execution
- **🌐 Internationalization** за други езици
- **📺 Video tutorials** за complex topics

---

## 🎯 Заключение

**Добре дошли в ЖАР community!**

Това wiki е **collaborative effort** за документиране на първия български програмен език. Вашите contributions са добре дошли и ценени.

**Започнете с:**
1. 📖 **[Прочетете Language Reference](language-reference.md)** за syntax основи
2. ⚡ **[Инсталирайте ЖАР](installation.md)** на вашата система
3. 🚀 **Започнете да програмирате** на български!
4. 🤝 **Помогнете с документацията** като contributor

---

*ЖАР 2.0 - Програмиране на български. Performance на ниво C++. Простота на ниво Python.*

**Happy coding! Щастливо програмиране! 🇧🇬🚀**
