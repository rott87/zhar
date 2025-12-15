# Версионна политика - "Една истина"

**Версия:** 1.0  
**Дата:** 2025-12-15  
**Статус:** Официална политика

---

## 🎯 Принцип: "Една истина"

ЖАР използва **две независими версионни схеми** за ясно разделение между спецификацията и имплементацията:

1. **Language Specification v1.0** - Спецификация на езика (стабилна)
2. **Runtime/Toolchain v3.1.0** - Имплементация и tooling (еволюираща)

---

## 📜 Language Specification v1.0

### Какво е това?

**Language Specification v1.0** е официалната спецификация на езика ЖАР. Тя дефинира:
- Синтаксис и граматика
- Семантика на конструкциите
- Типова система
- Стандартна библиотека API
- Unicode политика

### Статус: ✅ Стабилна

- **Версия:** 1.0.0
- **Дата:** Декември 2025
- **Статус:** Завършена и стабилна
- **Локация:** `spec/v1.0/`

### Кога се променя?

- **MAJOR (1.x → 2.x)**: Breaking changes в езика (рядко, след дълго обсъждане)
- **MINOR (1.0 → 1.1)**: Нови features без breaking changes
- **PATCH (1.0.0 → 1.0.1)**: Корекции и уточнения

### Гаранции

- ✅ Всички runtime ядра (Rust, Python, C++, Go) следват спецификацията
- ✅ Backwards compatibility в рамките на major версия
- ✅ Ясна миграционна пътека при major версии

---

## ⚙️ Runtime/Toolchain v3.1.0

### Какво е това?

**Runtime/Toolchain v3.1.0** е версията на имплементацията и tooling-а:
- Runtime ядра (Rust, Python, C++, Go)
- CLI инструменти (`zhar`, `zpm`)
- LSP сървър
- Компилатори и оптимизатори
- Debuggers и profilers

### Статус: 🔄 Активна разработка

- **Текуща версия:** 3.1.0
- **Дата:** Декември 2025
- **Статус:** Стабилна, но еволюираща
- **Локация:** `pyproject.toml`, `Cargo.toml`, и др.

### Версионна схема

Следва [Semantic Versioning 2.0.0](https://semver.org/):

- **MAJOR (3.x → 4.x)**: Breaking changes в API/ABI
- **MINOR (3.1 → 3.2)**: Нови features, backwards compatible
- **PATCH (3.1.0 → 3.1.1)**: Bug fixes, backwards compatible

### Примери

```
3.1.0 → 3.1.1  # Bug fix
3.1.0 → 3.2.0  # Нов feature (backwards compatible)
3.1.0 → 4.0.0  # Breaking change
```

---

## 🔄 Release Channels

### Stable (Препоръчително за production)

**Статус:** ✅ Стабилна, тествана, production-ready

**Характеристики:**
- Пълна съвместимост с Language Spec v1.0
- Всички тестове минават
- Документация е актуална
- Security patches включени

**Версия формат:** `3.1.0`, `3.2.0`, `4.0.0`

**Използване:**
```bash
# Инсталация на stable версия
pip install zhar==3.1.0

# Или latest stable
pip install zhar
```

### Release Candidate (RC)

**Статус:** ⚠️ Почти готово, финални тестове

**Характеристики:**
- Feature complete
- API freeze
- Финални тестове и bug fixes
- Очаква се да стане stable след 1-2 седмици

**Версия формат:** `3.2.0-rc.1`, `3.2.0-rc.2`

**Използване:**
```bash
# Инсталация на RC
pip install zhar==3.2.0-rc.1
```

### Beta

**Статус:** ⚠️ Нови features, може да има бъгове

**Характеристики:**
- Нови features в активна разработка
- Може да има breaking changes
- Не е препоръчително за production
- Feedback е добре дошъл

**Версия формат:** `3.2.0-beta.1`, `3.2.0-beta.2`

**Използване:**
```bash
# Инсталация на beta
pip install zhar==3.2.0-beta.1
```

### Alpha

**Статус:** 🧪 Ранна разработка, експериментално

**Характеристики:**
- Експериментални features
- Може да има критични бъгове
- API може да се променя драстично
- **НЕ използвайте в production**

**Версия формат:** `3.2.0-alpha.1`, `3.2.0-alpha.2`

**Използване:**
```bash
# Инсталация на alpha (не препоръчително)
pip install zhar==3.2.0-alpha.1
```

---

## 📊 Матрица на съответствие

| Language Spec | Runtime/Toolchain | Статус | Описание |
|---------------|-------------------|--------|----------|
| v1.0 | v3.1.0 | ✅ Stable | Текуща stable версия |
| v1.0 | v3.2.0-beta | ⚠️ Beta | Нови features, съвместима със spec |
| v1.0 | v4.0.0-alpha | 🧪 Alpha | Breaking changes в разработка |

---

## 🎯 Какво означава "1.0" vs "3.x"?

### Language Specification v1.0

**"1.0" означава:** Езикът е стабилен и дефиниран.

- ✅ Синтаксисът е фиксиран
- ✅ Семантиката е документирана
- ✅ API на стандартната библиотека е стабилно
- ✅ Backwards compatibility е гарантирана

**Пример:**
```zhar
// Този код работи във всички runtime версии (3.1.0, 3.2.0, 4.0.0)
// защото следва Language Spec v1.0
нека x = 42
печат x
```

### Runtime/Toolchain v3.1.0

**"3.1.0" означава:** Имплементацията е на версия 3.1.0.

- ✅ Поддръжка на Language Spec v1.0
- ✅ Подобрена производителност
- ✅ Нови tooling features
- ✅ Bug fixes и оптимизации

**Пример:**
```bash
# Runtime v3.1.0 може да има нови CLI команди
zhar --version  # 3.1.0

# Но кодът остава съвместим със spec v1.0
```

---

## 🔄 Миграция между версии

### Language Spec: v1.0 → v2.0 (бъдещо)

Когато Language Spec се обнови до v2.0:
- Ще има ясна миграционна пътека
- Deprecation warnings за стари конструкции
- Migration guide в документацията
- Поддръжка на v1.0 за поне 1 година

### Runtime: v3.1.0 → v4.0.0

Когато Runtime се обнови до v4.0.0:
- Breaking changes ще бъдат документирани
- Deprecation warnings в v3.x
- Migration guide за API промени
- Поддръжка на v3.x за поне 6 месеца

---

## 📅 Release Schedule

### Stable Releases

- **Major (x.0.0)**: Когато има breaking changes (рядко)
- **Minor (x.y.0)**: Всеки 2-3 месеца (нови features)
- **Patch (x.y.z)**: При нужда (bug fixes, security)

### Pre-releases

- **RC**: 1-2 седмици преди stable
- **Beta**: 1-2 месеца преди stable
- **Alpha**: Постоянно (development)

---

## ✅ Best Practices

### За потребители

1. ✅ **Production**: Използвайте stable версии
2. ⚠️ **Testing**: Можете да тествате beta/rc
3. 🧪 **Development**: Alpha само за експерименти

### За разработчици

1. ✅ Следвайте Language Spec v1.0 при имплементация
2. ✅ Документирайте breaking changes
3. ✅ Предоставяйте migration guides
4. ✅ Поддържайте backwards compatibility

---

## 🔗 Референси

- [Language Specification v1.0](../spec/v1.0/README.md)
- [Semantic Versioning 2.0.0](https://semver.org/)
- [STABILITY_MATRIX.md](../STABILITY_MATRIX.md)
- [CHANGELOG.md](../CHANGELOG.md)

---

**ЖАР** – Българският програмен език 🇧🇬🔥

