# ⚡ C++ Core

Експериментално C++ ядро.

## Статус

🟠 **Experimental**

⚠️ В процес на разработка. Не е препоръчително за продукция.

## Цел

- Максимална производителност
- WebAssembly компилация
- Ниско ниво на контрол

## Инсталация

```bash
cd core/native/cpp
mkdir build && cd build
cmake ..
make
```

## Структура

```
core/native/cpp/
├── frontend/      # Lexer, Parser
├── backend/       # VM, Codegen
├── ir/            # Intermediate Representation
└── v3/            # V3 архитектура
```

## CI Policy

Allow-fail - тестовете могат да фейлват без да блокират CI.

