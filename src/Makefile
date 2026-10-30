# Build the thesis PDF with the JKU template. Needs TeX Live with XeLaTeX, biber, biblatex and latexmk.
# Install the packages on Debian/Ubuntu with: sudo bash tools/install-deps.sh
# The plots need Python 3 with matplotlib and numpy: make figures PLOTPY=/path/to/python
PLOTPY ?= python3

# Revision of the PDF. The default is the date of the build.
# REVISION is the text in the PDF, for example "October 11, 2026".
# REVISION_DATE (YYYY-MM-DD) sets the date of the title page.
# The release workflow sets both values.
REVISION_DATE ?= $(shell date +%F)
REVISION ?= $(shell LC_ALL=C date '+%B %-d, %Y')

all: ../thesis.pdf

figures:
	$(PLOTPY) plots/make_plots.py

# revision.tex changes only when the revision changes, so make rebuilds the PDF only then.
revision.tex: FORCE
	@printf '%s\n' '% Written by make. Do not edit.' '\newcommand{\thesisrevision}{$(REVISION)}' '\date{$(REVISION_DATE)}' > revision.tmp
	@cmp -s revision.tmp $@ || mv revision.tmp $@
	@rm -f revision.tmp

thesis.pdf: revision.tex $(wildcard *.tex *.sty frontmatter/*.tex chapters/*.tex appendices/*.tex figures/*) references.bib
	latexmk -pdfxe -interaction=nonstopmode -halt-on-error thesis.tex

../thesis.pdf: thesis.pdf
	cp thesis.pdf ../thesis.pdf

# Run after the build. Fails on undefined references or citations, overfull lines, missing glyphs
# and missing reruns.
check:
	python3 tools/check_log.py thesis.log

# The thesis text follows the style of the reference thesis, not ASD-STE100 (author decision of 2026-10-20).
# Thus the linter checks only the documents of the repository.
lint:
	python3 ../.claude/skills/asd-ste100/scripts/ste-lint.py ../README.md ../CHANGELOG.md ../outline.md

clean:
	latexmk -C
	rm -f revision.tex

FORCE:

.PHONY: all figures check lint clean FORCE
