%global gitdate 20261120

Name:           open-simh
Version:        4.1.0
Release:        3.%{gitdate}%{?dist}
Summary:        Open SIMH PDP-11 and H316 simulators, VT11/GT40 and ARPANET IMP
License:        MIT
URL:            https://github.com/open-simh/simh
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh
Source2:        gt40.ini
Source3:        gt40

# aap's work, from the arpanet-zoo checkout (patches/, listed there as the
# open-simh source's "apply" set): the H316 IMP emulator (UDP modem lines,
# EOM, status, the idle loop, ready) and the ISI/ANTS II device for the
# PDP-11, what arpanet-zoo's ELF host speaks to its IMP through.  Keep the
# six in step with arpanet-zoo's network.json.
Patch0:         h316-udp.patch
Patch1:         h316-eom.patch
Patch2:         h316-status.patch
Patch3:         h316-idle.patch
Patch4:         h316-ready.patch
Patch5:         pdp11-ii.patch
# downstream, not in arpanet-zoo's set: HI_MOD() built hi1_mod..hi4_mod
# without the { 0 } sentinel, so SET HI1 DISABLED (in every generated IMP
# config) walked off the table into garbage and crashed on aarch64; x86_64
# hit a zero word by luck.  Report upstream, drop when absorbed.
Patch6:         h316-hi-mod-terminator.patch

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  libedit-devel
BuildRequires:  libpcap-devel
BuildRequires:  libpng-devel
BuildRequires:  pcre2-devel
BuildRequires:  zlib-devel

# gt40.ini boots the GT40 bootstrap ROM image (bootvt.img) from the PiDP-10
# client support.
Requires:       pidp10-clients

%description
The PDP-11 simulator from Open SIMH, built with SDL2 video so that the VT11
display works.  This package is mainly here so the PDP-11 can run as a GT40
graphics terminal for the PiDP-10.

The simulator is installed as open-simh-pdp11, because other packages
already ship a /usr/bin/pdp11.

Run "gt40 HOST [PORT]" to boot the GT40 ROM in terminal mode on a DL11
line connected to HOST:PORT (default 10019, the ITS GT40 line on the
PiDP-10).  The startup file it uses is %{_datadir}/%{name}/gt40.ini; its
settings follow the pidp10 package's gt40.simh.

The package also carries the two simulators arpanet-zoo runs, installed in
%{_libexecdir}/arpanet-zoo where arpa finds them: h316, the IMP emulator
all eight IMPs are, and pdp11 with the ISI II device for the ELF host.
The pdp11 there is this same build, so the GT40 and the ARPANET share one
binary (the II device is inert unless configured).

%prep
%autosetup -n %{name}-%{gitdate} -p1

%build
# The makefile adds -Werror unless WARNINGS=ALLOWED, and its tests are not
# wanted in the build.  OPTIMIZE and LDFLAGS_O carry the distribution flags.
# One simulator per make invocation: the makefile's recursive sub-makes share
# the core objects' paths, and pdp11+h316 in one -j invocation links objects
# built for the other simulator into the binary (it crashes at startup in
# sim_strncasecmp, from set_cmd reading a scp.c compiled for the other sim).
%make_build pdp11 \
    TESTS=0 \
    WARNINGS=ALLOWED \
    OPTIMIZE="%{optflags}" \
    LDFLAGS_O="%{build_ldflags}"
%make_build h316 \
    TESTS=0 \
    WARNINGS=ALLOWED \
    OPTIMIZE="%{optflags}" \
    LDFLAGS_O="%{build_ldflags}"

%check
# the binaries at least start and take their config: a mislinked build dies
# in sim_strncasecmp before printing the banner
printf 'q\n' | timeout 30 BIN/pdp11 > pdp11.log
printf 'set imp num=2\nset hi1 disabled\nq\n' | timeout 30 BIN/h316 > h316.log
grep -q "PDP-11 simulator" pdp11.log
grep -q "H316 simulator" h316.log

%install
install -Dm755 BIN/pdp11 %{buildroot}%{_bindir}/open-simh-pdp11
install -Dm755 -t %{buildroot}%{_libexecdir}/arpanet-zoo BIN/pdp11 BIN/h316
install -Dm755 %{SOURCE3} %{buildroot}%{_bindir}/gt40
install -Dm644 %{SOURCE2} %{buildroot}%{_datadir}/%{name}/gt40.ini

%files
%license LICENSE.txt
%doc README.md
%{_bindir}/open-simh-pdp11
%{_bindir}/gt40
%{_libexecdir}/arpanet-zoo/h316
%{_libexecdir}/arpanet-zoo/pdp11
%{_datadir}/%{name}/

%changelog
* Thu Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 4.1.0-3.20261120
- Build the H316 too and carry aap's IMP/II patches: h316 and the II-enabled
  pdp11 install into %{_libexecdir}/arpanet-zoo for arpanet-zoo.

* Fri Nov 20 2026 Dennis Gilmore <dennis@ausil.us> - 4.1.0-2.20261120
- Require pidp10-clients for the GT40 bootstrap ROM

* Fri Nov 20 2026 Dennis Gilmore <dennis@ausil.us> - 4.1.0-1.20261120
- Initial packaging: the pdp11 simulator as open-simh-pdp11, with a gt40
  launcher
