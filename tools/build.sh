#!/usr/bin/env bash
# Rebuild the site.
#   bash tools/build.sh          # pages, from committed derived data
#   bash tools/build.sh --all    # also recompute from the trial data
# [raw] stages need an authorised copy of the trial data in ../source/.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
run () { echo; echo "==> $1"; shift; "$@"; }
if [ "${1:-}" = "--all" ]; then
  run "[raw] models, retention, assumptions, subgroup cells" $PY compute_analysis.py
  run "[raw] figures"                                        $PY make_figures.py
  run "[raw] notebook (synthetic data from aggregates)"      $PY make_notebook.py
fi
run "pages" $PY build_pages.py
echo; echo "==> done."
