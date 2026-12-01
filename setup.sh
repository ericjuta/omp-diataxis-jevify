#!/bin/sh
# Install omp-diataxis-jevify and vendored diataxis skills into a skills directory. Idempotent.
set -eu

REPO_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
TARGET_DIR="${1:-$HOME/.agents/skills}"

mkdir -p "$TARGET_DIR"

rm -rf "$TARGET_DIR/omp-diataxis-jevify" "$TARGET_DIR/diataxis-jevify" "$TARGET_DIR/diataxis"
cp -R "$REPO_DIR/skills/omp-diataxis-jevify" "$TARGET_DIR/omp-diataxis-jevify"
cp -R "$REPO_DIR/skills/diataxis" "$TARGET_DIR/diataxis"
# Bytecode left by a previous test run in the checkout is not part of the skill.
find "$TARGET_DIR/omp-diataxis-jevify" "$TARGET_DIR/diataxis" -name __pycache__ -type d -prune -exec rm -rf {} +

echo "Installed skills into $TARGET_DIR:"
echo "  - $TARGET_DIR/omp-diataxis-jevify"
echo "  - $TARGET_DIR/diataxis"

PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s "$REPO_DIR/tests" -v
