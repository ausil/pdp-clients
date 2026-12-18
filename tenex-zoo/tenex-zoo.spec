%global gitdate 20261218
# keep in step with arpanet-zoo network.json's pin of tenex-zoo
%global commit b2f12020eda59daeb9d915e0e4068850a26df12d

Name:           tenex-zoo
Version:        0.1
Release:        1.%{gitdate}%{?dist}
Summary:        Runnable TENEX systems and the tools that build their tapes
License:        UNKNOWN
URL:            https://github.com/aap/tenex-zoo
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh

BuildRequires:  gcc
BuildRequires:  make

%description
aap's tenex-zoo: TENEX systems (BBN-TENEX and friends, SRI-AI, SUMEX)
ready to run under the KA10 simulator, with the scripts that assemble
their system, userland and sources DECtapes.  The tapes are what
arpanet-zoo's TENEX cage installs for its hosts; assembling them needs
this tree and the DECtape tools (tendmp, mini-dumper, cat36, dump),
which this package builds -- the simulators come from ka10-simh and
open-simh and arpa finds them under %{_libexecdir}/arpanet-zoo, so no
compiling or cloning is needed at run time.

The checkout installs in %{_datadir}/tenex-zoo; the arpanet-zoo fork's
build() seeds its working copy (run/ext/tenex-zoo, where the assembled
media go) from it.  The monitor sources (ext/tenex) are not included:
they are only needed to rebuild the monitors themselves.

%prep
%autosetup -n %{name}-%{gitdate} -p1

%build
# aap's fixes to ext/tools that are not upstream (the same
# lib/tools-patches setup.sh applies), then the tools the media builds
# call (system-c/mkmedia.sh and friends use $T/{mini-dumper,cat36,
# tendmp,dump}); dis10 keeps the Makefile's object rules honest
pushd ext/tools
for p in ../../lib/tools-patches/*.patch; do
    patch -p1 -i "$p" || exit 1
done
popd
%make_build -C ext/tools CC=%{__cc} CFLAGS="%{optflags} -Ilibword" \
    dis10 tendmp mini-dumper cat36 dump

%install
# the tree as-is (no git metadata; the snapshot already holds the
# submodule contents), plus the built tools in place
install -d -m755 %{buildroot}%{_datadir}/tenex-zoo
cp -a . %{buildroot}%{_datadir}/tenex-zoo

%check
# what tenexzoo_pkg() and mkmedia.sh demand of the tree
for f in setup.sh ext/tools/tendmp ext/tools/mini-dumper ext/tools/cat36 \
         ext/tools/dump userland/mktape.sh system-c/mkmedia.sh \
         ext/build-tenex/install; do
    test -e "%{buildroot}%{_datadir}/tenex-zoo/$f" || { echo "missing: $f"; exit 1; }
done

%files
# upstream ships no license file (asked aap)
%doc README.md
%{_datadir}/tenex-zoo/

%changelog
* Thu Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 0.1-1.20261218
- Initial packaging for arpanet-zoo: the checkout with vendored
  build-tenex/imsss/tools, aap's tool patches applied, the DECtape
  tools built, so arpa install bbn-tenex needs no compiler or git.
