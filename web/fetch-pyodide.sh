#!/bin/sh
# Laedt die Pyodide-Dateien (ca. 42 MB) nach web/vendor/. Nur fuer den Build, nicht im Repo.
set -e
mkdir -p "$(dirname "$0")/vendor" && cd "$(dirname "$0")/vendor"
B=https://cdn.jsdelivr.net/pyodide/v314.0.0/full
T=cp314-cp314-pyemscripten_2026_0_wasm32.whl
for f in pyodide.js pyodide.asm.mjs pyodide.asm.wasm python_stdlib.zip pyodide-lock.json \
  numpy-2.4.3-$T scipy-1.17.1-$T shapely-2.1.2-$T opencv_python-4.11.0.86-$T; do
  curl -fO "$B/$f"
done
