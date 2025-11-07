# 🌐 ЖАР Web Interpreter
### Пробвайте ЖАР код директно в браузъра

<p align="center">
  <img src="https://img.shields.io/badge/Web-Interpreter-4CAF50?style=for-the-badge&logo=globe&logoColor=white" alt="Web Interpreter"/>
  <img src="https://img.shields.io/badge/Flask-Backend-FF5722?style=for-the-badge&logo=flask&logoColor=white" alt="Flask"/>
  <img src="https://img.shields.io/badge/Real_time-Execution-2196F3?style=for-the-badge&logo=lightning&logoColor=white" alt="Real-time"/>
</p>

---

## 🎯 Какво е това?

**ЖАР Web Interpreter** е интерактивна уеб платформа, която позволява:
- ✅ **Писане на ЖАР код** директно в браузъра
- ✅ **Изпълнение в реално време** без инсталация
- ✅ **Готови примери** за бързо започване  
- ✅ **Responsive дизайн** за всички устройства
- ✅ **Syntax highlighting** с CodeMirror

**Перфектен за:**
- 📚 Обучение на начинаещи
- 🧪 Експериментиране с кода
- 📱 Програмиране на мобилни устройства
- 🌐 Демонстрация на ЖАР възможностите

---

## 🚀 Бърз старт

### 1. Инсталация на зависимостите

```bash
# От /zhar/web/ директорията
pip install -r requirements.txt
```

### 2. Стартиране на сървъра

```bash
# Стартиране на Flask развоен сървър
python server.py
```

### 3. Отваряне в браузъра

Отворете: **http://localhost:5000**

**Готово! Можете да започнете програмиране на ЖАР в браузъра!** 🎉

---

## 📱 Интерфейс

### 🎨 Дизайн особености

- **Modern UI/UX** - Gradient фон с glassmorphism ефект
- **Split-screen layout** - Код редактор вляво, резултат вдясно  
- **Responsive дизайн** - Работи на всички екрани
- **Dark theme editor** - Monokai тема за комфортно кодене
- **Real-time feedback** - Моментален резултат при изпълнение

### ⌨️ Keyboard shortcuts

- **Ctrl+Enter** (или Cmd+Enter) - Изпълнение на кода
- **Стандартни CodeMirror shortcuts** за редактиране

### 📋 Готови примери

| Пример | Описание |
|--------|----------|
| **👋 Hello World** | Основни поздрави и променливи |
| **🧮 Математика** | Математически операции |
| **⚖️ Условия** | Условни конструкции |
| **🔧 Функции** | Дефиниране на функции |
| **📋 Списъци** | Работа със списъци |

---

## 🏗️ Архитектура

### Frontend (HTML/CSS/JS)
```
web/index.html
├── 🎨 Modern CSS с gradients & glassmorphism
├── 📝 CodeMirror editor с ЖАР syntax
├── 📱 Responsive grid layout
├── 🎮 Interactive controls & buttons
└── 🔄 Real-time API communication
```

### Backend (Python/Flask)
```
web/server.py
├── 🌐 Flask web server
├── 📡 REST API endpoints (/api/*)
├── 🔧 ЖАР integration (parser + VM)
├── 📤 Output capture & formatting
└── ❌ Error handling & debugging
```

### API Endpoints

| Endpoint | Метод | Описание |
|----------|-------|----------|
| `/` | GET | Main web interface |
| `/api/execute` | POST | Изпълнение на код |
| `/api/examples` | GET | Списък примери |
| `/api/status` | GET | Статус на сървъра |

---

## 🔧 Разработка

### Локална разработка

```bash
# 1. Клониране и setup
git clone <repo>
cd zhar/web

# 2. Virtual environment (препоръчително)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. Инсталация
pip install -r requirements.txt

# 4. Стартиране в debug режим
python server.py
```

### Production deployment

```bash
# Gunicorn production сървър
gunicorn --bind 0.0.0.0:8000 server:app

# Или с Docker
docker build -t zhar-web .
docker run -p 8000:8000 zhar-web
```

