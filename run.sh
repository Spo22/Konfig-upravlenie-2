#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec "${PYTHON:-python3.10}" -m src "$@"
