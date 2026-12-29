#!/usr/bin/env bash
# Build the manuscript without needing `make` (Git Bash on Windows has no make).
#
#   ./build.sh            build the PDF
#   ./build.sh figures    regenerate the print-style figures first, then build
#   ./build.sh clean      remove build artefacts, keep the PDF
#
# Needs pdflatex and bibtex on PATH. If you installed MiKTeX for the current
# user and it is not on PATH, this script finds it in the default location.

set -euo pipefail

# The manuscript, plus the companion guide that explains it.
DOC="gambia-mortality-uncertainty"
GUIDE="companion-guide"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"
PY="${PY:-python}"

# MiKTeX user install is not added to PATH by default on Windows.
MIKTEX="$HOME/AppData/Local/Programs/MiKTeX/miktex/bin/x64"
[ -d "$MIKTEX" ] && export PATH="$MIKTEX:$PATH"

command -v pdflatex >/dev/null || {
  echo "pdflatex not found. Install TeX Live or MiKTeX, or build on Overleaf." >&2
  exit 1
}

case "${1:-build}" in
  clean)
    cd "$HERE"; rm -f "$DOC".{aux,bbl,blg,log,out,toc} "$GUIDE".{aux,log,out,toc}
    echo "cleaned"; exit 0 ;;
  figures)
    # The default figure style is dark and transparent, for the web; it is
    # invisible on a white page, so the manuscript embeds a print variant.
    cd "$ROOT"
    for s in reconstruction_uncertainty drift_stability horizon_divergence \
             volatility_comparison width_test; do
      echo "figure: $s"
      FIGSTYLE=print FIGDIR="$ROOT/figures/print" "$PY" "src/$s.py" >/dev/null
    done ;;
esac

cd "$HERE"
# Two extra passes are not superstition: the first resolves citations after
# bibtex, the second settles figure and table cross-references.
pdflatex -interaction=nonstopmode -halt-on-error "$DOC.tex" >/dev/null
bibtex "$DOC" >/dev/null || echo "  (bibtex reported warnings - see $DOC.blg)"
pdflatex -interaction=nonstopmode -halt-on-error "$DOC.tex" >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error "$DOC.tex" | \
  grep -E "^(Output written|!)" || true

if grep -q "Warning: Citation" "$DOC.log" 2>/dev/null; then
  echo "  WARNING: unresolved citations remain - check $DOC.log"
fi
# The guide has no bibliography, so two passes settle its table of contents.
pdflatex -interaction=nonstopmode -halt-on-error "$GUIDE.tex" >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error "$GUIDE.tex" |   grep -E "^(Output written|!)" || true

echo "Built $HERE/$DOC.pdf"
echo "Built $HERE/$GUIDE.pdf"
