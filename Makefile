PYTHON ?= python3
ANALOGLIB ?= ../ics55_ecos_analoglib
-include local.mk
PHYS_PYTHON ?= $(COMMUNITY)/.venv/bin/python
IVERILOG ?= iverilog
VVP ?= vvp
YOSYS ?= yosys
export PYTHONPATH := $(abspath $(ANALOGLIB)):$(COMMUNITY)/tech/klayout/python:$(PYTHONPATH)
NGSPICE ?= ngspice
XSCHEM ?= xschem
JOBS ?= 8
export MODEL NGSPICE COMMUNITY XSCHEM XSCHEM_SHAREDIR XSCHEMRC JOBS
export TOP := ics55_bgr
.PHONY: test generate schematic layout pv pex

test:
	$(PYTHON) -m unittest discover -s tests -v
	mkdir -p build
	$(IVERILOG) $(IVFLAGS) -g2012 -s model_tb -o build/model.vvp models/ics55_bgr_mv.sv tests/model_tb.sv
	$(VVP) build/model.vvp
	$(YOSYS) -q -p 'read_verilog -lib models/ics55_bgr.v; hierarchy -check -top ics55_bgr'

generate:
	$(PYTHON) design.py

schematic: generate
	$(PYTHON) -c 'from design import ROOT,design; from schematic import check; check([design().cell()], ROOT)'

layout:
	$(PHYS_PYTHON) layout.py
	$(PHYS_PYTHON) interface.py
	$(YOSYS) -q -p 'read_liberty -lib build/physical/ics55_bgr.lib'

pv: layout
	bash $(ANALOGLIB)/pv.sh

pex: pv
	$(PHYS_PYTHON) $(ANALOGLIB)/pex.py $(CORNERS)
	$(PHYS_PYTHON) $(ANALOGLIB)/connectivity.py $(CORNERS)
	$(PHYS_PYTHON) $(ANALOGLIB)/reduce.py $(CORNERS)

.PHONY: pvt ac tran mc holdout post
pvt:
	$(PYTHON) verify.py pvt
ac tran: pvt
	$(PYTHON) verify.py $@
mc:
	$(PYTHON) verify.py mc
holdout:
	$(PYTHON) verify.py mc --first 1001
post: pex pvt
	$(PYTHON) verify.py post

.PHONY: stress package verify
stress: post
	$(PYTHON) stress.py
package: test schematic ac tran mc holdout stress
	$(PYTHON) delivery.py
verify: package
