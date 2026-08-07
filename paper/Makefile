# Build the manuscript.
#
#   make            -> gambia-mortality-uncertainty.pdf
#   make figures    -> regenerate the print-style figures the PDF embeds
#   make clean      -> remove build artefacts (keeps the PDF)
#   make distclean  -> also remove the PDF
#
# Needs pdflatex and bibtex on PATH (TeX Live, MiKTeX, or Overleaf).
# The two extra pdflatex passes are not superstition: the first resolves
# citations after bibtex, the second settles the figure/table references.

DOC  := gambia-mortality-uncertainty
ROOT := ..
PY   ?= python

.PHONY: all figures clean distclean

all: $(DOC).pdf

$(DOC).pdf: $(DOC).tex $(ROOT)/references/references.bib
	pdflatex -interaction=nonstopmode -halt-on-error $(DOC).tex
	-bibtex $(DOC)
	pdflatex -interaction=nonstopmode -halt-on-error $(DOC).tex
	pdflatex -interaction=nonstopmode -halt-on-error $(DOC).tex
	@echo
	@echo "Built $(DOC).pdf"

# The default figure style is dark and transparent, for the web. On a white page
# that is invisible, so the manuscript uses a print variant generated here.
figures:
	cd $(ROOT) && FIGSTYLE=print FIGDIR=figures/print $(PY) src/reconstruction_uncertainty.py
	cd $(ROOT) && FIGSTYLE=print FIGDIR=figures/print $(PY) src/drift_stability.py
	cd $(ROOT) && FIGSTYLE=print FIGDIR=figures/print $(PY) src/horizon_divergence.py
	cd $(ROOT) && FIGSTYLE=print FIGDIR=figures/print $(PY) src/volatility_comparison.py

clean:
	rm -f $(DOC).aux $(DOC).bbl $(DOC).blg $(DOC).log $(DOC).out $(DOC).toc

distclean: clean
	rm -f $(DOC).pdf
