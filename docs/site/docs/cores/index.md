# 🔧 Runtime ядра

ЖАР има няколко runtime ядра за различни нужди.

## Runtime Policy

| Ядро | Статус | CI Policy | Препоръчително |
|------|--------|-----------|----------------|
| **Rust** | 🟢 Production | Blocking | ✅ За продукция |
| **Python** | 🔵 Reference | Warning | ✅ За обучение |
| **C++** | 🟠 Experimental | Allow-fail | ⚠️ Тестово |
| **Go** | 🟠 Experimental | Allow-fail | ⚠️ Тестово |

## Избор на ядро

```bash
# По подразбиране (Rust)
zhar run script.zhar

# Изрично избор
zhar --runtime=rust run script.zhar
zhar --runtime=python run script.zhar
```

## Документация

- [Rust Core](rust.md) - Производително ядро
- [Python Core](python.md) - Референтно ядро
- [C++ Core](cpp.md) - Експериментално
- [Go Core](go.md) - Експериментално

