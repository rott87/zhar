# Golden Tests за Go Ядро

## 📋 Преглед

Golden тестовете за Go ядрото тестват IR модули и сравняват резултатите с очаквани стойности. Те служат за regression testing и гарантират че VM работи правилно след промени.

## 📁 Структура

```
golden/
├── golden_test.go          # Golden тестове
├── README.md               # Тази документация
└── *.json                  # Golden test case файлове
└── *_ir.json              # IR модули за тестовете
```

## 🎯 Цели

### ✅ Постигнати
- ✅ Golden тестове за основни операции
- ✅ Performance тестове (< 1s)
- ✅ Автоматично създаване на golden файлове

### 📊 Статистика

**Golden тестове:**
- Минимум: 5 теста
- Текущо: 5 теста ✅

**Performance:**
- Execute: < 1.0s

## 🚀 Изпълнение

### Всички golden тестове
```bash
cd core/native/go/core_go
go test ./golden -v
```

### Само performance тестове
```bash
go test ./golden -v -run TestGoldenTestPerformance
```

### Генериране на нови golden файлове
```bash
go test ./golden -v -run TestGoldenTests
```

## 📝 Добавяне на нови golden тестове

### Автоматично
Тестовете автоматично създават golden файлове ако не съществуват.

### Ръчно
1. Създай IR модул в `createGoldenTestCases()`
2. Добави тест case с очакван резултат
3. Стартирай тестовете за да се създаде golden файл

## 🔍 Test Cases

### Текущи тестове

1. **simple_arithmetic** - Проста аритметика (10 + 20 = 30)
2. **conditional_true** - Условно изпълнение (true case)
3. **conditional_false** - Условно изпълнение (false case)
4. **function_call** - Function calls (add10(5) = 15)
5. **complex_arithmetic** - Комплексна аритметика ((10+20)*5 = 150)

## 📚 Допълнителна информация

- [Golden Tests Guide](../../../tests/golden/README.md)
- [IR Documentation](../ir/README.md)
- [VM Documentation](../vm/README.md)

---

**Последна актуализация:** 2025-01-XX





