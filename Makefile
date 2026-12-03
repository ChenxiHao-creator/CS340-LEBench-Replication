# Makefile for the CS340 LEBench replication project.
# All heavy lifting lives in scripts/; these targets are thin, documented shortcuts.
# Paths can be overridden via environment variables, e.g.:
#   make run2 TAG=stateB_run1 LEBENCH_DIR=/opt/LEBench KVERSION=4.15.0-213-generic

PYTHON     ?= python3
LEBENCH_DIR ?= $(HOME)/LEBench

.PHONY: setup precheck run1 run2 aggregate charts ext1 all

setup:          ## fetch upstream LEBench at the pinned commit and build OS_Eval
	bash scripts/setup_lebench.sh

precheck:       ## validate environment / kernel state before a run
	bash scripts/precheck.sh

run1:           ## run Direction 1 benchmark; needs TAG, e.g. make run1 TAG=stateA_run1
ifndef TAG
	$(error TAG is required, e.g. make run1 TAG=stateA_run1)
endif
	bash scripts/run1_local.sh $(TAG)

run2:           ## run Direction 2 benchmark with perf stat; needs TAG, e.g. make run2 TAG=stateB_run1
ifndef TAG
	$(error TAG is required, e.g. make run2 TAG=stateB_run1)
endif
	bash scripts/run2_local.sh $(TAG)

aggregate:      ## aggregate group logs into the Excel workbook under docs/results/
	$(PYTHON) scripts/direction_combined_table_code.py

charts:         ## generate comparison charts from the aggregated workbook
	$(PYTHON) scripts/direction_combined_barchart_code.py

ext1:           ## E1: generate the KPTI dilution curve into docs/extension_result/
	$(PYTHON) Extension/extension_dilution.py

all: aggregate charts   ## regenerate all final tables and figures
