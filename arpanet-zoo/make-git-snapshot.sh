#!/bin/sh

# Usage: ./make-git-snapshot.sh [COMMIT]
#
# to make a snapshot of the given tag/branch/commit.  Defaults to HEAD.
# Point env var REF to a local arpanet-zoo repo to reduce clone time.

set -e

NAME=arpanet-zoo
URL=https://github.com/aap/arpanet-zoo.git
DIRNAME=$NAME-$( date +%Y%m%d )

echo REF ${REF:+--reference $REF}
echo DIRNAME $DIRNAME
echo HEAD ${1:-HEAD}

rm -rf "$DIRNAME"

git clone ${REF:+--reference "$REF"} "$URL" "$DIRNAME"

GIT_DIR=$DIRNAME/.git git archive --format=tar --prefix="$DIRNAME"/ "${1:-HEAD}" \
    | bzip2 > "$DIRNAME".tar.bz2

rm -rf "$DIRNAME"

# the IMP program for the packaged install: tenex-zoo's net/ (impcode.simh,
# impconfig.simh), which the arpanet-zoo spec installs as %{_datadir}/imp;
# the IMP cage falls back to a tenex-zoo checkout only when it is missing
IMPDIRNAME=arpanet-zoo-imp-$( date +%Y%m%d )
rm -rf arpanet-zoo-imp
git clone -q https://github.com/aap/tenex-zoo arpanet-zoo-imp
GIT_DIR=arpanet-zoo-imp/.git git archive --format=tar --prefix=imp/ HEAD:net \
    | bzip2 > "$IMPDIRNAME".tar.bz2
rm -rf arpanet-zoo-imp
echo "$IMPDIRNAME.tar.bz2"
