# 🚀 ЖАР Quick Start Guide

Бързо ръководство за започване с ЖАР.

## 📋 Съдържание

1. [👩‍💻 Quick Start: Потребители на езика](#-quick-start-потребители-на-езика)
2. [🛠️ Quick Start: Контрибутори](#️-quick-start-контрибутори)
3. [🧩 Quick Start: Интегратори (IDE/LSP)](#-quick-start-интегратори-idelspr)
4. [Инсталация](#инсталация)
5. [Първа програма](#първа-програма)
6. [Playground](#playground)
7. [VS Code Extension](#vs-code-extension)
8. [Hero Projects](#hero-projects)

## 👩‍💻 Quick Start: Потребители на езика

1. **Инсталирай ЖАР CLI**
   ```bash
   pip install --upgrade pip
   pip install -e .
   zhar --version
   ```
2. **Напиши и стартирай пример**
   ```zhar
   печат("Здравей, ЖАР!")
   ```
   ```bash
   zhar run hello.zhar
   ```
3. **Playground / Examples**
   - Локално: `cd playground_v3 && python server.py` → http://localhost:8080
   - Публично (ако е достъпно): https://playground.zhar-lang.org
   - Каталог с примери: `examples/`

## 🛠️ Quick Start: Контрибутори

1. **Клониране и зависимости**
   ```bash
   git clone https://git.vi-lab.eu/orion/zhar.git
   cd zhar
   python -m venv .venv && source .venv/bin/activate
   pip install -e ".[dev]"
   ```
2. **Първи тестове**
   ```bash
   pytest tests/basic test_smoke.py
   ```
3. **Форматиране и lint**
   ```bash
   ruff check .
   black core zpm tests
   ```
4. **Документация**
   - `docs/` е източникът на истина; пускай `mkdocs serve` при редакции.
   - Следвай [`CONTRIBUTING.md`](../CONTRIBUTING.md) + Conventional Commits.

## 🧩 Quick Start: Интегратори (IDE/LSP)

1. **Създай LSP сървър**
   ```bash
   ./scripts/build_lsp.sh  # rust_core + bindings
   python lsp/scripts/run_server.py
   ```
2. **VS Code / Neovim integration**
   - VS Code: `./scripts/build_vscode_extension.sh` → `code --install-extension releases/lsp/vscode/*.vsix`
   - Neovim: виж [`docs/VSCODE_LSP_INSTALL.md`](VSCODE_LSP_INSTALL.md) / [`docs/LSP_V3_INTEGRATION.md`](LSP_V3_INTEGRATION.md)
3. **Capability matrix**
   - Ховър, диагностика и auto-complete са стабилни (v3).
   - Cross-file анализ и code actions → [Roadmap](LSP_V3_INTEGRATION.md#roadmap).
4. **Тестове**
   ```bash
   pytest tests/lsp
   ```

## 🔧 Инсталация

### Python 3.10+

```bash
# Клониране на репозитория
git clone https://git.vi-lab.eu/orion/zhar.git
cd zhar

# Инсталация
pip install -e .
```

### Проверка

```bash
zhar --version
```

## 📝 Първа програма

Създайте файл `hello.zhar`:

```zhar
печат("Здравей, свят!")
печат("Добре дошли в ЖАР!")
```

Изпълнете:

```bash
zhar run hello.zhar
```

## 🌐 Playground

### Локално стартиране

```bash
cd playground_v3
./scripts/setup_playground.sh  # или ръчно: pip install flask flask-cors
python server.py
```

Отворете: **http://localhost:8080**

### Публичен Playground

**URL**: https://playground.zhar-lang.org (примерен)

## 📦 VS Code Extension

### Инсталация

```bash
# 1. Компилиране на LSP
./scripts/build_lsp.sh

# 2. Компилиране на extension
./scripts/build_vscode_extension.sh

# 3. Инсталация
code --install-extension releases/lsp/vscode/*.vsix
```

Вижте [`docs/VSCODE_LSP_INSTALL.md`](VSCODE_LSP_INSTALL.md) за подробности.

## 🎯 Hero Projects

### CLI Task Manager

```bash
cd hero_projects/cli_task_manager
zhar run task_manager.zhar
```

### Web Calculator

```bash
cd hero_projects/web_calculator
pip install -r requirements.txt
python server.py
```

Отворете: **http://localhost:5000**

### IoT Simulator

```bash
cd hero_projects/iot_sensor_simulator
zhar run simulator.zhar
```

## 📚 Следващи стъпки

- **Документация**: [`docs/`](../docs/)
- **Примери**: [`examples/`](../examples/)
- **Демо видеа**: [`docs/DEMO_VIDEOS.md`](DEMO_VIDEOS.md)
- **Playground**: [`docs/PLAYGROUND.md`](PLAYGROUND.md)

## 🔗 Полезни линкове

- **Repository**: https://git.vi-lab.eu/orion/zhar
- **Documentation**: https://docs.zhar-lang.org
- **Playground**: https://playground.zhar-lang.org

