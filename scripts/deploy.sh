#!/usr/bin/env bash
# Manual deploy, a fallback for the Deploy workflow: sends site/ to the same server script the
# workflow feeds, so the result is the same. NELSUL_SSH is how you reach the server, e.g.
#   NELSUL_SSH="ssh -i ~/.ssh/my_key me@server" scripts/deploy.sh
set -euo pipefail
cd "$(dirname "$0")/.."
: "${NELSUL_SSH:?set NELSUL_SSH to the ssh command for the server}"
python3 scripts/check.py
git rev-parse HEAD > site/version.txt
trap 'rm -f site/version.txt' EXIT
tar -czf - -C site --exclude=./downloads --exclude=.DS_Store . | $NELSUL_SSH bin/deploy-portfolio
curl -fsS -o /dev/null -w 'https://nelsul.com/ %{http_code}\n' https://nelsul.com/
