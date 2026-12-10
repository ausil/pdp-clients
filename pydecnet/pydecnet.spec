Name:           pydecnet
Version:        1.1.1
Release:        1%{?dist}
Summary:        DECnet Phase II/III/IV protocol stack in pure Python
BuildArch:      noarch
License:        BSD-3-Clause AND MIT
URL:            https://github.com/pkoning2/pydecnet
# ./make-git-snapshot.sh archives the pydecnet/ subtree at the release
# commit.  Upstream marks releases(kits) in decnet/version.py instead of
# tagging. V1.1.1 (2026-03-16) is the latest.
Source0:        %{name}-%{version}.tar.bz2
Source1:        make-git-snapshot.sh

BuildRequires:  git
BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel

# Optional features, upstream extras_require plus the ctypes pcap link:
#   libpcap            Ethernet links (decnet/pcap.py dlopens it)
#   python3-daemon     pydecnet --daemon
#   python3-pyyaml     YAML --log-config files
#   python3-python-pam PAM authentication for incoming connections
#   python3-pyserial   async DDCMP over a real UART
# (The uart extra also wants Adafruit_BBIO, not packaged in Fedora.)
Recommends:     libpcap
Recommends:     python3-daemon
Recommends:     python3-pyyaml
Recommends:     python3-python-pam
Recommends:     python3-pyserial

%description
PyDECnet is a pure Python implementation of the DECnet protocol stack,
conforming to the Digital Network Architecture Phase II, III and IV.  It
runs as a DECnet router or end node over Ethernet (pcap or TAP), GRE,
DDCMP (TCP, UDP, UART or a synchronous framer) and Multinet-over-TCP
links.

  pydecnet          node daemon: routing, NSP, MOP, HTTP monitoring, mapper
  ncp               NCP console against a running node
  dnping            DECnet ping
  tlk               DECnet talk
  rcclient          MOP console carrier client
  mirror-daemon     standalone mirror (LOOP) service
  nft               DECnet file transfer, installed in
                    %{_libexecdir}/%{name} because /usr/bin/nft is nftables

External applications use the node's services through its JSON API.

%prep
%autosetup -n %{name}-%{version} -p1

%build
%pyproject_wheel

%install
%pyproject_install
install -d %{buildroot}%{_libexecdir}/%{name}
mv %{buildroot}%{_bindir}/nft %{buildroot}%{_libexecdir}/%{name}/nft

%files
%license LICENSE Leaflet-LICENSE Leaflet-Arc-LICENSE.md
%doc README.txt CHANGES.txt doc/ samples/
%{python3_sitelib}/decnet*
%{python3_sitelib}/applications/
%{python3_sitelib}/crc.py
%dir %{python3_sitelib}/__pycache__
%{python3_sitelib}/__pycache__/crc.*
%{_bindir}/pydecnet
%{_bindir}/ncp
%{_bindir}/dnping
%{_bindir}/tlk
%{_bindir}/rcclient
%{_bindir}/mirror-daemon
%dir %{_libexecdir}/%{name}
%{_libexecdir}/%{name}/nft

%changelog
* Fri Nov 27 2026 Dennis Gilmore <dennis@ausil.us> - 1.1.1-1
- Initial packaging
