# 🌐 Web Calculator - Hero Project 2

Web приложение с Flask backend и ЖАР за изчисления.

## 📋 Описание

Web Calculator е демонстрационно web приложение, показващо:
- REST API за изчисления
- Интерактивен web интерфейс
- История на изчисленията
- Експорт на резултати

## 🚀 Бърз старт

```bash
cd hero_projects/web_calculator
pip install flask flask-cors
python server.py
```

Отворете: **http://localhost:5000**

## ✨ Възможности

### Основни функции

- ✅ **Изчисления** - Изпълнение на математически изрази
- ✅ **История** - Запазване на история на изчисленията
- ✅ **REST API** - API за интеграция
- ✅ **Web интерфейс** - Модерен UI

### API Endpoints

- `POST /api/calculate` - Изпълнение на израз
- `GET /api/history` - Получаване на история
- `POST /api/clear-history` - Изчистване на история
- `GET /api/status` - Статус на сървъра

## 📖 Използване

### Web интерфейс

1. Отворете http://localhost:5000
2. Въведете израз в полето
3. Натиснете "Изчисли"
4. Вижте резултата и историята

### API извиквания

```bash
# Изчисление
curl -X POST http://localhost:5000/api/calculate \
  -H "Content-Type: application/json" \
  -d '{"expression": "2 + 2 * 3"}'

# История
curl http://localhost:5000/api/history

# Изчистване на история
curl -X POST http://localhost:5000/api/clear-history
```

## 🎯 Технически детайли

### Архитектура

- **Frontend**: HTML/CSS/JavaScript
- **Backend**: Flask (Python)
- **Execution**: ЖАР VM
- **Storage**: In-memory (може да се разшири с база данни)

### Използвани технологии

- Flask - Web framework
- Flask-CORS - CORS поддръжка
- ЖАР Core - Code execution
- HTML5/CSS3 - Modern UI

## 📚 Примери

### Примерни изрази

- `2 + 2` → 4
- `10 * 5 - 3` → 47
- `(2 + 3) * 4` → 20
- `2 ^ 3` → 8

## 🔗 Свързани ресурси

- **ЖАР Documentation**: https://docs.zhar-lang.org
- **Playground**: https://playground.zhar-lang.org
- **Repository**: https://git.vi-lab.eu/orion/zhar

