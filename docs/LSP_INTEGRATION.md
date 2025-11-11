# LSP/IDE интеграция за ЖАР

**Версия:** 2.2.3  
**Дата:** ноември 2025

Пълно ръководство за LSP/IDE интеграция с syntax tokens и diagnostics на български.

---

## 📋 Преглед

LSP/IDE слой предоставя:
- **Syntax tokens** от парсера за semantic highlighting
- **Diagnostics** на български с контекстни съобщения
- **Реално време** актуализация при промени в документите
- **Интеграция** с Python парсера чрез bridge скрипт

---

## 🏗️ Архитектура

### Компоненти

1. **LSP Server** (`lsp/src/server.rs`)
   - Основен LSP сървър с tower_lsp
   - Поддръжка за textDocument/semanticTokens
   - Поддръжка за textDocument/publishDiagnostics

2. **Diagnostics Handler** (`lsp/src/diagnostics.rs`)
   - Генерира diagnostics от парсер грешки
   - Конвертира към LSP Diagnostic формат
   - Поддръжка за български съобщения

3. **Semantic Tokens Handler** (`lsp/src/semantic_tokens.rs`)
   - Генерира semantic tokens от парсер токени
   - Конвертира към LSP SemanticToken формат
   - Delta encoding за оптимизация

4. **Parser Bridge** (`lsp/src/parser_bridge.rs`)
   - Bridge към Python парсера
   - Извиква `parse_for_lsp.py` скрипт
   - Конвертира JSON резултати към Rust структури

5. **Python Parser Script** (`lsp/scripts/parse_for_lsp.py`)
   - Парсира ЖАР код
   - Генерира tokens и errors в JSON формат
   - Интегрира се с Python парсера

---

## 🚀 Използване

### Build на LSP сървъра

```bash
cd lsp
cargo build --release
```

### Стартиране на LSP сървъра

```bash
./target/release/zhar_lsp
```

### Интеграция с VS Code

1. Създай VS Code extension
2. Конфигурирай LSP клиент
3. Стартирай LSP сървъра

### Интеграция с други редактори

LSP сървърът е съвместим с всеки LSP клиент:
- Vim/Neovim (nvim-lspconfig)
- Emacs (lsp-mode)
- Sublime Text (LSP package)
- И други...

---

## 📝 Endpoints

### textDocument/semanticTokens/full

Генерира semantic tokens за целия документ.

**Request:**
```json
{
  "textDocument": {
    "uri": "file:///path/to/file.zhar"
  }
}
```

**Response:**
```json
{
  "data": [0, 0, 5, 0, 0, 0, 6, 3, 0, 0, ...]
}
```

### textDocument/publishDiagnostics

Публикува diagnostics към клиента.

**Notification:**
```json
{
  "uri": "file:///path/to/file.zhar",
  "diagnostics": [
    {
      "range": {
        "start": {"line": 0, "character": 0},
        "end": {"line": 0, "character": 5}
      },
      "severity": 1,
      "code": "PARSE_ERROR",
      "source": "ЖАР парсер",
      "message": "Неочакван токен: очаквах '=', получих 'IDENT'('x')"
    }
  ]
}
```

---

## 🔧 Конфигурация

### Semantic Tokens Legend

```rust
SemanticTokensLegend {
    token_types: vec![
        SemanticTokenType::KEYWORD,
        SemanticTokenType::STRING,
        SemanticTokenType::NUMBER,
        SemanticTokenType::VARIABLE,
        SemanticTokenType::OPERATOR,
        SemanticTokenType::COMMENT,
        SemanticTokenType::TYPE,
        SemanticTokenType::FUNCTION,
    ],
    token_modifiers: vec![SemanticTokenModifier::READONLY],
}
```

### Diagnostics Source

Всички diagnostics имат source: `"ЖАР парсер"` и използват български съобщения.

---

## 🐛 Troubleshooting

### LSP сървърът не стартира

**Проблем:** Грешка при стартиране
**Решение:** Проверете дали Python 3 е инсталиран и `parse_for_lsp.py` е достъпен

### Diagnostics не се показват

**Проблем:** Няма diagnostics в редактора
**Решение:** Проверете дали парсерът работи правилно и връща грешки

### Semantic tokens не работят

**Проблем:** Няма syntax highlighting
**Решение:** Проверете дали клиентът поддържа semantic tokens и legend е правилно конфигуриран

---

## 📚 Референции

- [LSP Specification](https://microsoft.github.io/language-server-protocol/)
- [tower-lsp Documentation](https://docs.rs/tower-lsp/)
- [Semantic Tokens Proposal](https://github.com/microsoft/vscode-extension-samples/tree/main/semantic-tokens-sample)

---

**🇧🇬 LSP/IDE интеграция - ускорява приемането и намалява шум в редакторите! 🇧🇬**

