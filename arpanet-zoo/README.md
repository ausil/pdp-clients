# arpanet-zoo packaging

Packages [aap/arpanet-zoo](https://github.com/aap/arpanet-zoo), the
simulated 1970s ARPANET (eight IMPs on Honeywell 316s, nine hosts: TENEX,
TOPS-20, ELF, ITS, WAITS, Multics, this Linux).

## How it is packaged

`arpa` is designed to run from a checkout: every path derives from the
tree it lives in and all state goes to `REPO/run`.  Three downstream
commits (fork `ausil/arpanet-zoo`, regenerate per "Updating") bend that
towards distro life:

1. **`make install` to FHS paths.** The tree installs read-only into
   `%{_datadir}/arpanet-zoo` with `arpa` in `%{_bindir}`; the install
   leaves a `.arpanet-zoo-install` marker naming the state tree, and
   everything that changes — `run/`, the `*.local.json` — goes to
   `%{_sharedstatedir}/arpanet-zoo` instead (users who cannot write it
   fall back to `$XDG_STATE_HOME/arpanet-zoo`; `ARPA_STATE` chooses).
   `dist/systemd/` carries the units (network, `@MACHINE`, web,
   rendezvous) which run as the `arpanet` user over that state tree;
   sysusers and tmpfiles are Sources 3/4 (the pre-install scriptlet
   cannot read the tarball).  Units install disabled.
2. **Prebuilt simulators.** `lib/arpazoo.py:prog()` prefers the
   programs the sister packages install under `%{_libexecdir}/arpanet-zoo`
   (`pdp10-ka/ki/kl` from `ka10-simh`, `h316` and `pdp11` from
   `open-simh`, `dps8` from `dps8m`, `macro11`) and the linux-ncp tree
   from `%{_libexecdir}/linux-ncp`, over what `arpa build` would fetch
   and compile into `ext/`.  Our own libexec directory, never PATH: a
   distro `pdp10-ka` (the PiDP-10's) has no IMP device and must not be
   picked up.  `ARPA_LIBEXEC`/`ARPA_LINUXNCP` name other locations.
   `arpa build` remains for the system-builder sources (tenex-zoo,
   elf-operating-system) and building disks from scratch — hence the
   weak `make`/`gcc`/`git` requires.
3. **The IMP program.** Source 6 is tenex-zoo's `net/`
   (`impcode.simh`, `impconfig.simh`, also made by the snapshot script)
   installed as `%{_datadir}/arpanet-zoo/imp`, which the IMP cage
   prefers over a tenex-zoo checkout.  `network.json`'s `open-simh`
   apply set gains `patches/h316-hi-mod-terminator.patch` (see the
   open-simh package: `SET HI1 DISABLED`, in every generated IMP config,
   crashed the H316 on aarch64).

With everything installed the flow is:

    systemctl enable --now arpanet-zoo        (or arpa up all by hand)
    sudo -u arpanet arpa use NAME
    sudo -u arpanet arpa images fetch

Verified in mock on aarch64: `arpanet` user and state tree from the
scriptlets, units `disabled`, `su` fails (nologin is the point — use
`sudo -u arpanet`), and `arpa up imp2 imp34` brings IMP 2 `up` with real
link traffic, compiling and cloning nothing.

## License

Upstream ships no license file (GitHub reports none; asked aap).  The spec
says `License: UNKNOWN` until that is settled; fine for COPR, not for
Fedora proper.

## Updating

`../../update-snapshot.sh arpanet-zoo` as usual.  The patches apply to a
specific upstream commit; when the snapshot drifts and they conflict,
redo the work in `~/code/pdp/arpanet-zoo` and regenerate:

    git -C ~/code/pdp/arpanet-zoo format-patch -3 -o ~/code/pdp/pdp-clients/arpanet-zoo
    cp ~/code/pdp/arpanet-zoo/dist/systemd/arpanet-zoo.{sysusers,tmpfiles} .

Drop the patches (and Sources 3/4/6, and `%pre`) when upstream absorbs
the install work.  Fork commits are signed as usual (`commit.gpgsign`
is on; never disable it — if gpg fails with a pinentry timeout, answer
the prompt or restart gpg-agent and retry).  Keep the simulator pins in
step with `network.json`: when aap bumps a source's ref or patch series,
refresh the corresponding package's snapshot and patch files (see each
package's README section in the top-level README).
