#!/bin/sh
# Apply the branch rulesets to a repo. Needs the GitHub CLI (gh auth login).
# Usage: ./apply-rulesets.sh [owner/repo]   (default: nolangormley/otto-pi)
set -e
cd "$(dirname "$0")"
REPO="${1:-nolangormley/otto-pi}"
for f in ruleset-main.json ruleset-all-branches.json; do
  gh api -X POST "repos/$REPO/rulesets" --input "$f" --jq '"created: \(.name)"'
done
