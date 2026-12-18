# pidp11-webdesktop packaging notes

Upstream: <https://github.com/cdaters/pidp11-webdesktop> — a browser desktop for
exploring a PDP-11 (terminals, Tektronix plots, LP11/PC11 output, reference
desk).  Go service on the server side, Vite/TypeScript on the browser side.

## Two sources, because upstream builds nothing ahead of time

`make-git-snapshot.sh` gives the ordinary upstream HEAD snapshot.  Upstream
then generates two things on demand, and a COPR build has no network, so
`make-offline-bundle.sh` builds them here and ships them as
`pidp11-webdesktop-offline-YYYYMMDD.tar.xz`:

- `static/` — the compiled browser assets.  `npm run build:server` runs
  `tsc --noEmit`, `vite build` and `scripts/standalone.mjs`, then
  `scripts/embed-assets.mjs` copies `dist/index.html` and `dist/assets/` into
  `internal/web/static/`, which `internal/web/assets.go` pulls into the
  executable with `go:embed`.
- `vendor/` — `go mod vendor`, i.e. `github.com/coder/websocket` and nothing else.

Run it after any snapshot or patch change (that is what `update-snapshot.sh`
does); it needs network, `nodejs` >= 22.18 with npm, and `golang`.
`npm ci --ignore-scripts` on purpose: `@playwright/test` is a devDependency and
its postinstall wants to download browsers, which the RPM build never uses.

Because the spec never runs npm, **the RPM build needs only golang**, so it
builds wherever Go does — including riscv64, where the frontend could not be
built at all: Vite 8 is rolldown-backed and neither `@rolldown/binding-*` nor
`lightningcss-*` ships a riscv64 binary.  Only the *generation* of the offline
bundle is limited to arches that have those bindings (x86_64, aarch64).

## What is installed

- `/usr/bin/pidp11-webdesktop` — the mock-only desktop, for exploring the views
  with no hardware: `pidp11-webdesktop -listen 127.0.0.1:8080`, then
  `http://127.0.0.1:8080/?backend=mock`.
- `/usr/bin/pidp11-webdesktop-service` — the optional companion service
  (`provision|check|serve|status|attach|detach`).
- `pidp11-webdesktop.service`, installed **disabled**; provisioning writes
  `/etc/pidp11-webdesktop` (config, self-signed certificate, tokens) and the
  unit refuses to start without cgroup v2 memory containment
  (`-require-memory-limit`), so `enable --now` alone will not work.  Upstream's
  `packaging/configure.sh` documents the intended three-argument provisioning.
- a `sysusers.d` fragment for the `pidp11-webdesktop` user the unit runs as.

Upstream's own `/opt/pidp11-webdesktop` release layout (`packaging/install.sh`,
`select-release.sh`, ...) is not used by the RPM; the unit patch below is the
only thing it needs to fit the packaged paths.

## Patch

`0001-packaging-run-the-systemd-unit-from-the-packaged-usr.patch` — point
`ExecStart` at `/usr/bin/pidp11-webdesktop-service` instead of
`/opt/pidp11-webdesktop/current/webdesktop-service`.

## Not packaged

`cmd/` also carries about sixteen laboratory and diagnostic entry points
(`terminal-lab`, `local-modem`, `model-gateway`, `terminal-pilot`,
`realcons-lab`, `observe-*`, `m43-probe`, ...).  They are lab fixtures with
their own configuration and safety notes, not desktop features, so they stay
out of the package.  Add them to `%build`/`%files` if you ever want one.

`%check` runs `go test ./...` (28 packages, all pass offline); the TypeScript,
integration and Playwright suites are not run because no npm install happens.
