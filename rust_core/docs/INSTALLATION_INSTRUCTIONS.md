# Инструкции за Инсталация на Инструменти за Профилиране

## Преглед

За да извършиш профилиране на ЖАР Rust Core, трябва да инсталираш два инструмента:
1. `cargo-flamegraph` - за визуализация на call stack
2. `perf` - за записване на performance данни

## Статус

✅ **cargo-flamegraph** - Инсталиран успешно

❌ **perf** - Изисква sudo права за инсталация

## Инсталация

### 1. cargo-flamegraph ✅

**Статус:** Инсталиран

**Проверка:**
```bash
cargo-flamegraph --help
```

### 2. perf ❌

**Статус:** Не е инсталиран (изисква sudo права)

**Инсталация за Fedora/RHEL:**
```bash
sudo dnf install perf
```

**Инсталация за Ubuntu/Debian:**
```bash
sudo apt install linux-perf
```

**Проверка:**
```bash
perf --version
```

### 3. Настройка на perf_event_paranoid

**Текуща стойност:** 2

**Забележка:** Стойността 2 означава, че може да се нуждаеш от sudo права за perf.

**Промяна (временно):**
```bash
sudo sysctl kernel.perf_event_paranoid=-1
```

**Промяна (постоянно):**
```bash
echo "kernel.perf_event_paranoid=-1" | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

## Автоматизирана Проверка

Изпълни скрипта за проверка на статуса:

```bash
cd rust_core
./scripts/install_profiling_tools.sh
```

## След Инсталация

След като всички инструменти са инсталирани:

```bash
cd rust_core
./scripts/profile_hot_spots.sh
```

## Алтернативи

Ако не можеш да инсталираш perf, можеш да използваш само flamegraph:

```bash
cargo flamegraph --bench real_world_scenarios
```

Flamegraph ще работи, но може да има ограничения без perf.

## Troubleshooting

### "perf_event_paranoid" грешка

**Решение:**
```bash
sudo sysctl kernel.perf_event_paranoid=-1
```

### "perf не е намерен"

**Решение:**
- Инсталирай perf пакета за твоя OS
- Провери дали е в PATH: `which perf`

### "cargo-flamegraph не работи"

**Решение:**
- Провери инсталацията: `cargo install flamegraph`
- Провери PATH: `echo $PATH | grep cargo`

