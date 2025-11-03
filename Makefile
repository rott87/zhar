.PHONY: examples test-examples
examples:
	@echo "Списък примери:" && ls -1 examples/ex*.zhar

test-examples:
	@bash tools/run_examples.sh
