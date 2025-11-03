# Bridges Guide
## Python (safe-mode)
- `PythonВикай("math.sqrt", [16])` — OK
- Забранени по подразбиране: `os`, `subprocess`, `socket`, ...
- ENV: `ZHAR_PY_SAFE=0|1`, `ZHAR_PY_ALLOW="json,math"`, `ZHAR_PY_DENY="os"`
## Ruby/PHP
- Работят в отделен процес; stderr -> `logs/bridges/{ruby,php}.log`
- Таймаут по подразбиране: `ZHAR_BRIDGE_TIMEOUT_SECS=10`
- RLIMIT-и: `ZHAR_BRIDGE_CPU_SECS=3`, `ZHAR_BRIDGE_MEM_MB=256`, `ZHAR_BRIDGE_OPEN_FILES=256`
- Понижаване на привилегии: `ZHAR_BRIDGE_USER=zhar_sandbox` (ако съществува системен потребител)
