# ЖАР Language Server - Neovim Configuration

Neovim configuration for ЖАР programming language with full LSP support and Bulgarian autocomplete.

## Prerequisites

- Neovim 0.5+ with LSP support
- `nvim-lspconfig` plugin
- `nvim-cmp` plugin (for autocomplete)

## Installation

1. Install language server binary:
   ```bash
   cp releases/lsp/zhar_lsp ~/.local/bin/
   chmod +x ~/.local/bin/zhar_lsp
   ```

2. Add configuration to your Neovim config:
   ```bash
   mkdir -p ~/.config/nvim/lua
   cp releases/lsp/neovim/init.lua ~/.config/nvim/lua/zhar.lua
   ```

3. Source in your `init.lua`:
   ```lua
   require('zhar')
   ```

## Features

- ✅ **Bulgarian Autocomplete** - Full autocomplete for Bulgarian keywords
- ✅ **Error Diagnostics** - Real-time error detection
- ✅ **Hover Information** - Hover to see documentation
- ✅ **Go to Definition** - Navigate with `gd`
- ✅ **Code Actions** - Code actions with `<space>ca`

## Key Mappings

- `gd` - Go to definition
- `K` - Hover information
- `<C-k>` - Signature help
- `<space>rn` - Rename symbol
- `<space>ca` - Code actions
- `gr` - Find references
- `[d` / `]d` - Navigate diagnostics

## Example

```zhar
-- Type "не" and see autocomplete suggestions
нека x = 10
печат(x)
```

## Troubleshooting

If the language server doesn't start:

1. Check that `zhar_lsp` is in your PATH
2. Check Neovim LSP logs: `:LspLog`
3. Restart Neovim

