# Security policy

Report vulnerabilities privately to the maintainer; never post credentials, host addresses or sensitive logs publicly.

Development has a local Docker socket (engine-level authority) and unauthenticated loopback browser tools. Never give it production credentials. Deployment is independently built and CLI-only, without a local Docker socket or shared writable state.

See [deployment security and release gates](deployment/README.md). Both images require build/runtime tests and vulnerability scans before production use. The toolbox assumes a trusted operator, host and release checkout. Remote rootful Docker access effectively grants host administration; prefer rootless targets, short-lived scoped credentials, target-side authorization and external network controls.
