%global gitdate 20261217

Name:           macro11
Version:        0.1
Release:        1.%{gitdate}%{?dist}
Summary:        MACRO-11 cross assembler for PDP-11 RT-11 and RSX targets
License:        BSD-3-Clause
URL:            https://gitlab.com/Rhialto/macro11
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh

BuildRequires:  gcc
BuildRequires:  make

%description
macro11 assembles PDP-11 MACRO-11 sources into RT-11 object modules; it
is the assembler arpanet-zoo's ELF cage uses to build the ELF system with
its own host table.  The program is installed in
%{_libexecdir}/arpanet-zoo, where arpa finds it: it is the variant built
from arpanet-zoo's pin, and a general-purpose macro11 belongs on the PATH.

%prep
%autosetup -n %{name}-%{gitdate} -p1

%build
# the Makefile's own WARNS/OPT via ?=, so the distribution flags carry it
%make_build all CFLAGS="%{optflags} -std=gnu99" LDFLAGS="%{build_ldflags}"

%install
install -Dm755 -t %{buildroot}%{_libexecdir}/arpanet-zoo macro11
install -Dm755 -t %{buildroot}%{_libexecdir}/arpanet-zoo dumpobj

%check
%make_build tests CFLAGS="%{optflags} -std=gnu99" LDFLAGS="%{build_ldflags}"

%files
%license LICENSE
%doc README CHANGES
%{_libexecdir}/arpanet-zoo/macro11
%{_libexecdir}/arpanet-zoo/dumpobj

%changelog
* Wed Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 0.1-1.20261217
- Initial packaging for arpanet-zoo: the assembler its ELF cage builds with.
