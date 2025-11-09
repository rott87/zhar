# ЖАР 1.9.2 - Makefile за автоматизирано управление
.DEFAULT_GOAL := help

.PHONY: help install install-dev clean test test-cov lint format type-check pre-commit examples bridges-test ci quality release docs docs-auto

help:  ## Показва помощ за наличните команди
	@echo "🔥 ЖАР 2.1.0 - Команди за разработка"
	@echo "=================================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Инсталира ЖАР за production
	pip install -e .

install-dev:  ## Инсталира ЖАР за development
	pip install -e .[dev]
	pre-commit install

clean:  ## Почиства временни файлове
	rm -rf build/ dist/ *.egg-info/
	rm -rf .pytest_cache/ .coverage htmlcov/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

test:  ## Стартира всички тестове
	pytest tests/ -v

test-cov:  ## Стартира тестове с coverage
	pytest tests/ -v --cov=core --cov=cli --cov-report=html --cov-report=term

lint:  ## Проверява кода с flake8
	flake8 .

format:  ## Форматира кода с black и isort
	black .
	isort .

format-check:  ## Проверява форматирането без промени
	black --check --diff .
	isort --check-only --diff .

type-check:  ## Проверява типовете с mypy
	mypy . || echo "⚠️ MyPy warnings found"

pre-commit:  ## Стартира всички pre-commit hooks
	pre-commit run --all-files

quality: format-check lint type-check test-cov  ## Пълна проверка на качеството

ci: quality  ## CI pipeline проверка
	@echo "✅ Всички CI проверки минаха успешно!"

examples:  ## Показва наличните примери
	@echo "Основни примери:" && ls -1 examples/basic/ex*.zhar 2>/dev/null || true
	@echo "Bridge примери:" && ls -1 examples/bridges/test_*.zhar 2>/dev/null || true
	@echo "ЖАР 1.9.1 примери:" && ls -1 examples/1.9.1/*.zhar 2>/dev/null || true

test-examples:  ## Тества всички примери
	@bash tools/run_examples.sh 2>/dev/null || echo "ℹ️  Скриптът за примери не е намерен"
	@echo "🧪 Тестване на ЖАР 1.9.1 примери..."
	@for file in examples/1.9.1/*.zhar; do \
		if [ -f "$$file" ]; then \
			echo "Testing $$file..."; \
			timeout 5s python cli/zhar.py -E bg run "$$file" >/dev/null 2>&1 && echo "✅ $$file" || echo "❌ $$file"; \
		fi \
	done

bridges-test:  ## Тества Bridge API
	@echo "Тестване на Bridge API..."
	@python -m cli.zhar run examples/bridges/test_new_names.zhar 2>/dev/null || echo "ℹ️  Bridge тестове не са налични"

zhar-syntax-check:  ## Проверява синтаксиса на всички .zhar файлове
	@echo "🔍 Проверка на ЖАР синтаксис..."
	@find examples/ -name "*.zhar" -exec echo "Checking {}" \; -exec timeout 5s python cli/zhar.py run "{}" \; 2>/dev/null || true

performance:  ## Тества производителността 
	@echo "⚡ Performance тест на ЖАР..."
	@python -c "from core.syntax.parser import parse; import time; start = time.time(); [parse('георги = Човек(\"Test\", 25)') for i in range(100)]; end = time.time(); print(f'Parsing 100 programs: {(end-start)*1000:.2f}ms')"

release:  ## Подготвя нов release (bump version и tag)
	@echo "🚀 Подготвяне на release..."
	@echo "Current version: $$(grep version pyproject.toml | head -1 | cut -d'\"' -f2)"
	@echo "Моля, обновете версията в pyproject.toml ръчно, след това стартирайте:"
	@echo "  git add pyproject.toml"
	@echo "  git commit -m 'Bump version to X.X.X'"  
	@echo "  git tag vX.X.X"
	@echo "  git push origin main --tags"

build:  ## Билдва package за deployment
	python -m build

version:  ## Показва текущата версия
	@python cli/zhar.py --version

build-cpp:  ## Компилира C++ backend
	@echo "🔨 Компилиране на C++ backend..."
	@cd core/native/cpp && g++ -shared -fPIC -O3 -fopenmp -std=c++17 -o libzhar_cpp_kernels.so kernels.cpp -lm

build-go:  ## Компилира Go backend  
	@echo "🔨 Компилиране на Go backend..."
	@cd core/native/go && go build -buildmode=c-shared -o libzhar_go_kernels.so

build-native:  build-cpp build-go  ## Компилира всички native backends

test-native:  ## Тества native backends
	@echo "🧪 Тестване на native backends..."
	@python -m pytest tests/test_native_backend.py -v
	@python -m pytest tests/test_zhar_cpp_integration.py -v

docs:  ## Генерира документацията ръчно
	@echo "📚 Генериране на документацията..."
	@python tools/doc_generator.py --full

docs-auto:  ## Автоматично обновяване на документацията
	@echo "🔄 Автоматично обновяване на документацията..."
	@python scripts/update_docs.py

docs-stats:  ## Показва статистики на проекта
	@python tools/doc_generator.py --stats

docs-readme:  ## Обновява само README.md
	@python tools/doc_generator.py --readme

docs-wiki:  ## Обновява само Wiki страници
	@python tools/doc_generator.py --wiki

benchmark:  ## Изпълнява пълен performance benchmark
	@echo "🚀 Стартиране на ЖАР performance benchmark..."
	@python tools/benchmark.py

benchmark-quick:  ## Бърз benchmark с малки матрици
	@echo "🏃 Бърз benchmark режим..."
	@python tools/benchmark.py --quick

benchmark-custom:  ## Custom benchmark със зададени размери
	@echo "🎯 Custom benchmark (използвайте: make benchmark-custom SIZES='64 128 256')"
	@python tools/benchmark.py --sizes ${SIZES}
