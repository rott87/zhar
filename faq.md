# FAQ - Често задавани въпроси

## 🤔 Общи въпроси

### Какво е ЖАР?
**ЖАР** (Жизнено Активен Разработчишки език) е първият български програмен език с модерна архитектура, machine learning интеграция и native performance backends.

### Защо още един програмен език?
- **Културна автентичност** - програмиране на родния език
- **Образователни цели** - по-лесно обучение на български  
- **Научноизследователски потенциал** - ML и AI на български
- **Performance инновации** - уникални native backends
- **Локална общност** - българска developer екосистема

### Как ЖАР се сравнява с Python/JavaScript?

| Аспект | ЖАР | Python | JavaScript |
|--------|-----|--------|------------|
| Езиков естетизъм | 🇧🇬 Български | 🇺🇸 Английски | 🇺🇸 Английски |
| Performance | ⚡ Native C++/Go | 🐌 Интерпретиран | 🚀 V8 JIT |
| ML Support | 🧠 Вграден | 📚 Библиотеки | 📦 TensorFlow.js |
| Syntax сложност | 😊 Прост | 😊 Прост | 😅 Средна |

## 🚀 Инсталация & Setup

### Как да инсталирам ЖАР?
```bash
# От PyPI (най-лесно)
pip install zhar

# От source
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar && pip install -e .
```

### Защо native backends не работят?
```bash
# Уверете се, че имате build tools
sudo apt-get install build-essential golang-go  # Ubuntu
brew install gcc go                             # macOS

# Компилирайте отново
cd core/native && make clean && make
```

### Как да проверя дали ЖАР работи правилно?
```bash
zhar --version
zhar run -e 'Печат("Здравей, свят!")'
python test_production_readiness.py
```

## 💻 Програмиране

### Как да пиша първата си ЖАР програма?
```zhar
# hello.zhar
Печат("Здравей, свят!")

х = 10
у = 20  
сума = х + у
Печат(f"Сумата е: {сума}")
```

### Поддържа ли се object-oriented програмиране?
```zhar
клас Човек:
    функция __init__(себе си, име, възраст):
        себе_си.име = име
        себе_си.възраст = възраст
    
    функция представи_се(себе си):
        Печат(f"Казвам се {себе_си.име}")

иван = Човек("Иван", 25)
иван.представи_се()
```

### Как работят Unicode математическите символи?
```zhar
# Можете да използвате и Unicode и ASCII
площ = π * радиус ** 2      # Unicode  
площ = пи * радиус ** 2     # ASCII алтернатива

ако х ≡ у:                  # Unicode равенство
    Печат("Равни са")

ако х == у:                 # ASCII равенство
    Печат("Равни са")
```

## ⚡ Performance & Native Backends

### Кои операции използват native backends?
- **Matrix multiplication** - `KERNELS.matmul()`
- **ReLU activation** - `KERNELS.relu()`  
- **Dense layers** - автоматично в ML модула
- **Element-wise operations** - планирано

### Как да форсирам конкретен backend?
```bash
export ZHAR_NATIVE=cpp      # Force C++
export ZHAR_NATIVE=go       # Force Go  
export ZHAR_NATIVE=off      # Disable native
export ZHAR_NATIVE=auto     # Auto-detect (default)
```

### Колко по-бърз е native backend?
Типично **5-50x ускорение** в зависимост от операцията:
- Small matrices (32×32): ~10x
- Large matrices (1024×1024): ~25x  
- ReLU activation: ~8x
- Dense layer forward pass: ~15x

## 🧠 Machine Learning

### Мога ли да правя ML с ЖАР?
Да! ЖАР има вграден ML framework:

```zhar
от ml внос Sequential, Dense, Activation

модел = Sequential([
    Dense(784, 128),
    Activation("relu"),
    Dense(128, 10), 
    Activation("softmax")
])

модел.compile(optimizer="adam", loss="sparse_categorical_crossentropy")
модел.fit(X_train, y_train, epochs=10)
```

### Поддържат ли се предварително обучени модели?
Понастоящем не, но е планирано:
- Transfer learning с популярни модели
- ONNX import/export
- Hugging Face integration

### Как да интегрирам с PyTorch/TensorFlow?
```zhar
# Чрез Python bridge
от python внос torch
от python внос numpy като np

данни = [[1, 2], [3, 4]]
tensor = torch.tensor(данни)
резултат = tensor.matmul(tensor.T)
```

## 🔧 Development & Debugging

