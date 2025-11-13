# 📦 VS Code / LSP Инсталационен Гайд

Пълно ръководство за инсталация на ЖАР Language Server и VS Code extension.

## 🎯 Бърз старт

### VS Code Extension

```bash
# 1. Копиране на extension
cp -r releases/lsp/vscode ~/.vscode/extensions/zhar-language-server

# 2. Инсталация на language server
cp releases/lsp/zhar_lsp ~/.local/bin/
chmod +x ~/.local/bin/zhar_lsp

# 3. Рестартиране на VS Code
```

### Neovim

```bash
# 1. Инсталация на language server
cp releases/lsp/zhar_lsp ~/.local/bin/
chmod +x ~/.local/bin/zhar_lsp

# 2. Конфигурация
mkdir -p ~/.config/nvim/lua
cp releases/lsp/neovim/init.lua ~/.config/nvim/lua/zhar.lua

# 3. Добавяне в init.lua
echo 'require("zhar")' >> ~/.config/nvim/init.lua
```

## 📋 Подробна инсталация

### Стъпка 1: Компилиране на LSP сървър

```bash
# От корена на проекта
cd lsp
cargo build --release

# Копиране на binary
cp target/release/zhar_lsp ../releases/lsp/
chmod +x ../releases/lsp/zhar_lsp
```

### Стъпка 2: VS Code Extension

#### Опция A: Ръчна инсталация

```bash
# Копиране на extension
VSCODE_EXT_DIR="$HOME/.vscode/extensions/zhar-language-server"
mkdir -p "$VSCODE_EXT_DIR"
cp -r releases/lsp/vscode/* "$VSCODE_EXT_DIR/"

# Компилиране на TypeScript
cd "$VSCODE_EXT_DIR"
npm install
npm run compile
```

#### Опция B: VSIX пакет

```bash
# Създаване на VSIX
cd releases/lsp/vscode
vsce package

# Инсталация
code --install-extension zhar-language-server-2.2.16.vsix
```

### Стъпка 3: Конфигурация

#### VS Code Settings

```json
{
  "zhar.languageServerPath": "zhar_lsp",
  "files.associations": {
    "*.zhar": "zhar"
  }
}
```

#### PATH настройка

```bash
# Добавяне в ~/.bashrc или ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
```

## ✨ Възможности

### VS Code Extension

- ✅ **Bulgarian Autocomplete** - 19 ключови думи + 10 функции
- ✅ **Syntax Highlighting** - Пълна поддръжка на ЖАР синтаксис
- ✅ **Error Diagnostics** - Реално време проверка за грешки
- ✅ **Hover Information** - Документация при hover
- ✅ **Go to Definition** - Навигация до дефиниции
- ✅ **Semantic Tokens** - Подобрено syntax highlighting
- ✅ **Code Actions** - Автоматични поправки

### LSP Features

- **Completion** - Автоматично довършване
- **Diagnostics** - Проверка за грешки
- **Hover** - Информация при hover
- **Definition** - Go to definition
- **Symbols** - Document symbols
- **Semantic Tokens** - Semantic highlighting

## 🎬 Демо видеа

### Видео 1: Инсталация
**Линк**: https://youtube.com/watch?v=zhar-install (примерен)

**Съдържание**:
- Инсталация на LSP сървър
- Инсталация на VS Code extension
- Първо използване

### Видео 2: Основни функции
**Линк**: https://youtube.com/watch?v=zhar-features (примерен)

**Съдържание**:
- Autocomplete демонстрация
- Error diagnostics
- Hover информация
- Go to definition

### Видео 3: Напреднали техники
**Линк**: https://youtube.com/watch?v=zhar-advanced (примерен)

**Съдържание**:
- Semantic tokens
- Code actions
- Custom configuration
- Troubleshooting

## 🔧 Troubleshooting

### Проблем: Language server не стартира

**Решение**:
```bash
# Проверка на PATH
which zhar_lsp

# Тестване на binary
zhar_lsp --version

# Проверка на VS Code output
# View → Output → Select "ЖАР Language Server"
```

### Проблем: Няма autocomplete

**Решение**:
1. Проверка на LSP logs в VS Code
2. Рестартиране на server: `Ctrl+Shift+P` → "ЖАР: Restart Server"
3. Проверка на extension активация

### Проблем: Грешки при компилиране

**Решение**:
```bash
# Проверка на Rust toolchain
rustc --version
cargo --version

# Компилиране с debug информация
cd lsp
cargo build --verbose
```

## 📚 Допълнителни ресурси

- **LSP Documentation**: `lsp/LSP_V3_INTEGRATION.md`
- **VS Code Extension**: `releases/lsp/vscode/README.md`
- **Neovim Setup**: `releases/lsp/neovim/README.md`
- **Showcase**: `releases/lsp/SHOWCASE.md`

## 🔗 Линкове

- **GitHub**: https://github.com/zhar-lang/zhar
- **Documentation**: https://docs.zhar-lang.org
- **Playground**: https://playground.zhar-lang.org

