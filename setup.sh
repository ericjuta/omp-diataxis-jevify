#!/bin/sh
# Install omp-diataxis-jevify and vendored diataxis skills into a skills directory. Idempotent.
set -eu

REPO_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
TARGET_DIR="${1:-$HOME/.agents/skills}"

mkdir -p "$TARGET_DIR"

rm -rf "$TARGET_DIR/omp-diataxis-jevify" "$TARGET_DIR/diataxis-jevify" "$TARGET_DIR/diataxis"
cp -R "$REPO_DIR/skills/omp-diataxis-jevify" "$TARGET_DIR/omp-diataxis-jevify"
cp -R "$REPO_DIR/vendor/diataxis-agent-skill/diataxis" "$TARGET_DIR/diataxis"

echo "Installed skills into $TARGET_DIR:"
echo "  - $TARGET_DIR/omp-diataxis-jevify"
echo "  - $TARGET_DIR/diataxis"

python3 -m unittest discover -s "$REPO_DIR/tests" -v
