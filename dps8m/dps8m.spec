%global gitdate 20261217

Name:           dps8m
Version:        0.1
Release:        1.%{gitdate}%{?dist}
Summary:        Honeywell DPS-8/M simulator, the Multics machine
License:        MIT-0
URL:            https://gitlab.com/dps8m/dps8m
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig(libuv)
# the dnet device (what MIT-MULTICS' IMP link hangs on here)
BuildRequires:  libpcap-devel

%description
DPS8M simulates the Honeywell DPS-8/M (and the 6180/DPS-8) well enough to
run Multics; arpanet-zoo's multics cage boots Multics MR12.8 on it as the
MIT-MULTICS ARPANET host.  The simulator is installed in
%{_libexecdir}/arpanet-zoo, where arpa finds it.

%prep
%autosetup -n %{name}-%{gitdate} -p1

%build
# the root Makefile is the "use gmake" stub; GNUmakefile is the build.
# NO_LTO keeps the flto of Fedora's flags away from its generated sources.
%make_build -f GNUmakefile all NO_LTO=1

%install
install -Dm755 -t %{buildroot}%{_libexecdir}/arpanet-zoo src/dps8/dps8

%files
# MIT-0 per the SPDX headers; LICENSES/ holds the texts of bundled parts
%license LICENSE.md LICENSES
%doc README.md
%{_libexecdir}/arpanet-zoo/dps8

%changelog
* Thu Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 0.1-1.20261217
- Initial packaging for arpanet-zoo: the simulator of MIT-MULTICS.
