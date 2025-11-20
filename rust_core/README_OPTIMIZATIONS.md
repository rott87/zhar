# 🚀 ЖАР Rust Core - Оптимизации

## ✅ Статус: 93.75% Завършено (15/16 задачи)

**Всички инструменти са инсталирани и готови за използване!**

## Бърз Старт

### Профилиране

```bash
cd rust_core
./scripts/profile_hot_spots.sh
```

### Benchmarks

```bash
# VM benchmarks
cargo bench --bench vm_benchmark

# Real-world scenarios
cargo bench --bench real_world_scenarios

# Всички benchmarks
./scripts/run_benchmarks.sh
```

## Инсталирани Инструменти ✅

- ✅ **cargo-flamegraph** - за визуализация
- ✅ **perf** - за performance анализ

## Документация

- **[OPTIMIZATION_README.md](docs/OPTIMIZATION_README.md)** - Пълен преглед
- **[FIRST_PROFILING_GUIDE.md](docs/FIRST_PROFILING_GUIDE.md)** - Ръководство за профилиране
- **[NEXT_STEPS.md](docs/NEXT_STEPS.md)** - Следващи стъпки

## Очаквани Подобрения

- 25-40% намаление на алокациите
- 10-20% по-бързо изпълнение на VM
- 80-95% намаление на FFI overhead
- 79% намаление на паметта за bytecode

---

**Готов за профилиране!** 🎉

