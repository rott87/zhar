# ЖАР Playground v3 - Web IDE демо

Web IDE демо с run/fmt/doc API върху стабилно ядро v3.

## Features

### Run API
- Execute ЖАР code using stable core v3
- Type checking integration (optional)
- Error reporting with traceback
- Output capturing

### Fmt API
- Format ЖАР code
- Normalize whitespace and indentation
- Block keyword detection (ако, докато, за, функция, клас)
- Indentation level management

### Doc API
- Generate documentation from ЖАР code
- Extract functions and classes
- Parameter and return type information
- Markdown format output

### Code Sharing
- Share code with shareable links
- Load shared code from URL
- In-memory storage

## Installation

```bash
# Install dependencies
pip install flask flask-cors

# Run server
cd playground_v3
python server.py
```

## Usage

### Start Server

```bash
python server.py
```

Server will start on `http://localhost:1001` (или порт зададен чрез environment variable).

### API Endpoints

#### Run API

```bash
POST /api/run
Content-Type: application/json

{
  "code": "печат(\"Здравей, свят!\")",
  "type_check": false
}
```

Response:
```json
{
  "success": true,
  "output": "Здравей, свят!",
  "error": null,
  "type_errors": null
}
```

#### Fmt API

```bash
POST /api/fmt
Content-Type: application/json

{
  "code": "нека x=10\nпечат(x)"
}
```

Response:
```json
{
  "success": true,
  "formatted": "нека x = 10\nпечат(x)\n",
  "error": null
}
```

#### Doc API

```bash
POST /api/doc
Content-Type: application/json

{
  "code": "функция събирай(a: цяло, b: цяло) -> цяло { връщай a + b }"
}
```

Response:
```json
{
  "success": true,
  "documentation": "# ЖАР Code Documentation\n\n## Functions\n\n### събирай\n\n**Parameters:**\n- `a`: цяло\n- `b`: цяло\n**Returns:** `цяло`\n\n",
  "elements": [...],
  "error": null
}
```

#### Share API

```bash
POST /api/share
Content-Type: application/json

{
  "code": "печат(\"Здравей, свят!\")"
}
```

Response:
```json
{
  "success": true,
  "id": "abc12345",
  "url": "/share/abc12345"
}
```

#### Load Shared Code

```bash
GET /api/load/<share_id>
```

Response:
```json
{
  "success": true,
  "code": "печат(\"Здравей, свят!\")"
}
```

#### Examples API

```bash
GET /api/examples
```

Response:
```json
{
  "hello": {
    "title": "Hello World",
    "description": "Основен пример с поздрави",
    "code": "..."
  },
  ...
}
```

#### Status API

```bash
GET /api/status
```

Response:
```json
{
  "status": "online",
  "version": "3.0.0",
  "features": [
    "Run API",
    "Fmt API",
    "Doc API",
    "Type checking",
    "Code sharing"
  ]
}
```

## UI Features

### Code Editor
- CodeMirror editor with syntax highlighting
- Line numbers
- Auto-indentation
- Autocomplete (Ctrl+Space)
- Keyboard shortcuts (Ctrl+Enter to run, Ctrl+Shift+F to format)
- Export/Import code as files

### Output Panel
- Real-time output display
- Error reporting
- Type errors display

### Documentation Panel
- Generated documentation display
- Markdown format
- Function and class information

### Errors Panel
- Type errors display
- Error details
- Error type information

## Keyboard Shortcuts

- `Ctrl+Enter` (or `Cmd+Enter` on Mac) - Run code
- `Ctrl+Shift+F` (or `Cmd+Shift+F` on Mac) - Format code
- `Ctrl+Space` - Show autocomplete

## Examples

### Hello World

```zhar
печат("Здравей, свят!")
печат("Добре дошли в ЖАР Playground v3!")
```

### Functions

```zhar
функция събирай(a: цяло, b: цяло) -> цяло {
    връщай a + b
}

нека резултат = събирай(10, 20)
печат("Резултат: " + резултат)
```

### Classes

```zhar
клас Точка {
    функция нов(x: цяло, y: цяло) {
        нека this.x = x
        нека this.y = y
    }
    
    функция разстояние(друга: Точка) -> реално {
        връщай корен((this.x - друга.x) ^ 2 + (this.y - друга.y) ^ 2)
    }
}

нека точка1 = нов Точка(0, 0)
нека точка2 = нов Точка(3, 4)
печат("Разстояние: " + точка1.разстояние(точка2))
```

## Architecture

### Backend
- Flask server
- Stable core v3 integration
- Type checking (optional)
- Code formatting
- Documentation generation

### Frontend
- CodeMirror editor
- Modern UI with dark theme
- Real-time output display
- Error reporting
- Documentation panel

### Integration
- Stable grammar v3
- Type system v3
- VM execution
- Bytecode compilation

## 🧪 Smoke Tests

Playground има smoke tests за валидация:

```bash
# Изпълнение на smoke tests (playground трябва да работи)
pytest tests/playground/test_playground_smoke.py -v

# Или ръчно
python tests/playground/test_playground_smoke.py
```

**Тества:**
- HTTP health check
- Run API с sample код
- Format API
- Error handling
- ZPM demo примери

## Development

### Run in Development Mode

```bash
python server.py
```

Server will start with debug mode enabled on port 1001 (или порт зададен чрез environment variable).

### Run in Production Mode

```bash
gunicorn -w 4 -b 0.0.0.0:1001 server:app
```

### Docker

```bash
# Стартиране на контейнера
docker compose up -d zhar-playground

# Проверка на статус
curl http://localhost:1001/api/status
```

## References

- **Stable Grammar v3**: `docs/grammar/EBNF_FINAL.md`
- **Type System v3**: `docs/TYPE_SYSTEM_V3_FINAL.md`
- **Core API**: `core/syntax/parser.py`, `core/vm.py`
- **Type Checking**: `core/typecheck_v3.py`

