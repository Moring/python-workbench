#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/../.."
for f in deploy deployment/scripts/verify-image deployment/scripts/self-test deployment/scripts/deploy-release; do bash -n "$f"; done
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cat > "$scratch/cosign" <<'MOCK'
#!/bin/sh
printf '%s\n' "$@"
MOCK
chmod +x "$scratch/cosign"
export PATH="$scratch:$PATH"
if deployment/scripts/verify-image ghcr.io/test/app:latest id https://issuer.invalid >/dev/null 2>&1; then exit 1; fi
if deployment/scripts/verify-image 'ghcr.io/test/app@sha256:bad' id https://issuer.invalid >/dev/null 2>&1; then exit 1; fi
image="ghcr.io/test/app@sha256:$(printf '%064d' 0)"
actual=$(deployment/scripts/verify-image "$image" 'exact-identity' https://issuer.invalid)
expected=$(printf '%s\n' verify --certificate-identity exact-identity --certificate-oidc-issuer https://issuer.invalid "$image")
[[ $actual == "$expected" ]]
if deployment/scripts/deploy-release default test /dev/null id https://issuer.invalid >/dev/null 2>&1; then exit 1; fi
printf 'Shell syntax and mocked signature argument/negative tests passed.\n'
