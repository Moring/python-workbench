# Workbench vulnerability management

Audit date: 2026-12-12. Source-level advisory review and upstream release resolution are not a completed image scan.

- Debian's tracker lists CVE-2026-39395, CVE-2026-24122 and CVE-2026-22703 as unresolved for trixie's Cosign 2.5.0-2. Replace it with upstream 3.1.6 (November 25 security release), pinned per native architecture by the upstream release asset SHA256. See https://security-tracker.debian.org/tracker/source-package/cosign and https://github.com/sigstore/cosign/releases/tag/v3.1.6.
- Debian security advisories include recent glibc, OpenSSL, rsync and Docker updates. Both images upgrade installed OS packages at build; exact resolved versions are recorded. See https://www.debian.org/security/.
- Development native tool locks cover Neovim, code-server, Task, tree-sitter, ttyd, k9s, LazyDocker, LazyGit and Yazi. Development follows upstream Python and Node dependencies on fresh builds; Python/npm transitive versions are recorded. Caddy and uv come from their upstream OCI images. The latest release is not necessarily vulnerability-free.
- For a hardened candidate, authenticate with docker login dhi.io, inspect dhi.io/debian-base:trixie-dev, then pass the reviewed digest to ./deploy build. Compare its fully assembled image against the Debian candidate with the same scanners. DHI needs a Docker account; public CI uses Debian by default. Hardened package coverage varies; neither candidate is approved until scans and tests pass.
- Trivy scans OS, Python, npm and detectable embedded Go components. Syft inventories packages and Grype independently matches advisories. Opaque static binaries, bundled editor assets, native libraries, plugins and extensions may lack complete metadata. The ttyd release has no GitHub asset digest; its upstream checksum is checked, but independent provenance/pinning remains a gap.
- Project environments, mounted development state, locally upgraded plugins/extensions, Docker host/remote host kernels and engines, and AI providers are not included in clean image scans. Audit them separately. In the development shell run pip-audit for each activated project, inspect npm audit for its lockfiles, and review extension/plugin upstream advisories before updates. Do not mount private projects or secrets into public CI.

Run locally (requires Docker and Python 3.12+):
```bash
python3 security/install-scanners.py "$HOME/.local/bin"
export PATH="$HOME/.local/bin:$PATH"
task security:upstream
task security:scan IMAGE=python-workbench-deploy:0.2.0
```
Inspect dist/security/summary.json, full scanner JSON, SBOMs and image identity. CI rebuilds every variant daily, records artifacts for 30 days, and reports pinned-release drift. Update locks in a reviewed PR, rerun tests and scans, and publish only the exact approved image digests. No automatic production deployment, no auto-merge, and no automatic CVE suppressions. Rebuild and retest both workbenches for shared security releases.
