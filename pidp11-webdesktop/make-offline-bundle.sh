#!/bin/sh

# Usage: ./make-offline-bundle.sh [SNAPSHOT.tar.bz2]
#
# Makes pidp11-webdesktop-offline-YYYYMMDD.tar.xz, the second source of the
# RPM: everything the build needs that upstream does not ship prebuilt.
#
#   static/  compiled browser assets.  "npm run build:server" runs tsc, vite
#            and scripts/embed-assets.mjs, which fills internal/web/static/
#            for the go:embed in internal/web/assets.go.
#   vendor/  Go module vendor tree ("go mod vendor"), just
#            github.com/coder/websocket.
#
# COPR builds have no network, so both are produced here.  Needs network
# access, nodejs >= 22.18 with npm, and golang.  Defaults to the newest
# pidp11-webdesktop-*.tar.bz2 here, after downstream patches have been
# applied, so the bundle matches the build.

set -e

SNAP=${1:-$(ls -t pidp11-webdesktop-[0-9]*.tar.bz2 | head -n 1)}
[ -f "$SNAP" ] || { echo "no snapshot tarball; run ./make-git-snapshot.sh" >&2; exit 1; }

DATE=${SNAP#pidp11-webdesktop-}
DATE=${DATE%.tar.bz2}
SNAPDIR=pidp11-webdesktop-$DATE
OUT=pidp11-webdesktop-offline-$DATE
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
TOP=$(pwd)
SNAP=$(readlink -f "$SNAP")

tar -C "$WORK" -xjf "$SNAP"
for p in [0-9][0-9][0-9][0-9]-*.patch; do
    [ -f "$p" ] || continue
    patch -d "$WORK/$SNAPDIR" -p1 < "$p"
done

cd "$WORK/$SNAPDIR"

# --ignore-scripts keeps @playwright/test from trying to fetch browser binaries;
# the RPM build runs neither the browser tests nor any npm install.
npm ci --ignore-scripts --no-audit --no-fund
npm run build:server

export GOFLAGS=-mod=mod GOTOOLCHAIN=local
go mod vendor

mkdir -p "$WORK/$OUT"
cp -a internal/web/static/. "$WORK/$OUT/static"
cp -a vendor "$WORK/$OUT/vendor"

tar -C "$WORK" -cf - "$OUT" | xz > "$TOP/$OUT.tar.xz"
echo "wrote $TOP/$OUT.tar.xz"
