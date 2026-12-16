PYTHON ?= python3
ROOT_DIR := $(abspath ../..)
TMP_DIR ?= /tmp
SOURCE ?= src/prac_3/examples/reference.asm
OUTPUT ?= $(TMP_DIR)/prac3.bin
DUMP ?= $(TMP_DIR)/prac3.csv
RANGE ?= 0:1
TEST_FLAG = $(if $(TEST),--test,)

.PHONY: help test assemble run reference reference-test copy-array rotate
.PHONY: vector-1 vector-2 vector-3 vector-run vectors clean

help:
	@printf '%s\n' \
	  'test          Run the prac_3 unit tests' \
	  'assemble      Assemble SOURCE to OUTPUT; TEST=1 prints fields and bytes' \
	  'run           Assemble SOURCE, then execute it into DUMP over RANGE' \
	  'reference     Assemble and execute the four reference instructions' \
	  'reference-test Show fields and bytes for reference instructions' \
	  'copy-array    Run the memory-copy example and print its CSV' \
	  'rotate        Run the rotate-left example and print its CSV' \
	  'vectors       Run all three vector examples and compare expected CSV' \
	  'clean         Remove generated prac_3 files from TMP_DIR'

test:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m unittest discover -s tests/prac_3 -v

assemble:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.main "$(SOURCE)" "$(OUTPUT)" $(TEST_FLAG)

run: assemble
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.interpreter_main "$(OUTPUT)" "$(DUMP)" "$(RANGE)"

reference:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.main src/prac_3/examples/reference.asm "$(TMP_DIR)/prac3-reference.bin"
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.interpreter_main "$(TMP_DIR)/prac3-reference.bin" "$(TMP_DIR)/prac3-reference.csv" 0:1
	cat "$(TMP_DIR)/prac3-reference.csv"

reference-test:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.main src/prac_3/examples/reference.asm "$(TMP_DIR)/prac3-reference.bin" --test

copy-array:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.main src/prac_3/examples/copy_array.asm "$(TMP_DIR)/prac3-copy.bin"
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.interpreter_main "$(TMP_DIR)/prac3-copy.bin" "$(TMP_DIR)/prac3-copy.csv" 20:22
	cat "$(TMP_DIR)/prac3-copy.csv"

rotate:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.main src/prac_3/examples/rotate_test.asm "$(TMP_DIR)/prac3-rotate.bin"
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.interpreter_main "$(TMP_DIR)/prac3-rotate.bin" "$(TMP_DIR)/prac3-rotate.csv" 20:20
	cat "$(TMP_DIR)/prac3-rotate.csv"

vector-1 vector-2 vector-3:
	@$(MAKE) --no-print-directory vector-run CASE=$(@:vector-%=%)

vector-run:
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.main src/prac_3/examples/vector_case_$(CASE).asm "$(TMP_DIR)/prac3-vector-$(CASE).bin"
	cd "$(ROOT_DIR)" && PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -m src.prac_3.interpreter_main "$(TMP_DIR)/prac3-vector-$(CASE).bin" "$(TMP_DIR)/prac3-vector-$(CASE).csv" 200:204
	cd "$(ROOT_DIR)" && cmp src/prac_3/examples/vector_case_$(CASE).expected.csv "$(TMP_DIR)/prac3-vector-$(CASE).csv"
	@printf 'Vector example %s: OK\n' '$(CASE)'

vectors: vector-1 vector-2 vector-3

clean:
	rm -f "$(TMP_DIR)/prac3.bin" "$(TMP_DIR)/prac3.csv" \
	  "$(TMP_DIR)/prac3-reference.bin" "$(TMP_DIR)/prac3-reference.csv" \
	  "$(TMP_DIR)/prac3-copy.bin" "$(TMP_DIR)/prac3-copy.csv" \
	  "$(TMP_DIR)/prac3-rotate.bin" "$(TMP_DIR)/prac3-rotate.csv" \
	  "$(TMP_DIR)/prac3-vector-1.bin" "$(TMP_DIR)/prac3-vector-1.csv" \
	  "$(TMP_DIR)/prac3-vector-2.bin" "$(TMP_DIR)/prac3-vector-2.csv" \
	  "$(TMP_DIR)/prac3-vector-3.bin" "$(TMP_DIR)/prac3-vector-3.csv"
