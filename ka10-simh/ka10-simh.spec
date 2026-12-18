%global gitdate 20261217

Name:           ka10-simh
Version:        0.1
Release:        1.%{gitdate}%{?dist}
Summary:        PDP-10 simulators (KA10, KI10, KL10) with the ARPANET IMP interfaces
License:        MIT
URL:            https://github.com/aap/ka10-simh
# ./make-git-snapshot.sh (branch fable/imp, the one network.json pins)
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh

# aap's work on top of fable/imp, from the arpanet-zoo checkout (patches/,
# where network.json lists them as the source's "am" series): the KL10/AN20
# fixes for TOPS-20AN and the IMP interfaces (the NCP-mode device for every
# PDP-10 host, the WAITS interface as IMPSER drives it).  Keep the seven in
# step with arpanet-zoo.
Patch0001:      0001-KL10B-one-word-global-byte-pointers-only-in-a-non-ze.patch
Patch0002:      0002-KL10-the-interval-counter-starts-again-from-zero-at-.patch
Patch0003:      0003-KL10-executive-address-mapping-and-physical-vectors-.patch
Patch0004:      0004-KL10-AN20-IMP-interface-TOPS-20AN-device-AN.patch
Patch0005:      0005-IMP-with-the-IMP-emulator-only-the-device-unit-takes.patch
Patch0006:      0006-IMP-the-WAITS-interface-as-IMPSER-drives-it.patch
Patch0007:      0007-IMP-WAITS-interface-tell-a-restarted-IMP-that-the-ho.patch

BuildRequires:  gcc
BuildRequires:  git
BuildRequires:  make

%description
aap's simh fork, branch fable/imp: the PDP-10 simulators with the IMP
interfaces arpanet-zoo's TENEX, SRI-AIC, TOPS-20, WAITS and ITS hosts
talk to the net through.  The three programs are installed in
%{_libexecdir}/arpanet-zoo, where arpa finds them; they are not drop-in
simulators for other uses (a distro pdp10-ka has no IMP device).

pdp10-ka  KA10 (ITS, WAITS, TENEX)
pdp10-ki  KI10 (SUMEX's TENEX)
pdp10-kl  KL10 with the AN20 (TOPS-20AN)

%prep
%autosetup -n %{name}-%{gitdate} -S git

%build
# the makefile adds -Werror unless WARNINGS=ALLOWED, and its tests are not
# wanted in the build (same as the open-simh package)
%make_build pdp10-ka pdp10-ki pdp10-kl \
    TESTS=0 \
    WARNINGS=ALLOWED \
    OPTIMIZE="%{optflags}" \
    LDFLAGS_O="%{build_ldflags}"

%install
install -Dm755 -t %{buildroot}%{_libexecdir}/arpanet-zoo \
    BIN/pdp10-ka BIN/pdp10-ki BIN/pdp10-kl

%files
# no LICENSE file in the fork; the sources carry the simh MIT permission
# notice (sim_rev.h) and Lars Brinkhoff's KA10 work the same style
%doc README.md
%{_libexecdir}/arpanet-zoo/pdp10-ka
%{_libexecdir}/arpanet-zoo/pdp10-ki
%{_libexecdir}/arpanet-zoo/pdp10-kl

%changelog
* Thu Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 0.1-1.20261217
- Initial packaging for arpanet-zoo: the PDP-10 simulators with its IMP
  interfaces, from branch fable/imp plus the seven-patch am series.
