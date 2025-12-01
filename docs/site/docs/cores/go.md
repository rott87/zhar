# 🐹 Go Core

Експериментално Go ядро.

## Статус

🟠 **Experimental**

⚠️ В начален етап. Не е готово за използване.

## Цел

- Unicode поддръжка
- Конкурентност
- Прост deployment

## Структура

```
core/native/go/
└── core_go/
    ├── lexer/
    ├── parser/
    └── vm/
```

## CI Policy

Allow-fail - тестовете могат да фейлват без да блокират CI.

