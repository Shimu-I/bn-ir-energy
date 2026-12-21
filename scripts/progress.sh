#!/usr/bin/env bash
# Shows how many commits are on GitHub and who made them.
# Usage:  bash scripts/progress.sh
cd "$(dirname "$0")/.."
git fetch -q origin
echo "Commits on GitHub: $(git rev-list --count origin/main)"
git shortlog -sn origin/main
echo "Planned pushes: 12 (see docs/PLAN.md and docs/PROGRESS.md)"
git status -sb | head -1
