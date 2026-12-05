#!/usr/bin/env bash
# Integrate the ai_skills_scan framework into a fresh checkov clone, run the
# framework tests, and zip the full integrated repository.
#
# Usage:
#   ./integrate_with_checkov.sh
#
# Optional environment variables:
#   CHECKOV_REPO    git URL to clone from  (default: official checkov repo)
#   CHECKOV_BRANCH  branch to clone        (default: main)
#   CHECKOV_DEST    clone directory        (default: checkov)
#   CHECKOV_ZIP     output zip name       (default: checkov-with-ai-skills-scan.zip)
#   CHECKOV_PYTHON  python interpreter to use (default: python3)
#   CHECKOV_VENV    path for the virtualenv (default: .venv)
#   SKIP_INSTALL=1  skip "pip install -e ."
#   SKIP_TESTS=1    skip the unit tests
#   SKIP_ZIP=1      skip creating the zip archive
#
# On Debian/Ubuntu with a PEP 668 "externally managed environment", the system
# pip refuses to install packages, so the script automatically creates a
# virtualenv and installs checkov there (needs: sudo apt install python3-venv).
set -euo pipefail

REPO="${CHECKOV_REPO:-https://github.com/bridgecrewio/checkov.git}"
BRANCH="${CHECKOV_BRANCH:-main}"
DEST="${CHECKOV_DEST:-checkov}"
ZIP_NAME="${CHECKOV_ZIP:-checkov-with-ai-skills-scan.zip}"
PY="${CHECKOV_PYTHON:-python3}"
VENV_DIR="${CHECKOV_VENV:-.venv}"

# updated when a virtualenv is used (step 4)
CHECKOV_BIN="checkov"

cd "$(dirname "$0")"

# make the venv path absolute, so subshells that cd into $DEST resolve it correctly
case "$VENV_DIR" in
  /*) ;;
  *) VENV_DIR="$(pwd)/$VENV_DIR" ;;
esac

step() { printf '\n== %s\n' "$1"; }

step "1/6 Cloning checkov (${BRANCH})"
# migrate a clone from an older version of this script (default was checkov-ai-skills-scan)
if [ "$DEST" = "checkov" ] && [ ! -d "checkov/checkov" ] && [ -d "checkov-ai-skills-scan/checkov" ]; then
  echo "  renaming existing checkov-ai-skills-scan/ to checkov/"
  mv checkov-ai-skills-scan checkov
fi
if [ -d "$DEST/checkov" ]; then
  echo "  $DEST already exists - reusing it."
else
  git clone --depth 1 --branch "$BRANCH" "$REPO" "$DEST"
fi

step "2/6 Installing the ai_skills_scan framework"
mkdir -p "$DEST/checkov/ai_skills_scan"
cp -r ai_skills_scan/. "$DEST/checkov/ai_skills_scan/"
mkdir -p "$DEST/tests/ai_skills_scan"
cp -r tests/ai_skills_scan/. "$DEST/tests/ai_skills_scan/"
echo "  framework: $DEST/checkov/ai_skills_scan"
echo "  tests:     $DEST/tests/ai_skills_scan"

step "3/6 Patching checkov registration points"
"$PY" patch_checkov.py "$DEST"

step "4/6 Installing checkov"
if [ "${SKIP_INSTALL:-0}" = "1" ]; then
  echo "  skipped (SKIP_INSTALL=1)"
else
  install_ok=0
  if ( cd "$DEST" && "$PY" -m pip install -e . ); then
    install_ok=1
  else
    echo "  system pip refused or failed (e.g. PEP 668 externally-managed environment) - creating a virtualenv"
    if "$PY" -m venv "$VENV_DIR" && [ -x "$VENV_DIR/bin/python" ]; then
      if ( cd "$DEST" && "$VENV_DIR/bin/python" -m pip install -e . ); then
        install_ok=1
        PY="$VENV_DIR/bin/python"
        CHECKOV_BIN="$VENV_DIR/bin/checkov"
        echo "  installed into virtualenv: $VENV_DIR"
      else
        echo "  virtualenv was created, but 'pip install -e .' failed inside it"
      fi
    else
      echo "  could not create a virtualenv."
      echo "  On Debian/Ubuntu install the prerequisites first:"
      echo "      sudo apt install python3-venv python3-full"
    fi
  fi
  if [ "$install_ok" != "1" ]; then
    echo "  WARNING: checkov was not installed."
    echo "  You can still scan without installing via:"
    echo "      PYTHONPATH=\"$DEST\" $PY -c 'from checkov.main import Checkov; Checkov().run()' -d <dir> --framework ai_skills_scan"
  fi
fi

step "5/6 Running ai_skills_scan unit tests"
if [ "${SKIP_TESTS:-0}" = "1" ]; then
  echo "  skipped (SKIP_TESTS=1)"
else
  if "$PY" -c "import pytest" >/dev/null 2>&1; then
    ( cd "$DEST" && "$PY" -m pytest tests/ai_skills_scan -q )
  else
    echo "  pytest not available - running with unittest instead"
    ( cd "$DEST" && "$PY" -m unittest discover -s tests/ai_skills_scan -t . )
  fi
fi

step "6/6 Creating the full repository zip"
if [ "${SKIP_ZIP:-0}" = "1" ]; then
  echo "  skipped (SKIP_ZIP=1)"
elif command -v zip >/dev/null 2>&1; then
  rm -f "$ZIP_NAME"
  zip -qr "$ZIP_NAME" "$DEST" -x "$DEST/.git/*" -x "$DEST/.venv/*"
  echo "  created $ZIP_NAME (full checkov repo + ai_skills_scan framework)"
else
  echo "  WARNING: 'zip' not found; skipping archive creation"
fi

cat <<EOF

Done.

Try it out:
  $CHECKOV_BIN -d examples/vulnerable_agent --framework ai_skills_scan
  $CHECKOV_BIN -d examples/secure_agent --framework ai_skills_scan
  $CHECKOV_BIN -d /path/to/your/skills --framework ai_skills_scan -o json

List all ai_skills_scan policies:
  $CHECKOV_BIN --list --framework ai_skills_scan
EOF
