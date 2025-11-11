# Makefile за отделна компилация на стандартната библиотека
# Версия: 2.2.11

.PHONY: all build release clean test abi-v1 abi-v2 abi-all docs

# По подразбиране компилира всички ABI версии
all: abi-all

# Компилация с debug символи
build:
	cargo build

# Компилация с оптимизации
release:
	cargo build --release

# Компилация само с ABI v1
abi-v1:
	cargo build --release --features abi-v1

# Компилация само с ABI v2
abi-v2:
	cargo build --release --features abi-v2

# Компилация с всички ABI версии
abi-all:
	cargo build --release --features abi-v1,abi-v2

# Тестове
test:
	cargo test

# Документация
docs:
	cargo doc --no-deps --open

# Почистване
clean:
	cargo clean

# Инсталация (локална)
install:
	cargo install --path .

# Проверка на версиите
check-versions:
	@echo "Проверка на ABI версиите..."
	@echo "ABI v1:"
	@grep -r "ZHAR_STD_FFI_ABI_V1" std/ffi/v1/ || true
	@echo "ABI v2:"
	@grep -r "ZHAR_STD_FFI_ABI_V2" std/ffi/v2/ || true

# Показване на информация
info:
	@echo "ЖАР Standard Library Build System"
	@echo "Версия: 2.2.11"
	@echo ""
	@echo "Достъпни команди:"
	@echo "  make build      - Debug компилация"
	@echo "  make release    - Release компилация"
	@echo "  make abi-v1     - Компилация с ABI v1"
	@echo "  make abi-v2     - Компилация с ABI v2"
	@echo "  make abi-all    - Компилация с всички ABI версии"
	@echo "  make test       - Тестове"
	@echo "  make docs       - Документация"
	@echo "  make clean      - Почистване"
	@echo "  make check-versions - Проверка на ABI версиите"

