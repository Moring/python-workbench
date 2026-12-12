#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 ]] || { echo 'Usage: scan-image.sh LOCAL_IMAGE REPORT_DIRECTORY' >&2; exit 2; }
image=$1; out=$2
mkdir -p "$out"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
docker image inspect "$image" > "$out/image-inspect.json"
docker image save "$image" -o "$scratch/image.tar"
trivy --version > "$out/trivy-version.txt"
grype version > "$out/grype-version.txt"
syft version > "$out/syft-version.txt"
# Scan the identical saved image with independent databases. No ignore-unfixed flag.
trivy image --input "$scratch/image.tar" --scanners vuln --list-all-pkgs \
  --format json --output "$out/trivy.json" --exit-code 0
syft "docker-archive:$scratch/image.tar" -o "cyclonedx-json=$out/sbom.cdx.json"
syft "docker-archive:$scratch/image.tar" -o "syft-json=$out/sbom.syft.json"
grype "sbom:$out/sbom.syft.json" -o json > "$out/grype.json"
python3 "$(dirname "$0")/gate.py" "$out"
