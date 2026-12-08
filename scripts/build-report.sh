#!/bin/sh
# Build report.pdf from report.md with pandoc + the Eisvogel template (Linux, WSL, macOS).
# Usage: scripts/build-report.sh reports/2027-02-lab-pentest
set -eu

dir=${1:?usage: scripts/build-report.sh <report-folder>}
src="$dir/report.md"
[ -f "$src" ] || { echo "No report.md in $dir" >&2; exit 1; }
command -v pandoc >/dev/null || { echo "pandoc is not installed" >&2; exit 1; }

here=$(dirname "$0")
python3 "$here/check_secrets.py" "$src"

pandoc "$src" \
    --from markdown \
    --template eisvogel \
    --resource-path "$dir" \
    --pdf-engine xelatex \
    --output "$dir/report.pdf"

echo "Built $dir/report.pdf"
