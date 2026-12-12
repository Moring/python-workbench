# Python Workbench — deployment

Independent CLI-only container for deploying reviewed, signed OCI artifacts to remote Docker Compose. Shares the repository VERSION and MIT license, not the development container's image, writable state or credentials.

## Build and handoff

From the repository root, as a non-root user on a trusted local Docker host:

```bash
docker buildx imagetools inspect debian:trixie-slim
./deploy build 'debian:trixie-slim@sha256:<reviewed-64-hex-digest>'
task deploy:static
./deploy test ./projects/my-api
task down
./deploy shell ./projects/my-api /path/to/dedicated-auth
```

Build and test the application in CI, scan and sign its immutable runtime image, and publish it to an OCI registry before deployment. Use a separately permissioned, trusted release checkout. The deployment shell mounts that checkout read-only at /workspace/project. Its home and temporary directories are ephemeral. The launcher mounts only known_hosts (verified fingerprint out of band) and optional id_deploy from the dedicated auth directory; use mode 0600 for the key and scoped short-lived identities. No production credentials belong in development state.

Inside the deployment shell:

```bash
docker context create staging --docker 'host=ssh://deploy@staging.example.com'
docker --context staging info
export APP_IMAGE='ghcr.io/your-org/my-api@sha256:<64-hex-digest>'
export CERT_ID='https://github.com/your-org/my-api/.github/workflows/release.yml@refs/heads/main'
export OIDC_ISSUER='https://token.actions.githubusercontent.com'
verify-image "$APP_IMAGE" "$CERT_ID" "$OIDC_ISSUER"
deploy-release staging my-api compose.release.yaml "$CERT_ID" "$OIDC_ISSUER"
```

Copy and adapt examples/compose.release.yaml into the application release first. Review every service and configuration; the helper requires exact signing identity for all images, digest references, SSH contexts, and rejects selected unsafe Compose features. It is not a complete policy engine, nor an atomic verification/apply transaction. Target-side enforcement is necessary. A failed health check does not trigger automatic rollback; redeploy the previously approved signed digest explicitly. Use short-lived registry tokens via docker login --password-stdin if required.

## Security and release gates

No local Docker socket, browser services, AI, privileged runtime, host namespaces or published ports. Non-root UID/GID, read-only root filesystem, all capabilities dropped, no-new-privileges, bounded temporary filesystems and CPU/memory/PID limits. Strict SSH host checks; no agent forwarding or password login. The default bridge permits outbound network access; enforce egress policy and block cloud metadata externally. A remote rootful Docker engine grants host-level authority; prefer dedicated rootless targets and target-side authorization. Read-only mounts still expose contents to the container.

Debian signed package repositories are used instead of arbitrary binary downloads; the package inventory is recorded under /opt/deploy/packages.tsv. Review and pin package snapshots/versions in addition to the base digest before a reproducible production release.

Before releasing: build and runtime-test on native amd64 and arm64; scan both images; generate SBOM and provenance; verify registry access, real signatures, unknown-host rejection, staging deployment and rollback. Test failure cases for wrong signers, mutable tags and unsafe Compose configuration. Kubernetes, Helm, OpenTofu, Ansible and cloud CLI profiles are future work. No production-readiness claim is made for this unvalidated initial version.

See [vulnerability management](../security/README.md) for Cosign 3.1.6, the optional hardened base candidate and mandatory scan gates.
