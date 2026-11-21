Name:           rpdp
Version:        1.0
Release:        7%{?dist}
Summary:        Launch terminal simulators connected to a remote PiDP-10
License:        MIT
URL:            https://github.com/obsolescence/rpdp
BuildArch:      noarch
Source0:        rpdp
Source1:        rpdp.conf
Source2:        ssv22.iml
Source3:        LICENSE

# Terminal programs that `rpdp` starts.
Requires:       openssh-clients
Requires:       telnet
Requires:       tvcon
Requires:       vt05
Requires:       terminal-simulator
Requires:       tek4010
Requires:       sImlac
Requires:       xdg-utils
Requires:       open-simh
# sty (the Teletype with sounds) comes from the PiDP-10 client support.
Requires:       pidp10-clients
# t30dpy (Type 30 displays), tapevis (paper tape) and ad1 for the PiDP-1.
Requires:       pidp1-mods-clients
# The Type 30 displays fall back to p7sim when t30dpy is missing.
Recommends:     p7sim
Recommends:     lxterminal

%description
rpdp turns a desktop, laptop or second Raspberry Pi into terminals for a
PiDP-10, PiDP-11, PiDP-8 or PiDP-1 elsewhere on the network: Knight TV, DEC VT-52, Datapoint 3300,
Tektronix 4010, Imlac, GT40 and Teletype consoles.  Run `rpdp vt52`, `rpdp tvcon`
and so on, after setting the PiDP-10's host name and user in /etc/rpdp.conf.

This is the same interface as the rpdp scripts from obsolescence/rpdp, but
uses the terminal programs packaged for the distribution instead of the
binaries bundled in that repository.

%prep
cp -p %{SOURCE3} .

%build

%install
install -Dm755 %{SOURCE0} %{buildroot}%{_bindir}/rpdp
install -Dm644 %{SOURCE1} %{buildroot}%{_sysconfdir}/rpdp.conf
install -Dm644 %{SOURCE2} %{buildroot}%{_datadir}/rpdp/ssv22.iml

%files
%license LICENSE
%{_bindir}/rpdp
%config(noreplace) %{_sysconfdir}/rpdp.conf
%{_datadir}/rpdp/

%changelog
* Sat Nov 21 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-7
- PiDP-1: require pidp1-mods-clients; the Type 30 displays use t30dpy,
  falling back to p7sim (now only recommended)
- PiDP-1: add rpdp tape (tapevis, with the tapes on the client) and
  rpdp ad1 (the remote ad1 debugger, PORT_AD1)

* Sat Nov 21 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-6
- PiDP-1: add type30c and type30d (Type 30 screens on ports 3402, 3403)
  and web, the pdpsrv front end on port 8080
- PiDP-8: the con line (ssh in and run pidp8i, the console session) and
  rpdp sim 8, with PIDP8_USER; TSS/8's telnet port 4000 is the only one
  the PiDP-8 opens, and only when booted into TSS/8
- PiDP-1: rpdp sim 1, the command port 1040 over ssh, so the port stays
  off the network; PIDP1_USER

* Fri Nov 20 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-5
- PiDP-11 terminals take a line: dz (telnet to the DZ11 mux, the default)
  or con (ssh in and run pdp11, the simh console); rpdp vt100 con uses
  the VT100's default system, the PiDP-11
- Add rpdp sim 11 for the PiDP-11's simh console, and PIDP11_USER
- Add vt52f, the full screen VT52
- Accept dp3300-ascii, as pdp does

* Fri Nov 20 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-4
- Add rpdp pdp6, which attaches to the PiDP-10's PDP-6 console session
- Imlac on the PiDP-10 is ITS line 7, port 10016 (was 10003)
- Accept sim, console and sty, the names pdp uses on the PiDP-10

* Fri Nov 20 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-3
- Require pidp10-clients for sty and the Teletype sounds

* Fri Nov 20 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-2
- Add rpdp gt40, the GT40 terminal from open-simh (PORT_GT40, default 10019)

* Sat Nov 07 2026 Dennis Gilmore <dennis@ausil.us> - 1.0-1
- Initial packaging of the rpdp launcher scripts
