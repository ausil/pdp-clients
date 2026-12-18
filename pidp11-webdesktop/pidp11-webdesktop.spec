%global gitdate 20261212

# -trimpath -ldflags='-s -w' leaves no DWARF, so debuginfo/debugsource come out empty.
%global debug_package %{nil}

Name:           pidp11-webdesktop
Version:        0.5.0
Release:        1.%{gitdate}%{?dist}
Summary:        Browser desktop for exploring a PDP-11: terminals, vector graphics and device output
# Original code MIT; github.com/coder/websocket (the one Go dependency) ISC.
# The bundled browser assets are MIT (xterm.js, Vite boilerplate).
License:        MIT AND ISC
URL:            https://github.com/cdaters/pidp11-webdesktop
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh
# Compiled browser assets (internal/web/static) and the Go vendor tree, both
# of which upstream generates on demand and COPR cannot fetch.
# ./make-offline-bundle.sh
Source2:        %{name}-offline-%{gitdate}.tar.xz
Source3:        make-offline-bundle.sh
Source4:        %{name}.sysusers
# systemd unit for the packaged /usr/bin binary rather than the /opt layout
# upstream's own installer scripts use
Patch0:         0001-packaging-run-the-systemd-unit-from-the-packaged-usr.patch

BuildRequires:  golang
BuildRequires:  systemd-rpm-macros
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd
# xdg-open for the loopback URL the mock desktop prints
Recommends:     xdg-utils

%description
PiDP-11 Web Desktop is a browser workspace for exploring a PDP-11: vintage
terminal personalities (VT52, VT100, a VT220 subset, ASR-33 paper), Tektronix
4010 vector graphics, LP11 printer and PC11 paper tape observation, and an
offline historical reference desk.  The Go service stays small and serves its
own compiled browser assets from a single executable, so the target needs no
graphical desktop, Node runtime, database or container.

This package ships two programs:

* pidp11-webdesktop - the mock-only desktop on a loopback port, for exploring
  the views with no Pi, guest disk or model (http://127.0.0.1:8080/?backend=mock)
* pidp11-webdesktop-service - the optional companion service for an explicitly
  prepared guest line.  It must be provisioned before it will start, and the
  shipped systemd unit is installed disabled.

%prep
%autosetup -n %{name}-%{gitdate} -p1
%setup -q -T -D -a 2 -n %{name}-%{gitdate}

%build
# Everything comes from Source2: no npm install, no module download.
cp -a %{name}-offline-%{gitdate}/static/. internal/web/static/
cp -a %{name}-offline-%{gitdate}/vendor .
export GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local CGO_ENABLED=0
go build -trimpath -ldflags='-s -w' -o bin/pidp11-webdesktop ./cmd/webdesktop
go build -trimpath -ldflags='-s -w' -o bin/pidp11-webdesktop-service \
    ./cmd/webdesktop-service

%check
export GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local CGO_ENABLED=0
go test ./...

%install
install -Dm755 bin/pidp11-webdesktop %{buildroot}%{_bindir}/pidp11-webdesktop
install -Dm755 bin/pidp11-webdesktop-service \
    %{buildroot}%{_bindir}/pidp11-webdesktop-service
install -Dm644 packaging/pidp11-webdesktop.service \
    %{buildroot}%{_unitdir}/pidp11-webdesktop.service
install -Dm644 %{SOURCE4} %{buildroot}%{_sysusersdir}/%{name}.conf

%post
%systemd_post pidp11-webdesktop.service

%preun
%systemd_preun pidp11-webdesktop.service

%postun
%systemd_postun_with_restart pidp11-webdesktop.service

%files
%license LICENSE licenses/
%doc README.md THIRD_PARTY_NOTICES.md ACKNOWLEDGMENTS.md PHILOSOPHY.md
%{_bindir}/pidp11-webdesktop
%{_bindir}/pidp11-webdesktop-service
%{_unitdir}/pidp11-webdesktop.service
%{_sysusersdir}/%{name}.conf

%changelog
* Sat Dec 12 2026 Dennis Gilmore <dennis@ausil.us> - 0.5.0-1.20261212
- Initial packaging
