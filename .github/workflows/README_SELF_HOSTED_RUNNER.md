# Self-Hosted Runner Setup Guide

## 📋 Преглед

Този проект използва self-hosted runners за CI/CD. Това позволява:
- По-бързо изпълнение на тестове
- Контрол над средата
- По-добра производителност за benchmarks

## 🚀 Инсталация на Self-Hosted Runner

### Стъпка 1: Подготовка на машината

```bash
# Обновяване на системата
sudo apt update && sudo apt upgrade -y

# Инсталиране на необходимите инструменти
sudo apt install -y curl git build-essential

# Инсталиране на Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source ~/.cargo/env

# Инсталиране на Rust компоненти
rustup component add rustfmt clippy rust-src rust-analysis

# Инсталиране на cargo-criterion за benchmarks
cargo install cargo-criterion --locked
```

### Стъпка 2: Регистрация на Runner

1. Отидете в GitHub repository: `Settings` → `Actions` → `Runners`
2. Кликнете `New self-hosted runner`
3. Изберете операционна система (Linux)
4. Следвайте инструкциите:

```bash
# Създаване на директория
mkdir actions-runner && cd actions-runner

# Изтегляне на runner
curl -o actions-runner-linux-x64-2.311.0.tar.gz -L https://github.com/actions/runner/releases/download/v2.311.0/actions-runner-linux-x64-2.311.0.tar.gz

# Извличане
tar xzf ./actions-runner-linux-x64-2.311.0.tar.gz

# Конфигуриране (следвайте инструкциите от GitHub)
./config.sh --url https://github.com/YOUR_USERNAME/zhar --token YOUR_TOKEN

# Инсталиране като service
sudo ./svc.sh install

# Стартиране на service
sudo ./svc.sh start
```

### Стъпка 3: Проверка

```bash
# Проверка на статуса
sudo ./svc.sh status

# Проверка на логове
sudo journalctl -u actions.runner.* -f
```

## 🔧 Конфигурация

### Labels на Runner

Runner-ът трябва да има следните labels:
- `self-hosted`
- `ubuntu-latest` (или вашата ОС)
- `linux`

### Окружение

Runner-ът трябва да има:
- Rust toolchain (stable)
- Cargo кеш директория
- Достатъчно дисково пространство за builds

## 📊 Мониторинг

### Проверка на статуса

```bash
# Статус на runner
sudo systemctl status actions.runner.*

# Логове
sudo journalctl -u actions.runner.* -n 100
```

### Очистване на кеш

```bash
# Очистване на Cargo кеш
cargo clean
rm -rf ~/.cargo/registry/cache/*

# Очистване на target директории
find . -name target -type d -exec rm -rf {} +
```

## 🔒 Безопасност

### Best Practices

1. **Изолирайте runner-а**
   - Използвайте отделна машина или VM
   - Не изпълнявайте други задачи на същата машина

2. **Ограничете достъпа**
   - Използвайте firewall правила
   - Ограничете network достъпа

3. **Регулярни обновления**
   - Обновявайте runner software редовно
   - Обновявайте системата

4. **Мониторинг**
   - Проверявайте логове редовно
   - Настройте alerts за проблеми

## 🐛 Troubleshooting

### Runner не се свързва

```bash
# Проверка на network
ping github.com

# Проверка на runner статус
sudo systemctl status actions.runner.*

# Рестартиране
sudo ./svc.sh stop
sudo ./svc.sh start
```

### Build failures

```bash
# Проверка на Rust версия
rustc --version
cargo --version

# Проверка на дисково пространство
df -h

# Очистване и rebuild
cargo clean
cargo build
```

### Permission issues

```bash
# Проверка на permissions
ls -la ~/.cargo
ls -la rust_core/target

# Поправка на permissions
chmod -R u+w ~/.cargo
chmod -R u+w rust_core/target
```

## 📝 Допълнителни ресурси

- [GitHub Actions Self-Hosted Runners](https://docs.github.com/en/actions/hosting-your-own-runners)
- [Runner Installation](https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners/adding-self-hosted-runners)
- [Runner Security](https://docs.github.com/en/actions/hosting-your-own-runners/about-self-hosted-runners#self-hosted-runner-security)

