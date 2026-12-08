.PHONY: test asm vm

test:
	pytest -v

asm:
	python3 -m src.cli examples/stage5_vector10.asm build/program.bin --test

vm:
	python3 -m src.cli_vm build/program.bin build/dump.json 100:115
