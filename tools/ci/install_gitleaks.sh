#!/usr/bin/env bash
# Downloads the pinned gitleaks release and verifies its SHA-256 against tools/ci/gitleaks.sha256 (W1-S0-02).
# Usage: install_gitleaks.sh <destination-directory>   (the binary ends up at <destination>/gitleaks)
# GITLEAKS_SHA_FILE can point at another checksum file (used by the proof to show a wrong checksum is rejected).
set -euo pipefail
version=8.30.1
dest=${1:?usage: install_gitleaks.sh <destination-directory>}
repo=$(cd "$(dirname "$0")/../.." && pwd)
sums=${GITLEAKS_SHA_FILE:-$repo/tools/ci/gitleaks.sha256}
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) asset=linux_x64 ;;
  Darwin-arm64) asset=darwin_arm64 ;;
  *) echo "unsupported platform $(uname -s)-$(uname -m)"; exit 1 ;;
esac
file="gitleaks_${version}_${asset}.tar.gz"
mkdir -p "$dest"
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 --retry 3 \
  -o "$dest/$file" "https://github.com/gitleaks/gitleaks/releases/download/v${version}/${file}"
grep " ${file}\$" "$sums" >"$dest/expected.sha256" || { echo "no checksum for $file in $sums"; exit 1; }
if command -v sha256sum >/dev/null 2>&1; then
  (cd "$dest" && sha256sum -c expected.sha256)
else
  (cd "$dest" && shasum -a 256 -c expected.sha256)
fi
tar -xzf "$dest/$file" -C "$dest" gitleaks
"$dest/gitleaks" version
