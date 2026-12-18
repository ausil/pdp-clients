#!/bin/bash
# snapshot of tenex-zoo: the checkout with the submodule contents that
# running the systems needs (build-tenex, imsss, tools), without the ones
# the sister packages cover (ka10-simh, open-simh) or that only rebuild
# needs (ext/tenex: monitor sources); no git metadata in the tarball
set -e
if [ "x$1" == "x" ]; then
    export DATE=$( date -u +%Y%m%d )
else
    export DATE=$1
fi
REPO=tenex-zoo
# keep in step with arpanet-zoo network.json's pin
COMMIT=b2f12020eda59daeb9d915e0e4068850a26df12d
rm -rf ${REPO}-${DATE}
git clone https://github.com/aap/tenex-zoo.git ${REPO}-${DATE}
pushd ${REPO}-${DATE}
git checkout ${COMMIT}
git submodule update --init --depth 1 ext/build-tenex ext/imsss ext/tools
# the submodules we do not ship, and all git metadata
rm -rf ext/tenex ext/ka10-simh ext/open-simh .gitmodules
find ext -maxdepth 2 -name .git -o -maxdepth 2 -name '.git*' | xargs rm -rf
rm -rf $(find . -name .git -o -name .gitignore | tr '\n' ' ')
popd
tar cvjf ${REPO}-${DATE}.tar.bz2 ${REPO}-${DATE}
rm -rf ${REPO}-${DATE}
