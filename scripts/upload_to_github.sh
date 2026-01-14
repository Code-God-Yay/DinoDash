#!/usr/bin/env bash
# Upload local repo to GitHub
# Usage: ./scripts/upload_to_github.sh --repo <REPO_URL_or_owner/repo> [--branch BRANCH] [--public|--private] [--force]
# Requirements:
# - git
# - either: gh (GitHub CLI and authenticated) OR GITHUB_TOKEN env var configured OR SSH keys set up

set -euo pipefail

PROG="$(basename "$0")"
BRANCH="main"
VISIBILITY="public"
FORCE=false
REPO_INPUT=""

usage() {
  cat <<EOF
Usage: $PROG [--repo <git@... or https://github.com/OWNER/REPO or OWNER/REPO>] [--branch BRANCH] [--public|--private] [--force]

This script will:
  - initialize a git repo if one doesn't exist
  - create an initial commit (if needed)
  - add/replace 'origin' remote for the target repo
  - push the specified branch to GitHub

Authentication options (choose one):
  - gh CLI (recommended): https://cli.github.com/ (must be authenticated)
  - GITHUB_TOKEN env var (export GITHUB_TOKEN=...)
  - SSH keys configured for github.com

Examples:
  $PROG --repo git@github.com:Code-God-Yay/DinoDash.git
  $PROG --repo Code-God-Yay/DinoDash --branch ci/preview-and-tests
  $PROG --repo https://github.com/Code-God-Yay/DinoDash.git --private

EOF
}

# Simple arg parse
while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo)
      shift; REPO_INPUT="$1"; shift;;
    --branch)
      shift; BRANCH="$1"; shift;;
    --public)
      VISIBILITY="public"; shift;;
    --private)
      VISIBILITY="private"; shift;;
    --force|-f)
      FORCE=true; shift;;
    -h|--help)
      usage; exit 0;;
    *)
      echo "Unknown arg: $1"; usage; exit 2;;
  esac
done

# Default repo input from user-provided GitHub upload page format
if [[ -z "$REPO_INPUT" ]]; then
  echo "No --repo provided. Please provide a target repo (example: Code-God-Yay/DinoDash or git@github.com:Code-God-Yay/DinoDash.git)"
  exit 1
fi

# Extract owner and repo name
if [[ "$REPO_INPUT" =~ github.com[:/]+([^/]+)/([^/]+) ]]; then
  OWNER="${BASH_REMATCH[1]}"
  REPO="${BASH_REMATCH[2]}"
  # strip trailing .git or anything after slash
  REPO="${REPO%%.*}"
else
  # assume owner/repo format
  if [[ "$REPO_INPUT" =~ ^[^/]+/[^/]+$ ]]; then
    OWNER="${REPO_INPUT%%/*}"
    REPO="${REPO_INPUT##*/}"
  else
    echo "Could not parse repo from: $REPO_INPUT"
    exit 1
  fi
fi

SSH_URL="git@github.com:${OWNER}/${REPO}.git"
HTTPS_URL="https://github.com/${OWNER}/${REPO}.git"

echo "Target repo: ${OWNER}/${REPO}"

echo "-- Step 1: Ensure git repo exists locally"
if [ ! -d .git ]; then
  echo "No git repo found. Initializing..."
  git init
  git checkout -b "$BRANCH"
else
  echo "Git repo detected. Current branch: $(git rev-parse --abbrev-ref HEAD)"
fi

echo "-- Step 2: Stage and commit changes (if any)"
# add all and commit if there are changes
git add -A
if git diff --cached --quiet; then
  echo "No changes to commit."
else
  git commit -m "chore: initial upload from local workspace"
fi

# Check for 'origin'
if git remote get-url origin > /dev/null 2>&1; then
  CURRENT_ORIGIN=$(git remote get-url origin)
  echo "Existing remote 'origin' -> ${CURRENT_ORIGIN}"
  if [ "$FORCE" = true ]; then
    echo "--force specified: replacing origin"
    git remote remove origin
  else
    read -p "Replace existing 'origin' remote? (y/N): " ans
    case "$ans" in
      [Yy]*) git remote remove origin ;;
      *) echo "Aborting (remote exists). Use --force to override."; exit 1 ;;
    esac
  fi
fi

# If repo exists remotely (git ls-remote), prefer direct push; else try to create via gh or API
REPO_EXISTS=false
if git ls-remote "$HTTPS_URL" >/dev/null 2>&1; then
  REPO_EXISTS=true
else
  REPO_EXISTS=false
fi

# Try to create repo if it doesn't exist
if [ "$REPO_EXISTS" = false ]; then
  echo "Remote repo not found on GitHub: ${OWNER}/${REPO}"
  if command -v gh >/dev/null 2>&1; then
    echo "gh CLI found: attempting to create repo '${OWNER}/${REPO}'..."
    # If OWNER is your username, create under user; if org, create under org
    if gh repo create "${OWNER}/${REPO}" --${VISIBILITY} --source=. --remote=origin --push --confirm 2>/dev/null; then
      echo "Repo created and pushed via gh"
      exit 0
    else
      echo "gh failed to create the repo (it may already exist or gh not authenticated)."
    fi
  fi

  if [[ -n "${GITHUB_TOKEN:-}" ]]; then
    echo "GITHUB_TOKEN present: will try to create repo via API"
    CREATE_PAYLOAD="{\"name\": \"${REPO}\", \"private\": $( [[ "$VISIBILITY" = "private" ]] && echo true || echo false ) }"
    # Create under user account
    if curl -s -H "Authorization: token ${GITHUB_TOKEN}" -d "$CREATE_PAYLOAD" "https://api.github.com/user/repos" | grep -q "html_url"; then
      echo "Repo created under your user account."
    else
      echo "Failed to create repo via API; you may need to create it manually on GitHub."
    fi
  else
    echo "No gh CLI and no GITHUB_TOKEN; please create repository 'https://github.com/${OWNER}/${REPO}' manually or install gh / set GITHUB_TOKEN."
    echo "After creating, re-run this script."
    exit 1
  fi
fi

# At this point, ensure origin is set correctly and push
# Prefer token-based push if GITHUB_TOKEN is set (HTTPS with token), else try SSH, then plain HTTPS
if [[ -n "${GITHUB_TOKEN:-}" ]]; then
  echo "Using GITHUB_TOKEN to push via HTTPS (token not echoed)."
  SAFE_URL="https://x-access-token:${GITHUB_TOKEN}@github.com/${OWNER}/${REPO}.git"
  git remote add origin "$SAFE_URL"
  git push -u origin "$BRANCH"
  # Reset remote to normal HTTPS to avoid leaving token in git config
  git remote set-url origin "$HTTPS_URL"
  echo "Pushed and reset origin URL to $HTTPS_URL"
  exit 0
fi

# Try SSH
if git ls-remote "$SSH_URL" >/dev/null 2>&1 || true; then
  echo "Using SSH remote: ${SSH_URL}"
  git remote add origin "$SSH_URL"
  echo "Pushing to origin/${BRANCH}..."
  git push -u origin "$BRANCH"
  exit 0
fi

# Last resort: use plain HTTPS and ask for credentials
echo "Falling back to HTTPS remote: ${HTTPS_URL}"
git remote add origin "$HTTPS_URL"
if git push -u origin "$BRANCH"; then
  echo "Push successful via HTTPS."
  exit 0
else
  echo "Push failed. Check your network/authentication (SSH keys, gh CLI auth, or set GITHUB_TOKEN)."
  exit 1
fi