### Структура на файловете

```
web/
├── index.html          # Главен уеб интерфейс
├── server.py           # Flask backend сървър  
├── requirements.txt    # Python зависимости
├── README.md          # Тази документация
└── static/            # Static assets (ако има)
    ├── css/
    ├── js/
    └── images/
```

---

## 🎮 Как да се използва

### 1. Писане на код
- Отворете уеб интерфейса
- Започнете да пишете ЖАР код в левия панел
- Използвайте syntax highlighting за по-лесно четене

### 2. Готови примери
- Натиснете на бутон с пример (Hello World, Математика, etc.)
- Кодът ще се зареди автоматично в редактора
- Модифицирайте според желанието

### 3. Изпълнение
- Натиснете **▶️ Изпълни** или **Ctrl+Enter**
- Резултатът ще се покаже веднага в десния панел
- При грешки ще видите детайлно описание

### 4. Експериментиране
- Пробвайте различни комбинации
- Комбинирайте примерите
- Създавайте собствени варианти

---

## ❓ Чести въпроси

### **Q: Работи ли offline?**
A: Частично - frontend има fallback симулация, но за пълна функционалност е нужен сървъра.

### **Q: Поддържа ли всички ЖАР функции?**  
A: Да, използва същия parser и VM като desktop версията.

### **Q: Мога ли да запазвам файлове?**
A: Засега не, но можете да копирате кода. Планираме local storage функция.

### **Q: Безопасно ли е изпълнението?**
A: Кодът се изпълнява в изолирана Python среда. За production препоръчваме sandboxing.

### **Q: Мога ли да го хоствам сам?**
A: Да! Следвайте инструкциите за production deployment.

---

## 🔮 Бъдещи функции

### Планирани разширения:
- [ ] **💾 Local storage** за запазване на код
- [ ] **📁 File management** система  
- [ ] **🤝 Споделяне** на код с URL links
- [ ] **🎨 Themes** за редактора
- [ ] **📊 Performance metrics** и профилиране
- [ ] **🔗 GitHub integration** за import/export
- [ ] **💬 Live collaboration** между потребители
- [ ] **📱 PWA support** за offline работа

### Технически подобрения:
- [ ] **🐳 Docker containerization**
- [ ] **🔒 Security sandboxing**
- [ ] **⚡ WebAssembly** backend
- [ ] **🚀 CDN deployment**

---

## 🤝 Принос

Помогнете в развитието на Web Interpreter-а!

### Идеи за принос:
- **🎨 UI/UX подобрения** - По-красив дизайн
- **🔧 Нови функции** - Допълнителни възможности
- **🐛 Bug fixes** - Отстраняване на проблеми
- **📖 Документация** - Подобряване на ръководството
- **🧪 Тестове** - Автоматизирано тестване

### Workflow:
1. Fork на репозиторията
2. Нов клон за функцията
3. Развитие и тестване
4. Pull request с описание

---

## 📞 Поддръжка

**Ако срещнете проблеми:**

1. **🔍 Проверете конзолата** на браузъра за грешки
2. **🔄 Рестартирайте сървъра** при Python грешки  
3. **📖 Прочетете документацията** за подробности
4. **💬 Създайте issue** в GitHub репозиторията

**Logs & Debug:**
```bash
# Flask debug logs
export FLASK_DEBUG=1
python server.py

# Browser console (F12)
# Network tab за API заявки
```

---

<div align="center">

## 🎉 Готов за програмиране!

**Стартирайте уеб интерпретатора и започнете програмиране на ЖАР директно в браузъра!**

[![Стартирай сървъра](https://img.shields.io/badge/🚀_Стартирай-Server-success?style=for-the-badge)](server.py)
[![Отвори браузъра](https://img.shields.io/badge/🌐_Отвори-Browser-blue?style=for-the-badge)](http://localhost:5000)

---

**🌐 Програмиране без граници - ЖАР навсякъде! 🌐**

</div>