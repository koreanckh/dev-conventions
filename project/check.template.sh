#!/usr/bin/env bash
set -euo pipefail

# Single verification entry point of the project — copy to `scripts/check`, `chmod +x` it, and point the `verify` parameter in AGENTS.md to this path.
#
# Contract (dev-conventions design §6.3):
#   - Runs without arguments. Exit code 0 = passed.
#   - The inside is free per stack. The goal is not the name but **a single entry point**.
#   - If a script is already in use (`verify-all.sh`, `./gradlew check`), do not create a new one; call it from here or point `verify` straight to it.
#   - Make failure messages specific enough for an agent to read and fix. Say which step broke and why.
#
# Below is an example for a node project. Swap the steps to fit your stack.

cd "$(dirname "${BASH_SOURCE[0]}")/.."

PM="${PM:-pnpm}"   # value of the package-manager parameter

step() {
  echo "▶ $*"
  if ! "$@"; then
    echo "✗ failed: $*" >&2
    exit 1
  fi
}

step "$PM" lint
step "$PM" typecheck
step "$PM" test

echo "✓ check passed"
