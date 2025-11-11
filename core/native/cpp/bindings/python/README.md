# ЖАР v3 Python Bindings

Safe Python wrapper над C ABI чрез ctypes.

## Използване

```python
from zhar_v3 import Compiler, version

print(f"Zhar v3 version: {version()}")

compiler = Compiler()
try:
    program = compiler.compile("1 + 2")
    program.execute()
    print("Execution successful!")
except CompileError as e:
    print(f"Compilation error: {e}")
```

## Зависимости

- `libzhar_core_v3.so` трябва да е в `LD_LIBRARY_PATH` или в същата директория
- Python 3.6+
