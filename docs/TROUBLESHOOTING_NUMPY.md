# 🔧 Troubleshooting: NumPy грешки

## Проблем: `'NoneType' object has no attribute 'ndarray'`

### Причина

Тази грешка възниква когато:
1. NumPy не е инсталиран
2. NumPy функция връща `None` вместо очаквана стойност
3. Обектът, който се опитва да се използва като NumPy array, е `None`

### Решение

#### 1. Инсталиране на NumPy

```bash
pip install numpy
```

#### 2. Проверка на инсталацията

```python
python3 -c "import numpy; print(numpy.__version__)"
```

#### 3. Проверка в ЖАР

```zhar
ако ИмаNumPy() тогава
    печат("NumPy е наличен!")
иначе
    печат("NumPy не е наличен!")
край
```

### Поправки в кода

Следните поправки са направени в ЖАР core:

1. **VM защита** (`core/vm.py`):
   - Проверка за None резултати от функции
   - По-ясни съобщения за грешки
   - Специална обработка на NumPy функции

2. **Kernels защита** (`core/rt/kernels.py`):
   - Проверка за NumPy наличност преди използване
   - Ясни съобщения за грешки

3. **FFI защита** (`core/native/ffi.py`):
   - Проверка за NumPy във всички функции
   - По-добро error handling

4. **ML модул** (`core/ml/__init__.py`):
   - Проверка за NumPy преди използване
   - Fallback механизми

### Примерни грешки и решения

#### Грешка 1: NumPy не е инсталиран

```
Runtime error: NumPy не е наличен. Инсталирайте с: pip install numpy
```

**Решение**: `pip install numpy`

#### Грешка 2: Функция връща None

```
Runtime error: NumPy функцията 'matmul' върна None. 
Възможно е NumPy да не е правилно инсталиран или функцията да не е налична.
```

**Решение**: Проверете инсталацията на NumPy и native backends

#### Грешка 3: AttributeError с ndarray

```
Runtime error: Грешка при извикване на 'forward': 
'NoneType' object has no attribute 'ndarray'. 
Възможно е NumPy да не е наличен или функцията да върне None.
```

**Решение**: Инсталирайте NumPy и проверете кода за None стойности

### Debugging

#### Проверка на NumPy в ЖАР

```zhar
печат("NumPy наличен: " + ИмаNumPy())

нека тест_вектор = Вектор(1, 2, 3)
печат("Тест вектор: " + тест_вектор)
```

#### Проверка в Python

```python
import sys
sys.path.insert(0, '.')
from core.vm import VM

vm = VM()
print("ИмаNumPy:", vm.builtins['ИмаNumPy']())
```

### Допълнителни ресурси

- **NumPy документация**: https://numpy.org/doc/
- **ЖАР документация**: `docs/`
- **Core модули**: `core/`