### Как да debug-вам ЖАР код?
```bash
# Verbose режим
export ZHAR_DEBUG=1
zhar run --verbose program.zhar

# VM trace
export ZHAR_TRACE=1  
zhar run program.zhar

# Bytecode disassembly
zhar compile --show-bytecode program.zhar
```

### Поддържат ли се IDE-та?
- **VS Code**: File associations за `.zhar` файлове
- **PyCharm**: Manual configuration  
- **Vim/Emacs**: Python syntax highlighting работи добре
- **Dedicated ЖАР IDE**: планирано в бъдещето

### Как да contributе към ЖАР?
```bash
# Fork repo-то
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Development setup
pip install -e .[dev]
pre-commit install

# Направете промени и тестове
pytest tests/
pre-commit run --all-files

# Submit PR
```

## 🏭 Production & Deployment

### Готов ли е ЖАР за production?
**Да!** ЖАР 2.0 е production-ready:
- ✅ Comprehensive test suite (95%+ coverage)
- ✅ CI/CD pipeline
- ✅ Performance benchmarks validated  
- ✅ Docker поддръжка
- ✅ PyPI publishing

### Как да deploy-на ЖАР приложение?
```dockerfile
FROM python:3.11-slim
RUN pip install zhar
COPY . /app
WORKDIR /app
CMD ["zhar", "run", "main.zhar"]
```

### Поддържат ли се microservices?
```zhar
# HTTP server с Flask bridge
от python внос flask
app = flask.Flask(__name__)

@app.route("/api/calculate")  
функция calculate():
    резултат = сложни_изчисления()
    връща {"result": резултат}

app.run(host="0.0.0.0", port=8000)
```

## 🔍 Troubleshooting

### ImportError: No module named 'core'
```bash
# Уверете се, че сте в правилната директория
cd /path/to/zhar
pip install -e .
export PYTHONPATH=/path/to/zhar
```

### Segmentation fault в native backends
```bash
# Debug с GDB
gdb python
(gdb) run -c "import core.native.ffi; ..."
(gdb) bt

# Валидация с Valgrind
valgrind --tool=memcheck python test_native.py
```

### VM crash или infinite loop  
```bash
# Намалете recursion limit
export ZHAR_MAX_RECURSION=100

# Enable detailed tracing
export ZHAR_TRACE=1
export ZHAR_DEBUG=1
```

### Performance по-лош от очаквания
```bash
# Проверете CPU scaling
sudo cpupower frequency-set --governor performance

# Оптимизирайте environment
export OMP_NUM_THREADS=$(nproc)
export ZHAR_NATIVE=cpp

# Profile кода
python -m cProfile -o profile.stats program.py
python -c "import pstats; pstats.Stats('profile.stats').sort_stats('time').print_stats(10)"
```

## 🌍 Community & Support

### Къде да търся помощ?
- **GitHub Issues**: [https://github.com/orion/zhar/issues](https://github.com/orion/zhar/issues)
- **Discussions**: [https://github.com/orion/zhar/discussions](https://github.com/orion/zhar/discussions)
- **Documentation**: [docs/wiki/](README.md)
- **Examples**: [examples/](../../examples/)

### Как да report-вам bugs?
1. **Минимален reproducible пример**
2. **ЖАР версия** (`zhar --version`)
3. **OS и Python версия**  
4. **Full stack trace**
5. **Expected vs actual behavior**

### Планира ли се commercial поддръжка?
Понастоящем ЖАР е open source проект. Commercial поддръжка е възможна в бъдещето за enterprise клиенти.

## 🔮 Roadmap & Future

### Какво ново идва в следващите версии?

**ЖАР 2.1 (Q1 2025)**
- JIT compilation за hot functions
- Advanced ML optimizers (Adam, RMSprop)
- ONNX import/export
- VS Code extension

**ЖАР 2.2 (Q2 2025)**  
- GPU backends (CUDA/OpenCL)
- Distributed computing support
- Web Assembly compilation
- Real-time debugging tools

**ЖАР 3.0 (Q4 2025)**
- Complete type system
- Advanced static analysis
- Self-hosting compiler
- Cloud deployment platform

### Планира ли се стандартизация на езика?
Да, работим върху **ЖАР Language Specification** за осигуряване на:
- Език standard compatibility
- Multiple implementation support  
- Academic adoption
- Industry standardization

---

**Още въпроси?** Отворете [GitHub Discussion](https://github.com/orion/zhar/discussions) или [Issue](https://github.com/orion/zhar/issues)!