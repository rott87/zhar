# 🔌 API Reference

Програмни интерфейси за интеграция с ЖАР.

## Съдържание

| API | Описание |
|-----|----------|
| [LSP](lsp.md) | Language Server Protocol |
| [FFI](ffi.md) | Foreign Function Interface |
| [Python Bridge](python-bridge.md) | Python интеграция |
| [Rust Bridge](rust-bridge.md) | Rust интеграция |

## LSP

```json
{
  "languageId": "zhar",
  "serverPath": "zhar_lsp"
}
```

## Embedding

```python
from zhar import Runtime

runtime = Runtime()
result = runtime.execute('печат "Здравей!"')
```

