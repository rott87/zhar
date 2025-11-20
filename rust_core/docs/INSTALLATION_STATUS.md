# Статус на Инсталация на Инструменти за Профилиране

## Дата: 2024

## Инструменти

### 1. cargo-flamegraph ✅

**Статус:** ✅ Инсталиран
**Версия:** flamegraph v0.6.10
**Локация:** `/home/ghost/.cargo/bin/cargo-flamegraph`

**Проверка:**
```bash
cargo-flamegraph --help
```

### 2. perf ✅

**Статус:** ✅ Инсталиран
**Версия:** perf version 6.17.8-300.fc43.x86_64
**Локация:** `/usr/bin/perf`

**Проверка:**
```bash
perf --version
```

## Системни Настройки

### perf_event_paranoid

**Текуща стойност:** 2

**Забележка:** Стойността 2 означава, че може да се нуждаеш от sudo права за perf. За по-добра производителност можеш да я намалиш.

**Промяна (временно):**
```bash
sudo sysctl kernel.perf_event_paranoid=-1
```

**Промяна (постоянно):**
```bash
echo "kernel.perf_event_paranoid=-1" | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

## Готовност за Профилиране

- [x] ✅ cargo-flamegraph инсталиран
- [x] ✅ perf инсталиран
- [ ] ⚠️  perf_event_paranoid настроен (опционално, но препоръчително)
- [ ] Benchmarks компилирани (ще се компилират автоматично)

## Следващи Стъпки

Всички инструменти са инсталирани! Можеш да започнеш профилирането:

```bash
cd rust_core
./scripts/profile_hot_spots.sh
```

**Забележка:** Ако perf изисква sudo права, може да се нуждаеш от:
```bash
sudo sysctl kernel.perf_event_paranoid=-1
```

