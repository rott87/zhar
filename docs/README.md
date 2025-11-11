# 📚 ЖАР Документация
### Пълно ръководство за ЖАР 2.0

<p align="center">
  <img src="https://img.shields.io/badge/Документация-v2.0-4CAF50?style=for-the-badge&logo=book&logoColor=white" alt="Documentation"/>
  <img src="https://img.shields.io/badge/Състояние-Актуална-success?style=for-the-badge&logo=check&logoColor=white" alt="Current"/>
</p>

---

## 🗂️ Структура на документацията

### 📖 **Основни документи**

| Документ | Описание | Аудитория |
|----------|----------|-----------|
| **[README.md](../README.md)** | Главно описание на проекта | Всички |
| **[QUICKSTART.md](../QUICKSTART.md)** | Бърз старт и инсталация | Начинаещи |
| **[CHANGELOG.md](../CHANGELOG.md)** | История на промените | Разработчици |
| **[CONTRIBUTING.md](../CONTRIBUTING.md)** | Принос към проекта | Контрибутори |

### 📚 **API Референция**

| Документ | Описание |
|----------|----------|
| **[api/README.md](api/README.md)** | Консолидирана API референция |
| **[api/builtins.md](api/builtins.md)** | Вградени функции и константи |
| **[api/core.md](api/core.md)** | Базови типове и функции |

### 📖 **Книга на ЖАР**

| Документ | Описание |
|----------|----------|
| **[book/README.md](book/README.md)** | Пълно ръководство - tutorials и recipes |
| **[book/tutorials/](book/tutorials/)** | Учебни материали от начинаещи до експерти |
| **[book/recipes/](book/recipes/)** | Готови решения за конкретни задачи |

### 🎓 **Tutorial и обучение**

| Файл | Съдържание | Време |
|------|------------|-------|
| **[tutorials/ПЪРВИ_СТЪПКИ.md](tutorials/ПЪРВИ_СТЪПКИ.md)** | Пълен tutorial за начинаещи | 15 мин |
| **[book/tutorials/01_първи_стъпки.md](book/tutorials/01_първи_стъпки.md)** | Първи стъпки (от Книгата) | 15 мин |
| **[../examples/tutorial/](../examples/tutorial/)** | Интерактивни примери | Практика |
| **[../web/](../web/)** | Уеб интерпретатор | Онлайн |

### 🛠️ **Разработка и архитектура**

| Документ | Тема |
|----------|------|
| **[development/CPP_STABILIZATION_REPORT.md](development/CPP_STABILIZATION_REPORT.md)** | C++ backend стабилизация |
| **[development/NATIVE_BACKENDS_SUCCESS.md](development/NATIVE_BACKENDS_SUCCESS.md)** | Native backends успех |
| **[../core/native/cpp/README.md](../core/native/cpp/README.md)** | C++ API документация |

### 🌐 **Уеб и deployment**

| Компонент | Описание |
|-----------|----------|
| **[../web/README.md](../web/README.md)** | Уеб интерпретатор документация |
| **[../web/DEMO.md](../web/DEMO.md)** | Demo и тестване |
| **[DEPLOYMENT.md](../DEPLOYMENT.md)** | Production deployment |

---

## 🚀 Бързи връзки

### 👶 **Ако сте нови:**
1. **[Прочетете README](../README.md)** - общ преглед
2. **[Следвайте QUICKSTART](../QUICKSTART.md)** - инсталация
3. **[Започнете Книгата на ЖАР](book/README.md)** - пълно ръководство
4. **[Първи стъпки tutorial](book/tutorials/01_първи_стъпки.md)** - стъпка по стъпка
5. **[Пробвайте онлайн](../web/)** - без инсталация

### 👨‍💻 **Ако сте разработчик:**
1. **[API референция](api/README.md)** - пълна API документация
2. **[Contributing guide](../CONTRIBUTING.md)** - как да помогнете
3. **[C++ документация](../core/native/cpp/README.md)** - native backend
4. **[Архитектурни отчети](development/)** - техническа дълбочина
5. **[Tests и examples](../examples/)** - примерен код

### 🌐 **Ако искате да хоствате:**
1. **[Web interpreter](../web/README.md)** - уеб версия
2. **[Deployment guide](../DEPLOYMENT.md)** - production setup
3. **[Docker files](../web/Dockerfile)** - containerization

---

## 📋 Състояние на документацията

### ✅ **Готови документи:**
- [x] **README.md** - Главно описание (актуализиран за v2.2.3)
- [x] **API референция** - Консолидирана API документация
- [x] **Книга на ЖАР** - Tutorials и recipes
- [x] **ПЪРВИ_СТЪПКИ.md** - Tutorial за начинаещи (завършен)
- [x] **Web интерпретатор** - Пълна документация
- [x] **C++ backend** - API ръководство
- [x] **Examples** - Интерактивни примери

### 🚧 **В процес:**
- [ ] **Пълна API референция** - Всички std модули
- [ ] **Допълнителни tutorials** - Напреднали теми
- [ ] **Повече recipes** - Специализирани рецепти

### 📅 **Планирани:**
- [ ] **Video Tutorials** - Визуално обучение
- [ ] **Interactive Docs** - Интерактивна документация
- [ ] **Localization** - Английски преводи

---

## 🤝 Принос към документацията

### Помогнете в подобряването:

1. **📝 Пишете съдържание:**
   - Нови tutorials и ръководства
   - API документация и примери
   - FAQ и troubleshooting

2. **🔍 Намерете грешки:**
   - Технически неточности
   - Правописни грешки
   - Остарели връзки

3. **🎨 Подобрете дизайна:**
   - Markdown форматиране
   - Диаграми и схеми
   - Навигация и структура

### Workflow за редактиране:
```bash
# 1. Fork и clone
git clone https://git.vi-lab.eu/your-username/zhar.git

# 2. Редактиране на документ
vim docs/tutorials/new-tutorial.md

# 3. Commit и push
git add docs/
git commit -m "docs: добави нов tutorial"
git push origin feature/new-docs

# 4. Създайте pull request
```

---

<div align="center">

## 🎯 Навигация

**Започнете оттук:**

[![Прочети README](https://img.shields.io/badge/📖_Прочети-README-blue?style=for-the-badge)](../README.md)
[![Започни Tutorial](https://img.shields.io/badge/🎓_Започни-Tutorial-green?style=for-the-badge)](tutorials/ПЪРВИ_СТЪПКИ.md)
[![Пробвай Online](https://img.shields.io/badge/🌐_Пробвай-Online-purple?style=for-the-badge)](../web/)

---

**🇧🇬 Документацията на ЖАР - вашият пътеводител към програмирането на български! 🇧🇬**

</div>
