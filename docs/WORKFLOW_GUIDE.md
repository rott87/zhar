# Поток и дисциплина - Ръководство

## Branching Strategy

### Trunk-based Development

Проектът използва **trunk-based development** с кратки feature клонове:

1. **Main branch**: Стабилна версия, винаги deployable
2. **Feature branches**: Кратки клонове за нови функционалности
3. **Naming**: `feature/кратко-описание` или `fix/кратко-описание`

### Правила за Branching

- ✅ Feature клонове се сливат в `main` след PR review
- ✅ Клоновете се изтриват след merge
- ✅ Максимална дължина на feature клон: 1-2 дни работа
- ❌ Дългосрочни feature клонове не се допускат

## Pull Request Template

Всички PR трябва да следват template в `.github/pull_request_template.md`:

### Задължителни секции:

1. **Какво (What)**: Какво прави този PR
2. **Защо (Why)**: Защо е необходим
3. **Как (How)**: Как е имплементирано
4. **Тествано (Tested)**: Как е тествано

### Checklist:

- [ ] Unit тестове добавени/актуализирани
- [ ] Integration тестове добавени/актуализирани
- [ ] Manual тестване извършено
- [ ] Покритието на тестове е ≥ 70% за unit тестове
- [ ] Покритието на critical paths е ≥ 90%
- [ ] Няма критични проблеми от статичен анализ
- [ ] Няма високи проблеми от статичен анализ
- [ ] DoD критериите са изпълнени

## Code Owners

Критични директории изискват **двоен преглед** (виж `.github/CODEOWNERS`):

### Критични модули (двоен преглед):

- `/core/vm.py` - Virtual Machine
- `/core/parser.py` - Parser
- `/core/compiler_bc.py` - Compiler
- `/rust_core/src/lib.rs` - Rust Core
- `/core/bridges/security.py` - Security

### Правила:

- Критични модули изискват approval от 2 code owners
- Останалите модули изискват approval от 1 code owner
- Security критични модули изискват approval от security team

## Feature Flags

Всички рискови оптимизации минават през **feature flags**:

### Регистриране на Feature Flag

```python
from zhar_lib import get_feature_flag_manager

manager = get_feature_flag_manager()
flag = manager.register_flag(
    name="optimized_vm",
    description="Оптимизирана VM версия",
    canary_percentage=0.05,  # 5% canary
    rollback_threshold=0.1,  # 10% error rate за rollback
)
```

### Използване на Feature Flag

```python
from zhar_lib import is_feature_enabled

if is_feature_enabled("optimized_vm"):
    # Нова оптимизирана версия
    result = optimized_vm.run(code)
else:
    # Стара версия
    result = standard_vm.run(code)
```

### Canary Deployment

```python
from zhar_lib import CanaryDeployment, CanaryConfig

config = CanaryConfig(
    flag_name="optimized_vm",
    canary_percentage=0.05,  # 5% трафик
    rollback_threshold=0.1,  # 10% error rate
    min_requests=100,  # Минимум 100 заявки
)

canary = CanaryDeployment(config)
canary.start()

# Проверка на статус
status = canary.get_status()
if status["should_rollback"]:
    canary.stop()
```

### Декоратор за Canary

```python
from zhar_lib import canary_deployment

@canary_deployment("optimized_vm", canary_percentage=0.05)
def optimized_function():
    # Нова оптимизирана версия
    pass
```

### Auto-rollback

Системата автоматично прави rollback при:
- Error rate > threshold (по подразбиране 10%)
- Минимум 100 заявки за оценка
- Проверка на всеки 60 секунди

```python
from zhar_lib import get_feature_flag_manager

manager = get_feature_flag_manager()

# Регистриране на rollback callback
def rollback_handler(flag_name):
    print(f"Rollback triggered for {flag_name}")

manager.register_rollback_callback("optimized_vm", rollback_handler)
```

## Workflow

### 1. Създаване на Feature Branch

```bash
git checkout -b feature/new-optimization
```

### 2. Разработка

- Писане на код
- Добавяне на тестове
- Проверка на DoD критерии

### 3. Създаване на PR

- Попълване на PR template
- Добавяне на reviewers (code owners)
- Очакване на approval

### 4. Feature Flag (ако е необходимо)

- Регистриране на feature flag
- Настройка на canary deployment
- Мониторинг на метрики

### 5. Merge

- След approval от code owners
- След преминаване на всички checks
- Автоматично изтриване на branch

## Best Practices

1. **Кратки feature branches**: Максимум 1-2 дни работа
2. **PR template**: Винаги попълвай всички секции
3. **Code review**: Изчаквай approval от code owners
4. **Feature flags**: Използвай за рискови промени
5. **Canary deployment**: Стартирай с 5-10% трафик
6. **Мониторинг**: Следете метриките при canary
7. **Auto-rollback**: Настройте thresholds правилно

## Примерен Workflow

```python
# 1. Регистриране на feature flag
from zhar_lib import get_feature_flag_manager

manager = get_feature_flag_manager()
flag = manager.register_flag(
    name="new_optimization",
    description="Нова оптимизация",
    canary_percentage=0.05,
)

# 2. Canary deployment
from zhar_lib import CanaryDeployment, CanaryConfig

config = CanaryConfig(
    flag_name="new_optimization",
    canary_percentage=0.05,
)
canary = CanaryDeployment(config)
canary.start()

# 3. Използване в код
from zhar_lib import is_feature_enabled, record_canary_metric

if is_feature_enabled("new_optimization"):
    try:
        result = new_optimized_code()
        record_canary_metric("new_optimization", success=True)
    except Exception as e:
        record_canary_metric("new_optimization", success=False)
        result = old_code()
else:
    result = old_code()

# 4. Проверка на статус
status = canary.get_status()
if status["should_rollback"]:
    canary.stop()
```

## Интеграция в CI/CD

PR checks автоматично проверяват:
- PR template е попълнен
- CODEOWNERS файл съществува
- DoD критериите са изпълнени

Виж `.github/workflows/pr-checks.yml` за детайли.

