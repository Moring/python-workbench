# Security policy

Report vulnerabilities privately to the maintainer; never post credentials, host addresses or sensitive logs publicly.

Development has a local Docker socket (engine-level authority) and unauthenticated loopback browser tools. Never give it production credentials. Deployment is independently built and CLI-only, without a local Docker socket or shared writable state.

See [deployment security and release gates](deployment/README.md). Both images require build/runtime tests and vulnerability scans before production use. The toolbox assumes a trusted operator, host and release checkout. Remote rootful Docker access effectively grants host administration; prefer rootless targets, short-lived scoped credentials, target-side authorization and external network controls.

## Continuous vulnerability policy

Both workbenches, including the optional AI development variant, use the same security process. Fresh builds pull current bases and upgrade signed OS packages. Native binary releases and scanners have reviewed version/checksum locks (ttyd uses its upstream release checksum file; an independent pinned checksum is still required for release). Daily GitHub Actions builds and scans on native amd64/arm64, on pull requests and on main, produce Trivy and Grype reports and a Syft SBOM. HIGH/CRITICAL findings in either scanner block the security job, including unfixed findings. Review medium, low, unknown severity and coverage gaps manually; no claim of zero vulnerabilities is implied. Scanning is not a substitute for target host updates or a complete exploitability assessment.

See [security/README.md](security/README.md) for scope and remediation. Before marking a release latest, review reports for the exact images distributed; enforce required checks in GitHub branch/release policy. The workflow does not publish images or releases automatically.
