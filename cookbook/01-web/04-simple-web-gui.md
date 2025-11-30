# 🖥️ Прост Web GUI

Създаване на web-базиран графичен интерфейс.

## Проблем

Искаме да:
- Създадем прост GUI без native библиотеки
- Използваме HTML/CSS/JS за интерфейса
- Комуникираме между ЖАР backend и web frontend

## Решение

```zhar
импортирай HTTPСървър, HTTPОтговор от zhar-http-server
импортирай към_json, разбери от zhar-json
импортирай info от zhar-logging
импортирай файлове от стандартни

# ============================================================
# GUI Application
# ============================================================

клас WebGUI
    сървър = неопределено
    порт = 8080
    заглавие = "ЖАР Web GUI"
    състояние = {}
    
    функция инициализирай(себе_си, заглавие = "ЖАР Web GUI", порт = 8080)
        себе_си.заглавие = заглавие
        себе_си.порт = порт
        себе_си.състояние = {}
        себе_си.сървър = нов HTTPСървър(порт)
        себе_си._setup_routes()
    край
    
    функция _setup_routes(себе_си)
        # Главна страница
        себе_си.сървър.get("/", (req) => себе_си._serve_index())
        
        # API endpoints
        себе_си.сървър.get("/api/state", (req) => себе_си._get_state())
        себе_си.сървър.post("/api/state", (req) => себе_си._update_state(req))
        себе_си.сървър.post("/api/action/:name", (req) => себе_си._handle_action(req))
        
        # Статични файлове
        себе_си.сървър.get("/static/:file", (req) => себе_си._serve_static(req))
    край
    
    функция _serve_index(себе_си)
        нека html = себе_си._generate_html()
        връщай нов HTTPОтговор(200, {"Content-Type": "text/html"}, html)
    край
    
    функция _get_state(себе_си)
        връщай HTTPОтговор.json_response(себе_си.състояние)
    край
    
    функция _update_state(себе_си, req)
        нека нови_данни = req.json()
        за ключ, стойност в нови_данни прави
            себе_си.състояние[ключ] = стойност
        край
        връщай HTTPОтговор.json_response({"success": истина, "state": себе_си.състояние})
    край
    
    функция _handle_action(себе_си, req)
        нека action = req.параметри["name"]
        нека данни = req.json()
        
        # Намери и изпълни handler
        ако action в себе_си._action_handlers тогава
            нека резултат = себе_си._action_handlers[action](данни)
            връщай HTTPОтговор.json_response({"success": истина, "result": резултат})
        край
        
        връщай HTTPОтговор.json_response({"success": лъжа, "error": "Unknown action"}, 400)
    край
    
    функция _serve_static(себе_си, req)
        нека filename = req.параметри["file"]
        нека път = "./static/" + filename
        
        ако файлове.съществува(път) тогава
            нека съдържание = файлове.прочети(път)
            нека content_type = себе_си._get_content_type(filename)
            връщай нов HTTPОтговор(200, {"Content-Type": content_type}, съдържание)
        край
        
        връщай HTTPОтговор.not_found()
    край
    
    функция _get_content_type(себе_си, filename)
        ако filename.завършва_с(".css") тогава
            връщай "text/css"
        иначе ако filename.завършва_с(".js") тогава
            връщай "application/javascript"
        иначе ако filename.завършва_с(".png") тогава
            връщай "image/png"
        иначе ако filename.завършва_с(".jpg") тогава
            връщай "image/jpeg"
        иначе
            връщай "text/plain"
        край
    край
    
    функция _generate_html(себе_си)
        връщай """<!DOCTYPE html>
<html lang="bg">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>""" + себе_си.заглавие + """</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        
        body {
            font-family: 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            padding: 40px 0;
        }
        
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            background: linear-gradient(90deg, #e94560, #0f3460);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .card h2 {
            margin-bottom: 16px;
            color: #e94560;
        }
        
        .form-group {
            margin-bottom: 16px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: #aaa;
        }
        
        input, select, textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.3);
            color: #fff;
            font-size: 16px;
        }
        
        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #e94560;
        }
        
        button {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            background: linear-gradient(90deg, #e94560, #0f3460);
            color: white;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 20px rgba(233, 69, 96, 0.4);
        }
        
        .btn-secondary {
            background: rgba(255, 255, 255, 0.1);
        }
        
        .output {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 8px;
            padding: 16px;
            font-family: monospace;
            white-space: pre-wrap;
            max-height: 300px;
            overflow-y: auto;
        }
        
        .status {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 14px;
        }
        
        .status.success { background: #2ecc71; }
        .status.error { background: #e74c3c; }
        .status.pending { background: #f39c12; }
        
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
        }
        
        .stat-card {
            text-align: center;
            padding: 20px;
        }
        
        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #e94560;
        }
        
        .stat-label {
            color: #888;
            margin-top: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🔥 """ + себе_си.заглавие + """</h1>
            <p>Powered by ЖАР</p>
        </header>
        
        <div class="card">
            <h2>📊 Състояние</h2>
            <div class="grid" id="stats">
                <!-- Статистики се зареждат тук -->
            </div>
        </div>
        
        <div class="card">
            <h2>⚡ Действия</h2>
            <div class="form-group">
                <label for="input-text">Въведете текст:</label>
                <input type="text" id="input-text" placeholder="Въведете нещо...">
            </div>
            <div class="form-group">
                <button onclick="sendAction('process')">Обработи</button>
                <button onclick="sendAction('clear')" class="btn-secondary">Изчисти</button>
            </div>
        </div>
        
        <div class="card">
            <h2>📝 Резултат</h2>
            <div class="output" id="output">Очаква се вход...</div>
        </div>
    </div>
    
    <script>
        // Зареждане на състоянието
        async function loadState() {
            try {
                const response = await fetch('/api/state');
                const state = await response.json();
                updateStats(state);
            } catch (error) {
                console.error('Error loading state:', error);
            }
        }
        
        // Обновяване на статистики
        function updateStats(state) {
            const statsEl = document.getElementById('stats');
            statsEl.innerHTML = Object.entries(state).map(([key, value]) => `
                <div class="stat-card">
                    <div class="stat-value">${value}</div>
                    <div class="stat-label">${key}</div>
                </div>
            `).join('');
        }
        
        // Изпращане на действие
        async function sendAction(action) {
            const input = document.getElementById('input-text').value;
            const output = document.getElementById('output');
            
            output.textContent = 'Обработва се...';
            
            try {
                const response = await fetch(`/api/action/${action}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: input })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    output.textContent = JSON.stringify(result.result, null, 2);
                } else {
                    output.textContent = 'Грешка: ' + result.error;
                }
                
                // Презареди състоянието
                loadState();
                
            } catch (error) {
                output.textContent = 'Грешка: ' + error.message;
            }
        }
        
        // Автоматично опресняване
        setInterval(loadState, 5000);
        
        // Първоначално зареждане
        loadState();
    </script>
