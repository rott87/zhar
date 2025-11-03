.PHONY: examples test-examples bridges-test
examples:
	@echo "Основни примери:" && ls -1 examples/basic/ex*.zhar
	@echo "Bridge примери:" && ls -1 examples/bridges/test_*.zhar

test-examples:
	@bash tools/run_examples.sh

bridges-test:
	@echo "Тестване на Bridge API..."
	@python -m cli.zhar run examples/bridges/test_new_names.zhar
	@python -m cli.zhar run examples/bridges/test_bridge_basic.zhar
