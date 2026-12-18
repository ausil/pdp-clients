%global gitdate 20261217

Name:           linux-ncp
Version:        0.1
Release:        1.%{gitdate}%{?dist}
Summary:        ARPANET NCP for Linux, and IMP-host interface to SIMH
License:        UNKNOWN
URL:            https://github.com/larsbrinkhoff/linux-ncp
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh

# aap's work, from the arpanet-zoo checkout (patches/): TENEX fixes, the
# FTP client, the mail server, closing dead connections; and arpanet-zoo
# needs the whole patched set, keep the three in step with its network.json
Patch0:         linux-ncp.patch
Patch1:         linux-ncp-ready.patch
Patch2:         linux-ncp-stale.patch

BuildRequires:  gcc
BuildRequires:  make

%description
Lars Brinkhoff's NCP: a user-space implementation of the ARPANET Network
Control Program for Linux.  ncpd speaks to an IMP interface (a patched
SIMH simulator's host sockets) and to applications over a local socket;
the ncp-* tools (telnet, ftp, mail server, ping...) are its clients.
arpanet-zoo runs it as its LINUX host and as the NCP in front of
MIT-MULTICS.

The programs are installed in %{_libexecdir}/linux-ncp, keeping the src/
and apps/ layout the arpanet-zoo linux cage's run.sh expects; arpa finds
the tree there.

%prep
%autosetup -n %{name}-%{gitdate} -p1

%build
%make_build -C src CC=%{__cc} CFLAGS="%{optflags}"
%make_build -C apps CC=%{__cc} CFLAGS="%{optflags} -I../src" LDFLAGS="%{build_ldflags}"

%install
install -Dm755 -t %{buildroot}%{_libexecdir}/linux-ncp/src src/ncpd
install -Dm755 -t %{buildroot}%{_libexecdir}/linux-ncp/apps apps/ncp-*

%files
# upstream ships no license file (ncp.c carries Krehbiel's BSD-style
# notice; asked larsbrinkhoff)
%doc README.md
%{_libexecdir}/linux-ncp/

%changelog
* Thu Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 0.1-1.20261217
- Initial packaging for arpanet-zoo: ncpd and the ncp-* clients, with
  aap's TENEX fixes, FTP client and mail server.
