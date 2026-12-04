#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
CFG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/catfetch"
FISH_CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d"

mkdir -p "$BIN_DIR" "$CFG_DIR" "$FISH_CONF_DIR"

install -m 755 "$REPO_DIR/bin/catfetch" "$BIN_DIR/catfetch"
install -m 644 "$REPO_DIR/config/config.jsonc" "$CFG_DIR/config.jsonc"
rm -rf "$CFG_DIR/cats"
cp -r "$REPO_DIR/cats" "$CFG_DIR/cats"
install -m 644 "$REPO_DIR/shell/catfetch.fish" "$FISH_CONF_DIR/catfetch.fish"

# Remove old zenfetch fish hook if present so terminals don't run both
rm -f "$FISH_CONF_DIR/zenfetch.fish"

echo "Installed catfetch to $BIN_DIR/catfetch"
echo "Config installed to $CFG_DIR"
