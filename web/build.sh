#!/bin/sh
# Baut die statische Seite nach _site/ (GitHub Pages).
set -e
cd "$(dirname "$0")/.."
[ -f web/vendor/pyodide.js ] || { echo "Zuerst: sh web/fetch-pyodide.sh" >&2; exit 1; }
rm -rf _site && mkdir -p _site/beispiele _site/.well-known
cp studio/index.html studio/app.js studio/styles.css _site/
cp halftone_studio.py v2_stencil_fan.py coupon_schraubverschluss.py web/web_api.py web/pyodide-shim.js LICENSE THIRD_PARTY_LICENSES.md _site/
cp beispiele/grosse-welle.jpg beispiele/van-gogh-1887.jpg beispiele/ATTRIBUTION.md _site/beispiele/
sed 's|<script src="app.js" defer></script>|<script src="pyodide-shim.js" defer></script>\
  &|' studio/index.html > _site/index.html
grep -q pyodide-shim.js _site/index.html
cp web/impressum.html web/datenschutz.html web/robots.txt _site/
cp web/.well-known/tdmrep.json _site/.well-known/
cp -R web/vendor _site/pyodide
cp -R web/licenses _site/licenses
sed 's|</body>|<footer style="padding:12px 16px;text-align:center;font:13px/1.5 system-ui"><a style="color:inherit;display:inline-block;padding:5px 2px" href="impressum.html">Impressum</a> · <a style="color:inherit;display:inline-block;padding:5px 2px" href="datenschutz.html">Datenschutz</a> · <a style="color:inherit;display:inline-block;padding:5px 2px" href="https://github.com/lowkii-studio/lithophane-fan-builder">Quellcode (GPL-3.0)</a> · Deine Bilder bleiben im Browser.</footer>\
</body>|' _site/index.html > _site/index.tmp && mv _site/index.tmp _site/index.html
# Versionsanhang, damit Browser nach einem Update keine alten Skripte mit neuer Seite mischen
V=$(cat _site/app.js _site/styles.css _site/pyodide-shim.js | shasum | cut -c1-8)
sed -E "s/(app\.js|styles\.css|pyodide-shim\.js)\"/\1?v=$V\"/g" _site/index.html > _site/index.tmp && mv _site/index.tmp _site/index.html
cp web/README.public.md _site/README.md
touch _site/.nojekyll
sh web/legal-check.sh _site
