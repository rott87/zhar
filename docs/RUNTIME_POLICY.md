# ЖАР Runtime Policy v1.0

> **Дата на влизане в сила:** Декември 1, 2025  
> **Статус:** Официална политика

---

## 🎯 Официални Runtime Ядра

### Матрица на поддръжка

| Core | Статус | Препоръка | CI политика |
|------|--------|-----------|-------------|
| **Rust Core** | 🟢 **PRODUCTION** | ✅ За production използване | 🔴 Червено = блокира release |
| **Python Core** | 🔵 **REFERENCE** | ✅ За разработка и fallback | 🔴 Червено = блокира release |
| **C++ Core** | 🟡 **EXPERIMENTAL** | ⚠️ Само за тестване | 🟡 Allow-fail |
| **Go Core** | 🟡 **EXPERIMENTAL** | ⚠️ Само за тестване | 🟡 Allow-fail |

---

## 🏆 Rust Core (Official Production Runtime)

### Статус: `PRODUCTION`

**Rust Core е официалното production runtime на ЖАР.**

#### Гаранции:
- ✅ Пълна съвместимост с Language Specification v1.0
- ✅ Memory safety (без unsafe в публичен API)
- ✅ Unicode/кирилица поддръжка (UAX #31, NFC)
- ✅ Sandbox capabilities
- ✅ AOT компилация
- ✅ Performance оптимизации

#### Използване:
```bash
# Препоръчителен начин за production
zhar run --runtime=rust script.zhar

# Или чрез environment variable
export ZHAR_RUNTIME=rust
zhar run script.zhar
```

#### CI политика:
- **Всички тестове ТРЯБВА да минават**
- Червен CI = блокиран merge/release
- Benchmark регресии = блокиращи

---

## 🔵 Python Core (Reference Runtime)

### Статус: `REFERENCE`

**Python Core е референтната имплементация за разработка и тестване.**

#### Предназначение:
- ✅ Референс за езиковата спецификация
- ✅ Fallback когато Rust core не е наличен
- ✅ Бърз development цикъл
- ✅ Образователни цели

#### Използване:
```bash
# За разработка/тестване
zhar run --runtime=python script.zhar

# Default ако Rust core не е инсталиран
zhar run script.zhar
```

#### CI политика:
- Тестовете ТРЯБВА да минават
- Червен CI = блокиран merge/release
- Sync с Rust core е задължителен

---

## 🟡 C++ Core (Experimental)

### Статус: `EXPERIMENTAL`

**C++ Core е експериментално ядро за специфични native интеграции.**

#### Предупреждения:
- ⚠️ НЕ е препоръчително за production
- ⚠️ Може да има несъвместимости
- ⚠️ API може да се промени

#### Използване:
```bash
# Само за експерименти
zhar run --runtime=cpp script.zhar
```

#### CI политика:
- Маркирани като `allow-fail`
- Не блокират releases
- Поправките са с по-нисък приоритет

---

## 🟡 Go Core (Experimental)

### Статус: `EXPERIMENTAL`

**Go Core е експериментално ядро с фокус върху Unicode/кирилица.**

#### Предупреждения:
- ⚠️ НЕ е препоръчително за production
- ⚠️ Feature subset (не пълна имплементация)
- ⚠️ API може да се промени

#### CI политика:
- Маркирани като `allow-fail`
- Не блокират releases
- Unicode тестовете са с по-висок приоритет

---

## 📋 Сравнение на ядрата

| Feature | Rust | Python | C++ | Go |
|---------|------|--------|-----|-----|
| Production ready | ✅ | ⚠️ | ❌ | ❌ |
| Full spec compliance | ✅ | ✅ | ⚠️ | ⚠️ |
| Memory safety | ✅ | ✅ | ⚠️ | ✅ |
| Performance | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ | ⭐⭐ |
| AOT compilation | ✅ | ❌ | ⚠️ | ❌ |
| Sandbox | ✅ | ⚠️ | ⚠️ | ⚠️ |
| Unicode/Cyrillic | ✅ | ✅ | ⚠️ | ✅ |
| LSP integration | ✅ | ✅ | ❌ | ❌ |

---

## 🔄 Миграция между ядра

### От Python към Rust (препоръчително)

```bash
# Проверка за съвместимост
zhar check --runtime=rust script.zhar

# Изпълнение с Rust
zhar run --runtime=rust script.zhar

# Постоянна настройка
echo 'export ZHAR_RUNTIME=rust' >> ~/.bashrc
```

### Проверка на текущото ядро

```bash
zhar --runtime-info
# Output:
# Active Runtime: rust
# Version: 3.0.2
# Features: aot, sandbox, unicode
```

---

## 📅 Roadmap

### Q1 2026: Стабилизация
- [ ] Rust Core → 100% test coverage
- [ ] Python Core → Full sync с Rust
- [ ] C++/Go → Стабилни smoke tests

### Q2 2026: Консолидация
- [ ] C++/Go → Feature parity evaluation
- [ ] Решение за бъдещето на experimental cores

### Q3 2026: Финализация
- [ ] Един официален production runtime (Rust)
- [ ] Python като reference-only
- [ ] C++/Go → deprecated или community-maintained

---

## 📞 Контакт

За въпроси относно runtime политиката:
- GitHub Issues: `runtime-policy` label
- Email: runtime@zhar-lang.org

---

*Последна актуализация: Ноември 30, 2025*

