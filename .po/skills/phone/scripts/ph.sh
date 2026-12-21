#!/usr/bin/env bash
set -euo pipefail

readonly REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../../.." && pwd)"

export PATH="$REPO_DIR/.tools/sdk/platform-tools:$PATH"
PYTHONPATH="$REPO_DIR/sms/linux" exec python3 "$REPO_DIR/cli/ph.py" "$@"
