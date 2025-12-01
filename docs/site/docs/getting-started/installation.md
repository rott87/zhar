# 📥 Инсталация

## Системни изисквания

| Компонент | Минимум | Препоръчително |
|-----------|---------|----------------|
| Python | 3.10+ | 3.11+ |
| Rust | 1.70+ | 1.75+ |
| RAM | 512 MB | 2 GB |
| Disk | 100 MB | 500 MB |

## Методи за инсталация

### 🚀 Бърза инсталация (препоръчително)

```bash
curl -sSL https://install.zhar-lang.org | sh
```

### 📦 От изходен код

```bash
# 1. Клониране
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# 2. Създаване на виртуална среда
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 3. Инсталация
pip install -e ".[dev]"

# 4. Проверка
zhar --version
```

### 🐳 Docker

```bash
# Pull
docker pull zhar-lang/zhar:latest

# Интерактивен режим
docker run -it zhar-lang/zhar

# Изпълнение на файл
docker run -v $(pwd):/app zhar-lang/zhar run /app/script.zhar
```

### 📦 С Rust Core (препоръчително за продукция)

```bash
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Python среда
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Rust core
cd rust_core
cargo build --release
cd ..

# Проверка
zhar --runtime=rust --version
```

## Проверка на инсталацията

```bash
# Версия
zhar --version
# ЖАР 3.1.0

# REPL
zhar repl
>>> печат "Здравей!"
Здравей!
>>> изход

# Тест файл
echo 'печат "Тест"' > test.zhar
zhar run test.zhar
# Тест
```

## Обновяване

```bash
cd zhar
git pull
pip install -e ".[dev]"
```

## Деинсталация

```bash
pip uninstall zhar
rm -rf ~/.zhar  # Потребителски данни
```

## Отстраняване на проблеми

### Python не е намерен

```bash
# Ubuntu/Debian
sudo apt install python3.11 python3.11-venv

# Fedora
sudo dnf install python3.11

# macOS
brew install python@3.11
```

### Rust компилацията не успява

```bash
# Инсталирай Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source ~/.cargo/env

# Обнови
rustup update stable
```

### Права за достъп

```bash
# Ако pip install не успява
pip install --user -e ".[dev]"

# Или използвай venv
python -m venv .venv
source .venv/bin/activate
```

