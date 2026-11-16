#!/usr/bin/env bash
# Downloads the pinned oasdiff release and verifies its SHA-256 against tools/ci/oasdiff.sha256 (W1-S0-04).
# Usage: install_oasdiff.sh <destination-directory>   (the binary ends up at <destination>/oasdiff)
# OASDIFF_SHA_FILE can point at another checksum file (used by the proof to show a wrong checksum is rejected).
set -euo pipefail
version=1.37.0
dest=${1:?usage: install_oasdiff.sh <destination-directory>}
repo=$(cd "$(dirname "$0")/../.." && pwd)
sums=${OASDIFF_SHA_FILE:-$repo/tools/ci/oasdiff.sha256}
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) asset=linux_amd64 ;;
  Linux-aarch64 | Linux-arm64) asset=linux_arm64 ;;
  Darwin-arm64 | Darwin-x86_64) asset=darwin_all ;;
  *) echo "unsupported platform $(uname -s)-$(uname -m)"; exit 1 ;;
esac
file="oasdiff_${version}_${asset}.tar.gz"
mkdir -p "$dest"
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 --retry 3 \
  -o "$dest/$file" "https://github.com/oasdiff/oasdiff/releases/download/v${version}/${file}"
grep " ${file}\$" "$sums" >"$dest/expected.sha256" || { echo "no checksum for $file in $sums"; exit 1; }
if command -v sha256sum >/dev/null 2>&1; then
  (cd "$dest" && sha256sum -c expected.sha256)
else
  (cd "$dest" && shasum -a 256 -c expected.sha256)
fi
tar -xzf "$dest/$file" -C "$dest" oasdiff
