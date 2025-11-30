# ЖАР Language Server v2.3.0 - Neovim

<div align="center">
  <h2>🔥 Пълна LSP поддръжка за ЖАР в Neovim</h2>
</div>

## 📋 Изисквания

- **Neovim** 0.8+ (препоръчително 0.9+)
- **nvim-lspconfig** плъгин
- **nvim-cmp** (опционално, за autocomplete)

## 🚀 Инсталация

### Стъпка 1: Инсталиране на LSP сървъра

```bash
# Копиране в системния път
sudo cp releases/lsp/zhar_lsp /usr/local/bin/
sudo chmod +x /usr/local/bin/zhar_lsp

# Или в потребителска директория
cp releases/lsp/zhar_lsp ~/.local/bin/
chmod +x ~/.local/bin/zhar_lsp
```

### Стъпка 2: Инсталиране на конфигурацията

```bash
# Копиране на Lua модула
mkdir -p ~/.config/nvim/lua
cp releases/lsp/neovim/init.lua ~/.config/nvim/lua/zhar.lua
```

### Стъпка 3: Добавяне в init.lua

```lua
-- ~/.config/nvim/init.lua

-- Инсталиране на плъгини (пример с lazy.nvim)
require('lazy').setup({
    'neovim/nvim-lspconfig',
    'hrsh7th/nvim-cmp',
    'hrsh7th/cmp-nvim-lsp',
})

-- Зареждане на ЖАР конфигурация
require('zhar')
```

### Алтернатива: С packer.nvim

```lua
use {
    'neovim/nvim-lspconfig',
    config = function()
        require('zhar')
    end
}
```

## ✨ Функции

| Функция | Keybinding | Описание |
|---------|------------|----------|
| Go to Definition | `gd` | Отива на дефиницията |
| Go to Declaration | `gD` | Отива на декларацията |
| Hover | `K` | Показва документация |
| Signature Help | `Ctrl+k` | Показва сигнатура |
| Find References | `gr` | Намира всички референции |
| Rename | `<leader>rn` | Преименува символ |
| Code Action | `<leader>ca` | Показва code actions |
| Format | `<leader>f` | Форматира документа |
| Diagnostics | `<leader>e` | Показва грешка |
| Prev Diagnostic | `[d` | Предишна грешка |
| Next Diagnostic | `]d` | Следваща грешка |
| Document Symbols | `<leader>ds` | Символи в документа |
| Workspace Symbols | `<leader>ws` | Символи в workspace |

## 🎨 Syntax Highlighting

Конфигурацията включва вградено syntax highlighting за:

- ✅ Ключови думи (`ако`, `докато`, `функция`, и т.н.)
- ✅ Булеви стойности (`истина`, `лъжа`)
- ✅ Оператори (`и`, `или`, `не`)
- ✅ Вградени функции (`печат`, `дължина`)
- ✅ Коментари (`#` и `(* ... *)`)
- ✅ Низове и числа

## 🔧 Персонализация

### Промяна на keybindings

```lua
require('zhar').setup({
    on_attach = function(client, bufnr)
        -- Вашите custom keybindings
        vim.keymap.set('n', '<F5>', function()
            vim.cmd('!python3 -m cli.zhar run ' .. vim.fn.expand('%'))
        end, { buffer = bufnr, desc = 'Изпълни ЖАР файл' })
    end,
})
```

### Промяна на пътя до сървъра

```lua
require('zhar').setup({
    cmd = { '/custom/path/to/zhar_lsp' },
})
```

### Автоматично форматиране при запазване

Разкоментирайте реда в `on_attach` функцията:

```lua
vim.lsp.buf.format({ async = false })
```

## 📝 Пример

```zhar
# Здравей, ЖАР!

функция факториел(н)
    ако н <= 1 тогава
        връщай 1
    иначе
        връщай н * факториел(н - 1)
    край
край

функция главна()
    за и от 1 до 10
        печат(факториел(и))
    край
край

главна()
```

## 🐛 Отстраняване на проблеми

### LSP сървърът не стартира

```vim
:LspInfo
:LspLog
```

### Проверка на инсталацията

```bash
# Проверка дали сървърът е в PATH
which zhar_lsp

# Ръчно стартиране за тест
zhar_lsp --help
```

### Diagnostics не се показват

```lua
-- Проверка на diagnostic конфигурация
:lua print(vim.inspect(vim.diagnostic.config()))

-- Ръчно обновяване
:lua vim.diagnostic.show()
```

### Autocomplete не работи

Уверете се, че `nvim-cmp` е конфигуриран:

```lua
local cmp = require('cmp')
cmp.setup({
    sources = {
        { name = 'nvim_lsp' },
        { name = 'buffer' },
    },
    mapping = cmp.mapping.preset.insert({
        ['<C-Space>'] = cmp.mapping.complete(),
        ['<CR>'] = cmp.mapping.confirm({ select = true }),
    }),
})
```

## 📚 Допълнителни ресурси

- [nvim-lspconfig документация](https://github.com/neovim/nvim-lspconfig)
- [nvim-cmp документация](https://github.com/hrsh7th/nvim-cmp)
- [ЖАР документация](../../../docs/)

---

<div align="center">
  <p><strong>ЖАР Language Server v2.3.0</strong></p>
  <p>Направено с ❤️ за българската общност</p>
</div>
