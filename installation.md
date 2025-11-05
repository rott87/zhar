# Инсталация и Setup

## 📦 Системни изисквания

### Минимални
- **Python 3.10+**
- **4GB RAM**
- **Linux/macOS/Windows**

### Препоръчителни
- **Python 3.11+** 
- **8GB+ RAM**
- **SSD storage**
- **Multi-core CPU** (за native backends)

## 🚀 Бърза инсталация

### От PyPI (Препоръчително)
```bash
# Основна инсталация
pip install zhar

# С development tools
pip install zhar[dev]

# Пълна инсталация (ML + dev)
pip install zhar[full]
```

### От source code
```bash
# Clone repository
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Install в development режим
pip install -e .[dev]

# Компилиране на native backends
cd core/native && make
```

## ⚙️ Конфигурация

### Environment Variables
```bash
# Native backend preference
export ZHAR_NATIVE=auto    # auto|cpp|go|off

# Performance tuning
export OMP_NUM_THREADS=4   # OpenMP threads (C++)
export GOMAXPROCS=4        # Go routines

# Debug режим
export ZHAR_DEBUG=1        # Verbose logging
export ZHAR_TRACE=1        # VM trace
```

### Конфигурационен файл
```toml
# ~/.zhar/config.toml
[runtime]
native_backend = "auto"
max_recursion = 1000
gc_threshold = 10000

[ml]
default_backend = "native"
cache_models = true

[dev]
auto_reload = true
show_bytecode = false
```

## 🧪 Проверка на инсталацията

### Основна функционалност
```bash
# Проверка на версия
zhar --version

# Тест на core система
zhar run -e 'Печат("ЖАР работи!")'

# Проверка на синтаксис
echo 'х = 5 + 3; Печат(х)' | zhar check
```

### Native backends тест
```bash
# Компилиране (ако не е направено)
cd core/native && make

# Тест на C++ backend
ZHAR_NATIVE=cpp zhar run -e '
от KERNELS внос matmul
а = [[1, 2], [3, 4]]
б = [[5, 6], [7, 8]] 
резултат = matmul(а, б)
Печат(резултат)
'

# Тест на Go backend  
ZHAR_NATIVE=go zhar run -e '
от KERNELS внос relu
данни = [-1, 0, 1, -2, 3]
резултат = relu(данни)
Печат(резултат)
'
```

### ML интеграция тест
```bash
# Тест на Dense layer
zhar run -e '
от ml внос Dense, Activation
слой = Dense(4, 2)
вход = [[1, 2, 3, 4]]
изход = слой.forward(вход)  
Печат(изход.shape)
'
```

## 🛠️ Development Setup

### Инсталиране на dependencies
```bash
# Core dependencies
pip install numpy>=1.21.0
pip install click>=8.0.0
pip install colorama>=0.4.4

# Development tools
pip install pytest>=7.0.0
pip install black>=22.0.0
pip install isort>=5.10.0
pip install flake8>=4.0.0
pip install mypy>=0.950

# ML dependencies
pip install scikit-learn>=1.1.0  # optional
```

### Pre-commit hooks
```bash
# Инсталиране на pre-commit
pip install pre-commit

# Setup hooks
pre-commit install

# Тест на hooks
pre-commit run --all-files
```

### IDE Configuration

#### VS Code
```json
// .vscode/settings.json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "files.associations": {
        "*.zhar": "python"  // За syntax highlighting
    },
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black"
}
```

#### PyCharm
1. File → Settings → Project Interpreter
2. Add interpreter → Existing environment
3. Select `venv/bin/python`
4. Configure file type association: `*.zhar` → Python

## 🐳 Docker Setup

```dockerfile
# Dockerfile.zhar
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN pip install -e .

# Компилиране на native backends
RUN cd core/native && make

CMD ["zhar", "repl"]
```

```bash
# Build и run
docker build -t zhar:2.0 -f Dockerfile.zhar .
docker run -it zhar:2.0
```

## 🔧 Troubleshooting

### Чести проблеми

**ImportError: No module named 'core'**
```bash
# Уверете се че сте в правилната директория
cd /path/to/zhar
pip install -e .
```

**Native backends не работят**
```bash
# Проверете build tools
sudo apt-get install build-essential  # Ubuntu/Debian
brew install gcc go                    # macOS

# Компилирайте отново
cd core/native && make clean && make
```

**Performance проблеми**
```bash
# Оптимизирайте environment
export OMP_NUM_THREADS=$(nproc)
export ZHAR_NATIVE=cpp
export PYTHONPATH=/path/to/zhar
```

### Debug режим
```bash
# Пълен debug
export ZHAR_DEBUG=1
export ZHAR_TRACE=1
zhar run --verbose program.zhar
```

## 📞 Помощ и поддръжка

- **Documentation**: [docs/wiki/](../wiki/)
- **Examples**: [examples/](../../examples/)  
- **Issues**: [GitHub Issues](https://github.com/orion/zhar/issues)
- **Discussions**: [GitHub Discussions](https://github.com/orion/zhar/discussions)

---

**Следващо**: [Първи стъпки](getting-started.md)