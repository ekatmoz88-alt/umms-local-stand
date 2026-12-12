#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "== Python SOAP mock tests =="
python -m unittest discover -s tests -v

echo
echo "== React production build =="
cd "$ROOT/web"
npm install --no-audit --no-fund
npm run build

echo
echo "All local checks passed."
