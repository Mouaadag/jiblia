#!/bin/sh
# Install or update Jiblia with uv. Run from a clone to install that copy,
# or piped from curl to install the latest version from GitHub.
set -eu

SOURCE="git+https://github.com/mouaadag/jiblia"
OLD_DIR="$HOME/.jiblia"
OLD_LINK="$HOME/.local/bin/jiblia"

if ! command -v uv >/dev/null 2>&1; then
    echo "uv is required. Install it, then run this script again:" >&2
    echo "  https://docs.astral.sh/uv/getting-started/installation/" >&2
    exit 1
fi

# $0 is the path of this file, or the name of the shell when piped from curl.
script_dir="$(dirname "$0")"
if [ "$(basename "$0")" = "install.sh" ] && [ -f "$script_dir/pyproject.toml" ]; then
    SOURCE="$(cd "$script_dir" && pwd)"
fi

# Versions before 4.0 put a symlink where uv installs the command.
if [ -L "$OLD_LINK" ] && [ "$(readlink "$OLD_LINK")" = "$OLD_DIR/jiblia" ]; then
    rm "$OLD_LINK"
    echo "Replaced the previous version. Its files in $OLD_DIR are no longer used: you can delete them."
fi

uv tool install --reinstall "$SOURCE"
uv tool update-shell || true

if ! command -v ffmpeg >/dev/null 2>&1; then
    echo
    echo "ffmpeg is missing. Without it, quality is limited and --audio does not work:"
    echo "  macOS:          brew install ffmpeg"
    echo "  Debian/Ubuntu:  sudo apt install ffmpeg"
fi

echo
echo "Done. Try: jiblia --help"
