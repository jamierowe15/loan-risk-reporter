#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Assemble the GitHub Pages site from pipeline outputs in out/.
#   site/            React dashboard
#   site/data/       JSON the dashboard and console read
#   site/console/    Angular ops console
#   site/docs/       MkDocs Material documentation
#   site/api/        API reference (Redoc) + openapi.json
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SITE="$ROOT/site"
rm -rf "$SITE" && mkdir -p "$SITE"

echo "› dashboard"
(cd "$ROOT/web" && npm ci --no-audit --no-fund && npm run build)
cp -r "$ROOT/web/dist/." "$SITE/"

echo "› data"
mkdir -p "$SITE/data/mainframe"
for f in risk_report narrative ai_evals status capabilities resilience logs_analysis netcheck; do
  [ -f "$ROOT/out/$f.json" ] && cp "$ROOT/out/$f.json" "$SITE/data/"
done
cp "$ROOT/out/risk_report.md" "$SITE/data/" 2>/dev/null || true
cp -r "$ROOT/out/mainframe/." "$SITE/data/mainframe/" 2>/dev/null || true

echo "› ops console"
(cd "$ROOT/console" && npm ci --no-audit --no-fund && NG_CLI_ANALYTICS=false npx ng build)
mkdir -p "$SITE/console" && cp -r "$ROOT/console/dist/." "$SITE/console/"

echo "› api reference"
mkdir -p "$SITE/api"
if [ -f "$ROOT/out/openapi.json" ]; then cp "$ROOT/out/openapi.json" "$SITE/api/"; else
  python -c "import json; from loan_risk.api import app; print(json.dumps(app.openapi()))" > "$SITE/api/openapi.json"; fi
cat > "$SITE/api/index.html" <<'HTML'
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>API reference · Loan Risk Reporter</title>
  <link rel="icon" type="image/svg+xml" href="../favicon.svg" />
  <style>body{margin:0}</style>
</head>
<body>
  <redoc spec-url="./openapi.json" hide-download-button="false"
         theme='{"colors":{"primary":{"main":"#1b64be"}},"typography":{"fontFamily":"Inter, system-ui, sans-serif","headings":{"fontFamily":"Inter, system-ui, sans-serif"}},"sidebar":{"backgroundColor":"#f4f6fa"}}'></redoc>
  <script src="https://cdn.jsdelivr.net/npm/redoc@2/bundles/redoc.standalone.js"></script>
</body>
</html>
HTML

echo "› documentation"
pip install -q -r "$ROOT/docs/requirements.txt"
python "$ROOT/scripts/verify_capabilities.py" || true
cp "$ROOT/out/risk_report.md" "$ROOT/docs/sample-report.md" 2>/dev/null || true
(cd "$ROOT" && mkdocs build --strict --site-dir "$SITE/docs")

touch "$SITE/.nojekyll"
echo "site ready: $(du -sh "$SITE" | cut -f1)"
