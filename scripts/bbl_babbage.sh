#!/bin/bash
# Make paper/main.bbl on babbage, which has no bibtex binary.
# Uses pybtex (BibTeX-compatible .bst interpreter) with REVTeX's apsrev4-2.bst from ~/texmf.
# REVTeX's control entries (REVTEX42Control/apsrev42Control) make pybtex fail, so they are
# dropped from a copy of the aux file; the style then uses its defaults.
# On a normal TeX installation just run:  bibtex main
# Usage (from the repo root, after one pdflatex run):  PYBTEX=/path/to/pybtex scripts/bbl_babbage.sh
set -euo pipefail
cd "$(dirname "$0")/../paper"
PYBTEX=${PYBTEX:-pybtex}
grep -v -E 'citation\{(REVTEX42Control|apsrev42Control)\}' main.aux > bblonly.aux
sed -i 's/\\bibdata{mainNotes,refs}/\\bibdata{refs}/' bblonly.aux
BSTINPUTS=$HOME/texmf/bibtex/bst/revtex: "$PYBTEX" -l bibtex bblonly.aux
mv bblonly.bbl main.bbl
rm -f bblonly.aux bblonly.blg
echo "wrote paper/main.bbl"
