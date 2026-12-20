#!/usr/bin/env bash
# Puts an app's APK on the site (https://nelsul.com/downloads/<name>). APKs aren't kept in git.
# Then change the link, version and size in site/index.html and open a pull request.
#   NELSUL_SSH="ssh -i ~/.ssh/my_key me@server" scripts/publish-apk.sh GamesNight-0.2.0-android.apk
set -euo pipefail
: "${NELSUL_SSH:?set NELSUL_SSH to the ssh command for the server}"
apk=${1:?usage: publish-apk.sh <App-x.y.z-android.apk>}
name=$(basename "$apk")
[[ $name =~ ^[A-Za-z]+-[0-9]+\.[0-9]+\.[0-9]+-android\.apk$ ]] || { echo "name it App-x.y.z-android.apk" >&2; exit 1; }
$NELSUL_SSH "mkdir -p /var/www/nelsul.com/downloads && cat > /var/www/nelsul.com/downloads/$name && chmod 644 /var/www/nelsul.com/downloads/$name" < "$apk"
curl -fsSI "https://nelsul.com/downloads/$name" | grep -i -E '^HTTP|content-length|content-type'
