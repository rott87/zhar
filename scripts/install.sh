#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${ZHAR_INSTALL_REPO:-https://github.com/vi-team-security-group/zhar.git}"
REF="${ZHAR_INSTALL_REF:-main}"
PREFIX="${ZHAR_INSTALL_PREFIX:-$HOME/.zhar-cli}"
VENV_DIR="${ZHAR_VENV_DIR:-$PREFIX/venv}"

log() { printf "\033[1;32m[zhar-install]\033[0m %s\n" "$*"; }
err() { printf "\033[1;31m[zhar-install]\033[0m %s\n" "$*" >&2; }

command -v python3 >/dev/null || { err "python3 not found"; exit 1; }
command -v git >/dev/null || { err "git not found"; exit 1; }

mkdir -p "$PREFIX"
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip

log "Installing ЖАР from $REPO_URL@$REF"
pip install "git+$REPO_URL@$REF#egg=zhar"

cat >"$PREFIX/activate.sh" <<'EOF'
#!/usr/bin/env bash
source "$(dirname "${BASH_SOURCE[0]}")/venv/bin/activate"
EOF
chmod +x "$PREFIX/activate.sh"

log "Done! Activate with: source $PREFIX/activate.sh"
log "Then run: zhar --version"

