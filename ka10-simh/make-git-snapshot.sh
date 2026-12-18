#!/bin/sh

# Usage: ./make-git-snapshot.sh [COMMIT]
#
# to make a snapshot of the given tag/branch/commit.  Defaults to HEAD.
# Point env var REF to a local ka10-simh repo to reduce clone time.

set -e

NAME=ka10-simh
URL=https://github.com/aap/ka10-simh
BRANCH=${BRANCH:-fable/imp}
DIRNAME=$NAME-$( date +%Y%m%d )

echo REF ${REF:+--reference $REF}
echo DIRNAME $DIRNAME
echo BRANCH $BRANCH

rm -rf "$DIRNAME"

git clone -q ${REF:+--reference "$REF"} -b "$BRANCH" "$URL" "$DIRNAME"

GIT_DIR=$DIRNAME/.git git archive --format=tar --prefix="$DIRNAME"/ "${1:-$BRANCH}" \
    | bzip2 > "$DIRNAME".tar.bz2

rm -rf "$DIRNAME"
