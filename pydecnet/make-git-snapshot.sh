#!/bin/sh

# Usage: ./make-git-snapshot.sh [COMMIT]
#
# Makes pydecnet-VERSION.tar.bz2, a git archive of the pydecnet/ subtree
# (setup.py lives there, not at the repo root) at the given tag/branch/
# commit.  Defaults to the release commit.
#
# Upstream marks kits in decnet/version.py rather than tagging, so the
# release ref is pinned here; check "Bugfix:"/"Set version to" commits on
# main when upstream ships a new kit, then bump VERSION and the Release
# ref together with Version: in pydecnet.spec.
# Point env var REF to a local pydecnet clone to reduce clone time.

set -e

NAME=pydecnet
URL=https://github.com/pkoning2/pydecnet.git
VERSION=1.1.1
# V1.1.1, "Bugfix: DECnet/Python V1.1.1", 2026-03-16
RELEASE_REF=a7194be8d72dea6f9eb4f77083f056f53e80df58
DIRNAME=$NAME-$VERSION

echo REF ${REF:+--reference $REF}
echo DIRNAME $DIRNAME
echo HEAD ${1:-$RELEASE_REF}

rm -rf "$DIRNAME"-src "$DIRNAME".tar

git clone ${REF:+--reference "$REF"} "$URL" "$DIRNAME"-src
git -C "$DIRNAME"-src archive --format=tar --prefix="$DIRNAME"/ \
    "${1:-$RELEASE_REF}:pydecnet" > "$DIRNAME".tar

bzip2 -f "$DIRNAME".tar

rm -rf "$DIRNAME"-src
