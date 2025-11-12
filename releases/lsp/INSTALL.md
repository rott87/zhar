# ЖАР Language Server - Installation Guide

## Quick Start

### VS Code

1. **Install the extension:**
   ```bash
   cp -r releases/lsp/vscode ~/.vscode/extensions/zhar-language-server
   ```

2. **Install language server:**
   ```bash
   cp releases/lsp/zhar_lsp ~/.local/bin/
   chmod +x ~/.local/bin/zhar_lsp
   ```

3. **Restart VS Code**

### Neovim

1. **Install language server:**
   ```bash
   cp releases/lsp/zhar_lsp ~/.local/bin/
   chmod +x ~/.local/bin/zhar_lsp
   ```

2. **Add configuration:**
   ```bash
   mkdir -p ~/.config/nvim/lua
   cp releases/lsp/neovim/init.lua ~/.config/nvim/lua/zhar.lua
   ```

3. **Source in init.lua:**
   ```lua
   require('zhar')
   ```

## Features

- ✅ Bulgarian autocomplete (19 keywords + 10 functions)
- ✅ Error diagnostics
- ✅ Hover information
- ✅ Go to definition
- ✅ Semantic tokens

## Showcase

See `SHOWCASE.md` for complete examples and demonstrations.

## Troubleshooting

- **Language server not starting**: Check PATH for `zhar_lsp`
- **No autocomplete**: Check LSP logs in VS Code/Neovim
- **Errors**: See `SHOWCASE.md` for examples
