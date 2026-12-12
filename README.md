# Python Workbench

Open-source, terminal-first development and deployment tooling for Python applications and containerized stacks. Two independently built toolboxes, one repository, one release version, MIT licensed.

| Workbench | Purpose | Launcher |
| --- | --- | --- |
| [Development](development/README.md) | Edit, debug, test and prepare releases | `./dev` |
| [Deployment](deployment/README.md) | Verify signed images and deploy to remote Docker Compose | `./deploy` |

## Quick start

Use a native Linux Docker engine (or Docker Desktop with Linux containers), Bash and optionally Go Task. From the repository root:

```bash
task doctor
task dev:build
task dev:up
./dev
# Existing task build/up/shell/test commands still work.
```

Finish application tests, commit the release, and build, scan, sign and publish the application image through trusted CI. Stop development before accessing production credentials. Review the official Debian base digest and build the deployment toolbox:

```bash
task down
docker buildx imagetools inspect debian:trixie-slim
./deploy build 'debian:trixie-slim@sha256:<reviewed-digest>'
./deploy test ./projects/my-api
./deploy shell ./projects/my-api /path/to/dedicated-auth
```

## Layout

```text
python-workbench/
├── VERSION / CHANGELOG.md / LICENSE.md / SECURITY.md
├── Taskfile.yml
├── dev / deploy
├── development/   # Dockerfile, Compose, tools, tests
├── deployment/    # independent Dockerfile, SSH policy, release tools, tests
├── scripts/       # repository-level scripts
├── projects/      # ignored application checkouts
└── state/         # ignored development state
```

Root .env, projects, state, backups and Compose project/service names remain unchanged. Development retains its existing local image name with a versioned alias; deployment has its own versioned image. Both use VERSION as OCI metadata. Version 0.2.0 is pending validation, not yet a published release. Tag one tested commit for both toolboxes; publish only after native build/runtime tests, vulnerability scans and review.

`task source:package` archives committed source from a Git checkout. `task deploy:static` runs offline tests. `task test:all PROJECT_DIR=./projects/my-api` requires the running development container and a built deployment image. No production operation is automatic.

See [security policy](SECURITY.md), [changelog](CHANGELOG.md) and [MIT license](LICENSE.md).

Both workbenches share a daily security pipeline. See [vulnerability management](security/README.md) and `task security:upstream` / `task security:scan IMAGE=...`.
