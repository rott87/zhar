# ЖАР Language Server v2.3.0 - Инструкции за Инсталация

## 📋 Съдържание

- [Бърз старт](#-бърз-старт)
- [VS Code](#-vs-code)
- [Neovim](#-neovim)
- [Други редактори](#-други-редактори)
- [Функции](#-функции)
- [Отстраняване на проблеми](#-отстраняване-на-проблеми)

## 🚀 Бърз старт

### 1. Инсталиране на LSP сървъра

```bash
# Копиране на бинарника
sudo cp releases/lsp/zhar_lsp /usr/local/bin/
sudo chmod +x /usr/local/bin/zhar_lsp

# Или в потребителска директория
cp releases/lsp/zhar_lsp ~/.local/bin/
chmod +x ~/.local/bin/zhar_lsp
```

### 2. Проверка на инсталацията

```bash
zhar_lsp --version
# или
which zhar_lsp
```

---

## 💻 VS Code

### Метод 1: Ръчна инсталация

```bash
# Копиране на разширението
mkdir -p ~/.vscode/extensions/zhar-language-server
cp -r releases/lsp/vscode/* ~/.vscode/extensions/zhar-language-server/

# Рестартиране на VS Code
```

### Метод 2: VSIX пакет (изисква Node.js)

```bash
cd releases/lsp/vscode

# Инсталиране на зависимости
npm install

# Компилиране
npm run compile

# Пакетиране
npx vsce package

# Инсталиране
code --install-extension zhar-language-server-2.3.0.vsix
```

### Конфигурация

Добавете в `settings.json`:

```json
{
  "zhar.languageServerPath": "/usr/local/bin/zhar_lsp",
  "zhar.formatOnSave": true,
  "zhar.trace.server": "messages"
}
```

---

## 📝 Neovim

### Конфигурация с nvim-lspconfig

```lua
-- ~/.config/nvim/lua/zhar.lua

local lspconfig = require('lspconfig')
local configs = require('lspconfig.configs')

-- Дефиниране на ЖАР LSP
if not configs.zhar_lsp then
  configs.zhar_lsp = {
    default_config = {
      cmd = { 'zhar_lsp' },
      filetypes = { 'zhar' },
      root_dir = lspconfig.util.root_pattern('.git', 'zhar.toml'),
      settings = {},
    },
  }
end

-- Активиране
lspconfig.zhar_lsp.setup({
  on_attach = function(client, bufnr)
    -- Keybindings
    local opts = { noremap = true, silent = true, buffer = bufnr }
    vim.keymap.set('n', 'gd', vim.lsp.buf.definition, opts)
    vim.keymap.set('n', 'K', vim.lsp.buf.hover, opts)
    vim.keymap.set('n', 'gr', vim.lsp.buf.references, opts)
    vim.keymap.set('n', '<leader>rn', vim.lsp.buf.rename, opts)
    vim.keymap.set('n', '<leader>ca', vim.lsp.buf.code_action, opts)
    vim.keymap.set('n', '<leader>f', vim.lsp.buf.format, opts)
  end,
})

-- Разпознаване на .zhar файлове
vim.filetype.add({
  extension = {
    zhar = 'zhar',
  },
})
```

### Добавяне в init.lua

```lua
require('zhar')
```

---

## 🔧 Други редактори

### Sublime Text

Използвайте LSP пакета:

1. Инсталирайте `LSP` чрез Package Control
2. Добавете в `LSP.sublime-settings`:

```json
{
  "clients": {
    "zhar": {
      "command": ["zhar_lsp"],
      "selector": "source.zhar"
    }
  }
}
```

### Emacs (lsp-mode)

```elisp
(use-package lsp-mode
  :hook (zhar-mode . lsp-deferred)
  :config
  (lsp-register-client
    (make-lsp-client
      :new-connection (lsp-stdio-connection "zhar_lsp")
      :major-modes '(zhar-mode)
      :server-id 'zhar-lsp)))
```

---

## ✨ Функции

| Функция | Статус | Описание |
|---------|--------|----------|
| Autocomplete | ✅ | Български ключови думи и функции |
| Diagnostics | ✅ | Грешки с български съобщения |
| Hover | ✅ | Документация и типове |
| Go to Definition | ✅ | Навигация към дефиниции |
| Find References | ✅ | Търсене на употреби |
| Rename Symbol | ✅ | Преименуване |
| Formatting | ✅ | Форматиране на код |
| Code Actions | ✅ | Quick fixes |
| Semantic Tokens | ✅ | Подобрено оцветяване |
| Workspace Symbols | ✅ | Търсене в проекта |

---

## 🐛 Отстраняване на проблеми

### LSP сървърът не стартира

1. **Проверете PATH:**
   ```bash
   which zhar_lsp
   echo $PATH
   ```

2. **Задайте абсолютен път:**
   ```json
   "zhar.languageServerPath": "/home/user/.local/bin/zhar_lsp"
   ```

3. **Проверете правата:**
   ```bash
   chmod +x ~/.local/bin/zhar_lsp
   ```

### Няма autocomplete

1. Проверете дали файлът е `.zhar`
2. Отворете Command Palette → `ЖАР: Покажи изхода на сървъра`
3. Проверете за грешки в логовете

### Грешка "Python parser not found"

LSP сървърът използва Python парсера като fallback:

```bash
# Уверете се, че Python е в PATH
which python3

# Проверете дали core модулът е достъпен
cd /path/to/zhar
python3 -c "from core.syntax.parser import Parser; print('OK')"
```

### Форматирането не работи

1. Уверете се, че използвате версия 2.3.0 или по-нова
2. Изпълнете `ЖАР: Форматирай документа` от Command Palette

---

## 📚 Допълнителни ресурси

- [SHOWCASE.md](SHOWCASE.md) - Примери и демонстрации
- [VS Code README](vscode/README.md) - Подробна документация за VS Code
- [Neovim README](neovim/README.md) - Конфигурация за Neovim

---

<div align="center">
  <p><strong>ЖАР Language Server v2.3.0</strong></p>
  <p>Направено с ❤️ за българската общност</p>
</div>
