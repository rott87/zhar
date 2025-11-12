# ЖАР Language Server - VS Code Extension

VS Code extension for ЖАР programming language with full LSP support and Bulgarian autocomplete.

## Features

- ✅ **Bulgarian Autocomplete** - Full autocomplete support for Bulgarian keywords and functions
- ✅ **Syntax Highlighting** - Syntax highlighting for ЖАР code
- ✅ **Error Diagnostics** - Real-time error detection and reporting
- ✅ **Hover Information** - Hover to see documentation
- ✅ **Go to Definition** - Navigate to symbol definitions
- ✅ **Semantic Tokens** - Enhanced syntax highlighting

## Installation

1. Copy the extension to your VS Code extensions directory:
   ```bash
   cp -r releases/lsp/vscode ~/.vscode/extensions/zhar-language-server
   ```

2. Copy the language server binary:
   ```bash
   cp releases/lsp/zhar_lsp ~/.local/bin/
   chmod +x ~/.local/bin/zhar_lsp
   ```

3. Restart VS Code

## Configuration

Set the language server path in VS Code settings:

```json
{
  "zhar.languageServerPath": "zhar_lsp"
}
```

Or use absolute path:
```json
{
  "zhar.languageServerPath": "/path/to/zhar_lsp"
}
```

## Usage

Open any `.zhar` file and start coding! The language server will automatically provide:

- Autocomplete for Bulgarian keywords (`ако`, `функция`, `нека`, etc.)
- Autocomplete for built-in functions (`печат`, `вход`, `дължина`, etc.)
- Error diagnostics
- Hover documentation

## Example

```zhar
// Type "не" and see autocomplete suggestions
нека x = 10
печат(x)
```

## Troubleshooting

If the language server doesn't start:

1. Check that `zhar_lsp` is in your PATH
2. Check VS Code output panel for errors
3. Restart the server: `Ctrl+Shift+P` → "ЖАР: Restart Server"

