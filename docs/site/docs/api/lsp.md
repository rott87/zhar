# LSP API

Language Server Protocol за ЖАР.

## Версия

v2.3.0

## Capabilities

| Feature | Поддръжка |
|---------|-----------|
| Completion | ✅ |
| Hover | ✅ |
| Go to Definition | ✅ |
| Find References | ✅ |
| Rename | ✅ |
| Formatting | ✅ |
| Diagnostics | ✅ |
| Code Actions | ✅ |
| Semantic Tokens | ✅ |

## Инсталация

```bash
cd lsp
cargo build --release
```

## VS Code

```json
{
  "zhar.languageServerPath": "zhar_lsp"
}
```

## Neovim

```lua
nvim_lsp.zhar_lsp.setup({
  cmd = { 'zhar_lsp' }
})
```

