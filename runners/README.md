# 🏃 ЖАР Test Runners

> Docker-базирани runners за тестване на ЖАР проекта

📅 **Build:** 01.12.2025

---

## 🖥️ Web Dashboard

**URL:** http://localhost:9090

```bash
# Стартирай dashboard
./runners/run.sh dashboard

# Или директно
sudo docker compose up zhar-dashboard -d --build
```

![Dashboard Preview](dashboard_preview.png)

---

## 📦 Налични Runners

| Runner | Описание | Порт | Dockerfile |
|--------|----------|------|------------|
| 🖥️ `zhar-dashboard` | Web Dashboard | 9090 | `runners/dashboard/Dockerfile` |
| 🐍 `zhar-runner-python` | Python unit тестове | - | `runners/python/Dockerfile` |
| 🦀 `zhar-runner-rust` | Rust unit тестове | - | `runners/rust/Dockerfile` |
| 🔗 `zhar-runner-integration` | Интеграционни тестове | - | `runners/integration/Dockerfile` |
| 🏃 `zhar-runner-ci` | Self-hosted CI runner | - | `runners/self-hosted/Dockerfile` |
| 📊 `zhar-runner-benchmark` | Benchmark runner | - | `runners/python/Dockerfile` |

---

## 🚀 Бързо стартиране

### Всички тестове
```bash
cd /home/ghost/zhar
sudo docker compose -f runners/docker-compose.yml up --build
```

### Само Python тестове
```bash
sudo docker compose -f runners/docker-compose.yml up zhar-runner-python --build
```

### Само Rust тестове
```bash
sudo docker compose -f runners/docker-compose.yml up zhar-runner-rust --build
```

### Интеграционни тестове
```bash
sudo docker compose -f runners/docker-compose.yml up zhar-runner-integration --build
```

### Benchmarks
```bash
sudo docker compose -f runners/docker-compose.yml up zhar-runner-benchmark --build
```

---

## 🏃 Self-Hosted CI Runner

Пълнофункционален CI runner с Python, Rust, Node.js:

```bash
# Build
sudo docker build -t zhar-runner-ci -f runners/self-hosted/Dockerfile .

# Помощ
sudo docker run zhar-runner-ci --help

# Python тестове
sudo docker run -v $(pwd):/runner/work zhar-runner-ci test-python

# Rust тестове
sudo docker run -v $(pwd):/runner/work zhar-runner-ci test-rust

# Всички тестове
sudo docker run -v $(pwd):/runner/work zhar-runner-ci test-all

# Linting
sudo docker run -v $(pwd):/runner/work zhar-runner-ci lint

# Build
sudo docker run -v $(pwd):/runner/work zhar-runner-ci build

# Interactive shell
sudo docker run -it -v $(pwd):/runner/work zhar-runner-ci shell
```

---

## 📁 Резултати

Резултатите се записват в `test-results/`:

```
test-results/
├── python/
│   ├── coverage.xml
│   └── junit.xml
├── rust/
│   ├── rust-tests.log
│   └── clippy.log
├── integration/
│   ├── golden-tests.log
│   ├── parser-tests.log
│   ├── vm-tests.log
│   └── compiler-tests.log
└── benchmarks/
    └── benchmark-results.json
```

---

## 🔧 Конфигурация

### Environment Variables

| Variable | Default | Описание |
|----------|---------|----------|
| `PYTHONPATH` | `/app` | Python path |
| `PYTEST_TIMEOUT` | `120` | Timeout за тестове |
| `RUST_BACKTRACE` | `1` | Rust backtrace |
| `CARGO_TERM_COLOR` | `always` | Цветен Cargo output |

---

## 📊 Инсталирани инструменти

### Python Runner
- pytest, pytest-cov, pytest-xdist
- ruff, black, mypy
- coverage, hypothesis

### Rust Runner
- clippy, rustfmt
- cargo-tarpaulin (coverage)
- cargo-nextest (fast tests)
- cargo-audit (security)

### Self-Hosted CI
- Python 3.11
- Rust 1.75
- Node.js 20
- Docker CLI
- Git, Make, CMake

---

## 🔄 CI/CD Integration

### GitHub Actions
```yaml
jobs:
  test:
    runs-on: self-hosted
    container:
      image: ghcr.io/zhar/runner-ci:latest
    steps:
      - uses: actions/checkout@v4
      - run: /runner/entrypoint.sh test-all
```

### Gitea Actions
```yaml
jobs:
  test:
    runs-on: docker
    container: zhar-runner-ci
    steps:
      - uses: actions/checkout@v4
      - run: /runner/entrypoint.sh test-all
```

---

## 📝 Версии

| Компонент | Версия |
|-----------|--------|
| Python | 3.11 |
| Rust | 1.75 |
| Node.js | 20 |
| pytest | latest |
| cargo | latest |

