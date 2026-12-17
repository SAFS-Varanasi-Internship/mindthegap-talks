# Build the poster: `make` runs the figure scripts, then renders poster.pdf.
# `make poster` only renders, using the figures already in figures/.

# Figure scripts run in .venv (make venv) built from requirements.txt only.
PYTHON ?= .venv/bin/python
SCRIPTS := $(filter-out scripts/poster_style.py,$(wildcard scripts/*.py))

.PHONY: all figures poster clean venv

venv:
	$$NB_PYTHON_PREFIX/bin/python -m venv .venv && .venv/bin/pip install -q -r requirements.txt

all: figures poster

figures:
	@for s in $(SCRIPTS); do echo "== $$s"; $(PYTHON) $$s || exit 1; done

poster:
	TYPST_IGNORE_SYSTEM_FONTS=true quarto render poster.qmd

clean:
	rm -f poster.pdf poster.typ
