# Security & Hardening (1.0-2α)
- Python bridge по подразбиране работи в **safe-mode** (allowlist на модули; denylist на опасни).
- Ruby/PHP bridge процесите стартират с **rlimits** (CPU/AS/NOFILE), записват stderr в `logs/bridges/*.log`.
- Конфигурация през ENV:
  - `ZHAR_PY_SAFE=0|1`, `ZHAR_PY_ALLOW`, `ZHAR_PY_DENY`
  - `ZHAR_BRIDGE_CPU_SECS`, `ZHAR_BRIDGE_MEM_MB`, `ZHAR_BRIDGE_OPEN_FILES`, `ZHAR_BRIDGE_TIMEOUT_SECS`, `ZHAR_BRIDGE_USER`
**Внимание:** Safe-mode не е пълна пясъчник изолация; за пълна изолация ползвайте контейнер/секюритен потребител.
