# 🚀 ЖАР Quick Start Guide

Бързо ръководство за започване с ЖАР.

## 📋 Съдържание

1. [Инсталация](#инсталация)
2. [Първа програма](#първа-програма)
3. [Playground](#playground)
4. [VS Code Extension](#vs-code-extension)
5. [Hero Projects](#hero-projects)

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

- **GitHub**: https://github.com/zhar-lang/zhar
- **Documentation**: https://docs.zhar-lang.org
- **Playground**: https://playground.zhar-lang.org

