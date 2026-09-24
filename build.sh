#!/usr/bin/env bash
# Cloudflare Pages build command: `bash build.sh`
# Installs a pinned, checksum-verified Hugo so the build doesn't depend on the
# build image's default version (0.118, too old for these templates).
# To upgrade: change both values below (sha256 is in hugo_<ver>_checksums.txt on the release).
set -euo pipefail

HUGO_VERSION="0.166.0"
HUGO_SHA256="0e39b901e3f919f1daae05c8ff64f0c14c8a348ef46886d63f8e6d1bb2653885"

tarball="hugo_extended_${HUGO_VERSION}_linux-amd64.tar.gz"
bin_dir="$(mktemp -d)"

curl -fsSL -o "${bin_dir}/${tarball}" \
  "https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}/${tarball}"
echo "${HUGO_SHA256}  ${bin_dir}/${tarball}" | sha256sum -c -
tar -xzf "${bin_dir}/${tarball}" -C "${bin_dir}" hugo

"${bin_dir}/hugo" version
"${bin_dir}/hugo" --gc --minify
