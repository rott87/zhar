# Playground v3 - Замразен UX Scope

**Версия:** 1.0  
**Дата:** 2025-12-15  
**Статус:** Замразен (frozen)

---

## 🎯 Цел: "Демо без изненади"

Playground v3 е **демо без изненади** - всеки трябва да може да стартира demo за 5 минути и да получи предвидим резултат.

---

## ✅ Замразен UX Scope

### 1. Run (Изпълнение на код)

**Статус:** ✅ Замразен

**Функционалност:**
- Изпълнение на ЖАР код
- Показване на output
- Error reporting

**API:** `POST /api/run`

**Ограничения:**
- Максимално време за изпълнение: 10 секунди
- Максимална дължина на код: 10,000 символа
- Без файлова система достъп
- Без мрежови заявки

### 2. Errors (Показване на грешки)

**Статус:** ✅ Замразен

**Функционалност:**
- Parse errors
- Type errors (опционално)
- Runtime errors
- Error details (ред, колона, съобщение)

**API:** `POST /api/run` (включва errors в response)

**Ограничения:**
- Показване на първата грешка (не всички)
- Без stack traces (освен в debug режим)

### 3. Formatting (Форматиране на код)

**Статус:** ✅ Замразен

**Функционалност:**
- Базово форматиране
- Нормализация на whitespace
- Индентация
- Keyword detection

**API:** `POST /api/fmt`

**Ограничения:**
- Базово форматиране (не пълно)
- Без advanced стилизиране

### 4. Package Demo (ZPM примери)

**Статус:** ✅ Замразен

**Функционалност:**
- 1-2 ZPM примера в examples
- Демонстрация на импорт
- Демонстрация на package структура

**API:** `GET /api/examples` (включва zpm-import, zpm-package)

**Ограничения:**
- Само демонстрация (не пълна ZPM функционалност)
- Без реални package инсталации

---

## ❌ Изключено от Scope (за сега)

Следните features **НЕ** са част от замразения scope:

- ❌ Code sharing (share API) - може да се премахне или остави като опционално
- ❌ Documentation generation (doc API) - може да се премахне
- ❌ Advanced autocomplete
- ❌ Multi-file projects
- ❌ Real-time collaboration
- ❌ Package installation
- ❌ Debugger integration

---

## 🧪 Smoke Tests

Playground има smoke tests в `tests/playground/test_playground_smoke.py`:

```bash
# Изпълнение на smoke tests
pytest tests/playground/test_playground_smoke.py -v

# Или ръчно
python tests/playground/test_playground_smoke.py
```

**Тества:**
- ✅ HTTP health check (`/api/status`)
- ✅ Run API с sample код
- ✅ Format API
- ✅ Error handling
- ✅ ZPM demo примери

---

## 📊 Минимални изисквания

### За демо (5 минути)

1. ✅ Стартиране на контейнера
2. ✅ Отваряне на http://localhost:1001
3. ✅ Изпълнение на Hello World
4. ✅ Виждане на output
5. ✅ Тестване на formatting
6. ✅ Тестване на ZPM пример

### За production

1. ✅ Smoke tests минават
2. ✅ Health check работи
3. ✅ Run API работи стабилно
4. ✅ Errors се показват правилно
5. ✅ Formatting работи

---

## 🔧 Конфигурация

### Порт

**По подразбиране:** `1001` (синхронизирано с docker-compose.yml)

**Environment variable:** `PLAYGROUND_PORT` (опционално)

### Timeout

**Run API:** 10 секунди максимум

**Health check:** 2 секунди

---

## 📚 Референси

- [Playground README](README.md)
- [Docker Guide](../../docs/DOCKER_GUIDE.md)
- [Smoke Tests](../../tests/playground/test_playground_smoke.py)
- [ZPM Demo Examples](ZPM_DEMO_EXAMPLES.md)

---

**ЖАР** – Българският програмен език 🇧🇬🔥