</body>
</html>"""
    край
    
    # =========================================================
    # Public API
    # =========================================================
    
    _action_handlers = {}
    
    функция set_state(себе_си, ключ, стойност)
        """Задава стойност в състоянието."""
        себе_си.състояние[ключ] = стойност
    край
    
    функция get_state(себе_си, ключ)
        """Взима стойност от състоянието."""
        връщай себе_си.състояние.получи(ключ, неопределено)
    край
    
    функция on_action(себе_си, име, handler)
        """Регистрира handler за действие."""
        себе_си._action_handlers[име] = handler
        връщай себе_си
    край
    
    функция стартирай(себе_си)
        """Стартира GUI сървъра."""
        info("🚀 Web GUI стартиран на http://localhost:" + низ(себе_си.порт))
        себе_си.сървър.стартирай()
    край
край

# ============================================================
# Примерна употреба
# ============================================================

# Създаване на GUI
нека gui = нов WebGUI("Моето приложение", 8080)

# Начално състояние
gui.set_state("заявки", 0)
gui.set_state("успешни", 0)
gui.set_state("грешки", 0)

# Регистриране на действия
gui.on_action("process", функция(данни)
    нека текст = данни["text"]
    
    # Обновяване на статистики
    gui.set_state("заявки", gui.get_state("заявки") + 1)
    
    ако дължина(текст) > 0 тогава
        gui.set_state("успешни", gui.get_state("успешни") + 1)
        
        # Обработка на текста
        връщай {
            "оригинал": текст,
            "дължина": дължина(текст),
            "думи": дължина(текст.раздели(" ")),
            "главни": текст.големи(),
            "обърнат": текст.обърни()
        }
    иначе
        gui.set_state("грешки", gui.get_state("грешки") + 1)
        връщай {"грешка": "Празен текст"}
    край
край)

gui.on_action("clear", функция(данни)
    gui.set_state("заявки", 0)
    gui.set_state("успешни", 0)
    gui.set_state("грешки", 0)
    връщай {"съобщение": "Статистиката е изчистена"}
край)

# Стартиране
gui.стартирай()
```

## Обяснение

1. **WebGUI клас** - Обединява HTTP сървър и HTML генериране
2. **Състояние** - Споделено състояние между backend и frontend
3. **Действия** - Handlers за бутони и форми
4. **Автоматично опресняване** - JavaScript poll на /api/state

## Вариации

### WebSocket за real-time

```zhar
# Добави WebSocket поддръжка за real-time обновления
gui.enable_websocket()

# Push обновления към клиентите
gui.broadcast({"event": "update", "data": {...}})
```

### Персонализиран темплейт

```zhar
# Зареди HTML от файл
gui.set_template_file("templates/index.html")

# Или задай директно
gui.set_template("""
<!DOCTYPE html>
<html>
...
</html>
""")
```

