#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="autonomous-seo-geo-engine"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$SCRIPT_DIR/skills/$SKILL_NAME"

for TARGET_ROOT in "$HOME/.gemini/config/skills" "$HOME/.gemini/antigravity/skills" "$HOME/.agents/skills"; do
  mkdir -p "$TARGET_ROOT"
  rm -rf "$TARGET_ROOT/$SKILL_NAME"
  cp -R "$SRC_DIR" "$TARGET_ROOT/$SKILL_NAME"
  echo "[+] Installed $SKILL_NAME -> $TARGET_ROOT/$SKILL_NAME"
done
