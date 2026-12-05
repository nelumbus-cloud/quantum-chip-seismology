#!/usr/bin/env bash
# Build a self-contained arXiv upload (tex + bbl + figures in one folder) and test-compile it.
# Usage: paper/make_arxiv.sh [outdir]   -> outdir/arxiv.tar.gz
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=${1:-$here/../arxiv_build}
rm -rf "$out"; mkdir -p "$out/src"
cd "$here"
pdflatex -interaction=nonstopmode main.tex >/dev/null; bibtex main >/dev/null
pdflatex -interaction=nonstopmode main.tex >/dev/null; pdflatex -interaction=nonstopmode main.tex >/dev/null
cp main.tex method.tex appendix.tex main.bbl "$out/src/"
for f in $(grep -ho '\\includegraphics{[^}]*}' main.tex method.tex appendix.tex | sed 's/.*{//;s/}//'); do
  cp "../results/$f" "$out/src/"
done
sed -i 's|\\graphicspath{{../results/}}||; /^% Build:/d' "$out/src/main.tex"
(cd "$out/src" && pdflatex -interaction=nonstopmode main.tex >/dev/null && pdflatex -interaction=nonstopmode main.tex >/dev/null \
  && grep -E "Output written|undefined|Overfull" main.log; rm -f main.aux main.log main.out main.pdf mainNotes.bib)
tar -czf "$out/arxiv.tar.gz" -C "$out/src" .
echo "upload: $out/arxiv.tar.gz"; tar -tzf "$out/arxiv.tar.gz"
