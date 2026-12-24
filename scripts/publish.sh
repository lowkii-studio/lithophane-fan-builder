#!/bin/sh
# Schiebt den bereinigten Stand von HEAD ohne interne Notizen, Review-Handoffs und Altdateien
# ins öffentliche Repository (Remote "public" oder fallback "origin") und optional _site nach gh-pages.
# Nutzung:
#   sh scripts/publish.sh --dry-run                 (prüft alles lokal, pusht NICHT)
#   sh scripts/publish.sh "Commit-Nachricht"        (baut, prüft und pusht)
set -e
cd "$(git rev-parse --show-toplevel)"

DRY_RUN=0
MSG="Waben-Fächer Studio aktualisiert"
for arg in "$@"; do
  if [ "$arg" = "--dry-run" ]; then
    DRY_RUN=1
  else
    MSG="$arg"
  fi
done

if [ "$DRY_RUN" = "0" ]; then
  [ -z "$(git status --porcelain)" ] || { echo "Erst committen." >&2; exit 1; }
fi

# Syntax-Prüfung der Kern-Skripte
python3 -m py_compile halftone_studio.py v2_stencil_fan.py coupon_schraubverschluss.py

# Statische Seite bauen, falls Pyodide-Vendor lokal vorhanden ist
if [ -f web/vendor/pyodide.js ]; then
  sh web/build.sh
else
  echo "Hinweis: web/vendor/pyodide.js fehlt lokal, _site-Build im Dry-Run übersprungen."
fi

export GIT_INDEX_FILE="$(mktemp -u)"
trap 'rm -f "$GIT_INDEX_FILE"' EXIT
git read-tree HEAD

# Interne Dokumente, Handoffs, Pläne, Social-Entwürfe und entfernte Fremd-Skripte strikt entfernen
git rm -rq --cached --ignore-unmatch \
  HANDOFF.md \
  AGENTS.md \
  CLAUDE.md \
  GEMINI.md \
  .agentignore \
  .env \
  .env.* \
  docs/REVIEW-HANDOFF.md \
  docs/handoff-gemini-review.md \
  docs/plan.md \
  docs/research.md \
  docs/release-stories.md \
  docs/social-stories-ready.md \
  docs/bambu-a1-lithophan-fan.process.json \
  tool.py \
  build_fan.py \
  prepare.py \
  auswahl.html \
  v5_leichtbau_coupon.py

# Sicherheits-Sperre: bricht ab, falls interne oder entfernte Dateien noch im öffentlichen Index stehen
LEAKED="$(git ls-files | grep -E '(^|/)(HANDOFF|AGENTS\.md|CLAUDE\.md|GEMINI\.md|REVIEW-HANDOFF|handoff-|docs/plan\.md|docs/research\.md|release-stories|social-stories|tool\.py|build_fan\.py|prepare\.py|auswahl\.html|\.env|.*\.map$)' || true)"
if [ -n "$LEAKED" ]; then
  echo "ABBRUCH: Interne oder gesperrte Dateien wären im öffentlichen Repo gelandet:" >&2
  echo "$LEAKED" >&2
  exit 1
fi

if [ "$DRY_RUN" = "1" ]; then
  echo "DRY-RUN OK: Öffentlicher Baum enthält $(git ls-files | wc -l | tr -d ' ') Dateien, keine Leaks."
  exit 0
fi

REMOTE="public"
git remote get-url "$REMOTE" >/dev/null 2>&1 || REMOTE="origin"
export GIT_AUTHOR_NAME="lowkii studio" GIT_AUTHOR_EMAIL="358724632+lowkii-studio@users.noreply.github.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_COMMITTER_EMAIL"
parent=$(git ls-remote "$REMOTE" refs/heads/main | cut -f1)
[ -z "$parent" ] || git fetch -q "$REMOTE" main
commit=$(git commit-tree "$(git write-tree)" ${parent:+-p "$parent"} -m "$MSG")
git push "$REMOTE" "$commit:refs/heads/main"

# Statische Seite (_site) auf waben-faecher-studio (Remote "pages") veröffentlichen, falls gebaut
if [ -d _site ] && git remote get-url pages >/dev/null 2>&1; then
  rm -f "$GIT_INDEX_FILE"
  git --work-tree=_site add -Af .
  pages_parent=$(git ls-remote pages refs/heads/main | cut -f1)
  [ -z "$pages_parent" ] || git fetch -q pages main
  site=$(git commit-tree "$(git write-tree)" ${pages_parent:+-p "$pages_parent"} -m "$MSG")
  git push pages "$site:refs/heads/main"
fi
