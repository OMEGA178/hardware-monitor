#!/usr/bin/env bash
# Usage: ./install.sh [en|pl] [path to the end4-pC config]
set -euo pipefail
lang=${1:-en}
shell=${2:-$HOME/.config/quickshell/end4-pC}
here=$(cd "$(dirname "$0")" && pwd)

[[ -f $here/lang/$lang.js ]] || { echo "Unknown language: $lang (en, pl)" >&2; exit 1; }
[[ -f $shell/shell.qml ]] || { echo "No end4-pC config in $shell" >&2; exit 1; }

# apply the shell changes once; stop before touching anything if they do not fit
cd "$shell"
# otherwise git apply silently skips everything when a parent directory is a repository
GIT_CEILING_DIRECTORIES=$(dirname "$(pwd -P)")
export GIT_CEILING_DIRECTORIES
if ! git apply --reverse --check "$here/end4-pC.patch" 2>/dev/null; then
    git apply --check "$here/end4-pC.patch"
    git apply "$here/end4-pC.patch"
fi

mkdir -p "modules/ii/background/widgets/resources"
cp "$here"/widget/* "modules/ii/background/widgets/resources/"
cp "$here/lang/$lang.js" "modules/ii/background/widgets/resources/Lang.js"
echo "Installed ($lang). Restart the shell with Ctrl+Super+R."
