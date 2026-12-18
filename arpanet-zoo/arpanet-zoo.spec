%global gitdate 20261217

Name:           arpanet-zoo
Version:        0.1
Release:        4.%{gitdate}%{?dist}
Summary:        A small ARPANET of the 1970s under emulation: eight IMPs, nine hosts
License:        UNKNOWN
URL:            https://github.com/aap/arpanet-zoo
# ./make-git-snapshot.sh
Source0:        %{name}-%{gitdate}.tar.bz2
Source1:        make-git-snapshot.sh
# copies of dist/systemd/{arpanet-zoo.sysusers,arpanet-zoo.tmpfiles} from
# the (patched) tarball: the pre-install scriptlet needs them before the
# package's own files are on disk; the install section installs the tree's
# copies via make
Source3:        arpanet-zoo.sysusers
Source4:        arpanet-zoo.tmpfiles
# rpmlint exceptions for local/review runs (see the file's comments)
Source5:        %{name}.rpmlintrc
# tenex-zoo's net/ (impcode.simh, impconfig.simh) installed as
# %%{_datadir}/arpanet-zoo/imp: the IMP program of the packaged install;
# the IMP cage falls back to a tenex-zoo checkout only when it is missing.
# Also made by make-git-snapshot.sh
Source6:        %{name}-imp-%{gitdate}.tar.bz2

# ausil/arpanet-zoo, until aap weighs in: make install to FHS paths (tree
# in /usr/share, state in /var/lib behind the .arpanet-zoo-install marker,
# sysusers/tmpfiles, systemd units), and the preference for the packaged
# prebuilt simulators.  Regenerate from ~/code/pdp/arpanet-zoo when the
# snapshot drifts, and keep it in step with network.json's pins (see the
# package README).
Patch0:         0001-make-install-to-FHS-paths-packaged-on-every-machine-.patch
Patch1:         0002-cages-prefer-the-packaged-prebuilt-simulators.patch
Patch2:         0003-patches-h316-hi-mod-terminator-for-the-open-simh-sou.patch
Patch3:         0004-tmux-give-the-server-a-real-shell.patch
Patch4:         0005-tenex-zoo-seed-the-working-checkout-from-the-package.patch

BuildArch:      noarch

BuildRequires:  python3
BuildRequires:  make
BuildRequires:  systemd-rpm-macros

# arpa runs the nodes in its own tmux server.  The simulators come from the
# sister packages built here for the same pins and patches as network.json:
# ka10-simh (pdp10-ka/ki/kl), open-simh (h316, pdp11 with the ISI II
# device), dps8m, macro11 and linux-ncp, all installing their programs
# under %%{_libexecdir}/arpanet-zoo (and linux-ncp's tree under
# %%{_libexecdir}/linux-ncp), where arpa finds them.  With them installed
# arpa needs no compiler and fetches nothing to run.  Building systems from
# source (tenex-zoo, elf-operating-system, the ITS disassembler) remains
# arpa build's job: make and a C compiler stay weak requires.
Requires:       python3
Requires:       tmux
Requires:       ka10-simh
Requires:       open-simh
Requires:       dps8m
Requires:       macro11
Requires:       linux-ncp
Requires:       tenex-zoo
# arpa tty, arpa images fetch, the line bridges, arpa deploy/machines, and
# arpa build of the system-builder sources
Recommends:     make
Recommends:     gcc
Recommends:     git
Recommends:     telnet
Recommends:     curl
Recommends:     unzip
Recommends:     rsync
Recommends:     openssh-clients
Requires(pre):  systemd
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd

%description
arpanet-zoo runs a simulated ARPANET of the early 1970s from one
description file: eight IMPs (the original IMP program on simulated
Honeywell 316s) carry nine hosts of six kinds - BBN TENEX, SRI-AIC,
TOPS-20, ELF, ITS, WAITS, Multics and this Linux host - over the 1972-73
backbone from SRI to BBN.  The arpa command generates the IMP configs and
host tables, starts and stops the nodes in a tmux server of its own, and
gets you onto their consoles:

    arpa graph          the topology with states
    arpa images fetch   the prebuilt disk images (needs network)
    arpa up all
    arpa telnet BBN-TENEX

The simulators are the system-installed ones (the sister packages this
repo builds for arpanet-zoo's pins); nothing is compiled or fetched to
run.  The tree lives read-only in %{_datadir}/arpanet-zoo; everything
that changes (run/, the disks, the *.local.json) is in
%{_sharedstatedir}/arpanet-zoo, owned by the arpanet user.  The systemd
units install disabled:

    systemctl enable --now arpanet-zoo              arpa up/down all
    systemctl enable --now arpanet-zoo-web          the control room
    sudo -u arpanet arpa images fetch

Nodes on other machines are driven over ssh from the control, or run
arpanet-zoo@MACHINE there; arpanet-zoo-rendezvous is the NAT rendezvous
server for one public machine.

%prep
%autosetup -n %{name}-%{gitdate} -p1

%check
# the offline test suites (tests/view.py, tests/historical.py)
%{__python3} arpa test --view
%{__python3} arpa test --historical

%install
%{__make} install DESTDIR=%{buildroot} PREFIX=%{_prefix} PYTHON=%{__python3} \
    SYSTEMDDIR=%{_unitdir} SYSUSERSDIR=%{_sysusersdir} \
    TMPFILESDIR=%{_tmpfilesdir}
tar -C %{buildroot}%{_datadir}/%{name} -xjf %{SOURCE6}
# cage and test helpers upstream ships 644 with a shebang: run-or-import
# scripts get the bit back so rpmlint's non-executable-script stays quiet
find %{buildroot}%{_datadir} -name '*.py' -exec grep -l '^#!' {} + |
    xargs -r chmod 755
# the state directory belongs to tmpfiles (and StateDirectory= in the units),
# not to the RPM
rm -rf %{buildroot}%{_sharedstatedir}/arpanet-zoo

%pre
# the arpanet user and the state directory must exist before install
%sysusers_create_package %{name} %{SOURCE3}
%tmpfiles_create_package %{name} %{SOURCE4}

%post
%systemd_post arpanet-zoo.service arpanet-zoo@.service arpanet-zoo-web.service arpanet-zoo-rendezvous.service

%preun
%systemd_preun arpanet-zoo.service arpanet-zoo@.service arpanet-zoo-web.service arpanet-zoo-rendezvous.service

%postun
# deliberately no restart-on-upgrade: a cold start boots eight
# IMPs and nine hosts, so an RPM upgrade must not bounce a running net
%systemd_postun arpanet-zoo.service arpanet-zoo@.service arpanet-zoo-web.service arpanet-zoo-rendezvous.service

%files
# upstream ships no license file yet (asked aap; see package README)
%{_bindir}/arpa
%{_datadir}/arpanet-zoo/
%{_unitdir}/arpanet-zoo.service
%{_unitdir}/arpanet-zoo@.service
%{_unitdir}/arpanet-zoo-web.service
%{_unitdir}/arpanet-zoo-rendezvous.service
%{_sysusersdir}/arpanet-zoo.sysusers
%{_tmpfilesdir}/arpanet-zoo.tmpfiles

%changelog
* Thu Dec 17 2026 Dennis Gilmore <dennis@ausil.us> - 0.1-1.20261217
- Initial packaging: make install to FHS paths (tree in /usr/share, state
  in /var/lib via the .arpanet-zoo-install marker), arpanet user through
  sysusers, tmpfiles for the state directory, four systemd units installed
  disabled; the simulators (pdp10-ka/ki/kl, h316, pdp11, dps8, macro11,
  ncpd) come from the sister packages, nothing is compiled at run time.
