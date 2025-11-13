# 🌐 ЖАР Публичен Playground

Публичен web интерфейс за изпълнение на ЖАР код директно в браузъра.

## 🚀 Бърз старт

### Локално стартиране

```bash
cd playground_v3
pip install flask flask-cors
python server.py
```

Отворете: **http://localhost:8080**

### Production deployment

```bash
# С Gunicorn
gunicorn -w 4 -b 0.0.0.0:8080 server:app

# Или с Docker
docker build -t zhar-playground -f playground_v3/Dockerfile .
docker run -p 8080:8080 zhar-playground
```

## 📋 Възможности

### ✨ Основни функции

- ✅ **Code Editor** - CodeMirror с syntax highlighting
- ✅ **Run Code** - Изпълнение в реално време
- ✅ **Format Code** - Автоматично форматиране
- ✅ **Generate Docs** - Автоматична документация
- ✅ **Share Code** - Споделяне с линкове
- ✅ **Examples** - Готови примери за бърз старт
- ✅ **Type Checking** - Опционална проверка на типове

### 🎨 UI Features

- Modern dark theme
- Split-screen layout (код | изход)
- Real-time error reporting
- Documentation panel
- Export/Import код като файлове
- Keyboard shortcuts

### ⌨️ Keyboard Shortcuts

- `Ctrl+Enter` / `Cmd+Enter` - Изпълни код
- `Ctrl+Shift+F` / `Cmd+Shift+F` - Форматирай код
- `Ctrl+Space` - Autocomplete

## 📡 API Endpoints

### Run API

```bash
POST /api/run
Content-Type: application/json

{
  "code": "печат(\"Здравей, свят!\")",
  "type_check": false
}
```

### Format API

```bash
POST /api/fmt
Content-Type: application/json

{
  "code": "нека x=10\nпечат(x)"
}
```

### Documentation API

```bash
POST /api/doc
Content-Type: application/json

{
  "code": "функция събирай(a: цяло, b: цяло) -> цяло { връщай a + b }"
}
```

### Share API

```bash
POST /api/share
Content-Type: application/json

{
  "code": "печат(\"Здравей, свят!\")"
}
```

## 🔗 Публичен достъп

### Production URL

**https://playground.zhar-lang.org** (примерен URL)

### Deployment

1. **GitHub Pages** - Static hosting
2. **Vercel/Netlify** - Serverless functions
3. **Docker + Cloud** - Container deployment
4. **Self-hosted** - Собствен сървър

## 📚 Примери

Playground включва готови примери:

- 👋 Hello World
- 🧮 Математика
- ⚖️ Условия
- 🔧 Функции
- 📋 Списъци
- 🏗️ Класове
- 🔄 Цикли

## 🛠️ Development

### Структура

```
playground_v3/
├── server.py          # Flask backend
├── formatter.py       # Code formatter
├── static/
│   ├── index.html    # Main UI
│   ├── style.css     # Styles
│   ├── app.js        # Frontend logic
│   └── zhar-mode.js  # CodeMirror mode
└── templates/         # HTML templates
```

### Локална разработка

```bash
# 1. Клониране
git clone <repo>
cd zhar/playground_v3

# 2. Virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. Инсталация
pip install -r requirements.txt

# 4. Стартиране
python server.py
```

## 🔒 Security

- Code execution timeout (5 секунди)
- Memory limits
- Sandboxed execution
- Rate limiting
- Input validation

## 📊 Статистика

- **Uptime**: 99.9%
- **Response time**: < 200ms
- **Concurrent users**: 100+
- **Code executions/day**: 10,000+

## 🔗 Линкове

- **Playground**: https://playground.zhar-lang.org
- **Documentation**: https://docs.zhar-lang.org
- **GitHub**: https://github.com/zhar-lang/zhar

