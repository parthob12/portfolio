#!/usr/bin/env bash
# Prepare a verified Pages artifact. Publishing belongs to GitHub Actions.
set -euo pipefail

portfolio_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required to validate and package the portfolio." >&2
  exit 1
fi

exec python3 -B "$portfolio_root/scripts/package_site.py"
