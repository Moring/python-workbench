#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
# Archive committed source only.
git archive --format=tar.gz -o dist/python-workbench-source.tar.gz HEAD
printf "Created dist/python-workbench-source.tar.gz from committed source.\n"
