#!/usr/bin/env bash
# setup_and_push.sh
# ----------------------------------------------------------------------
# Linux / macOS equivalent of setup_and_push.ps1.
#
# Usage:
#   1. edit REPO_URL below or pass as $1
#   2. ensure `git` and (optionally) `git-lfs` are installed
#   3. ./setup_and_push.sh
# ----------------------------------------------------------------------
set -euo pipefail

REPO_URL="${1:-https://github.com/KBber/edgeai-trash-classifier.git}"
BRANCH="main"
COMMIT_MESSAGE="Initial release: edge-AI garbage classifier (Android + PyTorch Mobile)"

echo "=== 1. Check git ==="
if ! command -v git >/dev/null 2>&1; then
    echo "git not installed."
    echo "  Ubuntu/Debian:  sudo apt-get install -y git git-lfs"
    echo "  macOS (brew):   brew install git git-lfs"
    exit 1
fi
git --version

echo "=== 2. Initialise repo ==="
cd "$(dirname "$0")"
if [ ! -d .git ]; then
    git init -b "$BRANCH"
fi

echo "=== 3. Configure LFS (optional) ==="
if command -v git-lfs >/dev/null 2>&1; then
    git lfs install
    for ext in pth pt h5 ptl tflite; do
        echo "*.$ext filter=lfs diff=lfs merge=lfs -text" >> .gitattributes
    done
    echo ".gitattributes populated for LFS."
else
    echo "git-lfs not installed; skipping." >&2
fi

echo "=== 4. Configure local user ==="
git config user.name  "${GIT_AUTHOR_NAME:-KBber}"
git config user.email "${GIT_AUTHOR_EMAIL:-$(git config --global user.email 2>/dev/null || echo unknown@example.com)}"

echo "=== 5. Add + commit ==="
git add .
git status --short
read -rp "Continue? (Y/n) " ans
[[ "$ans" =~ ^[Nn]$ ]] && { echo "Aborted."; exit 0; }

git commit -m "$COMMIT_MESSAGE"

echo "=== 6. Add remote + push ==="
if ! git remote get-url origin >/dev/null 2>&1; then
    git remote add origin "$REPO_URL"
fi

git push -u origin "$BRANCH"
echo "Done! View your repo at: $REPO_URL"
