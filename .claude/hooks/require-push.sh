#!/usr/bin/env bash
# Stop hook: Claude may not finish a turn while work is uncommitted or unpushed.
# Exit code 2 sends the message on stderr back to Claude and keeps the turn going.

# Remind only once per turn, so a failing push cannot cause an endless loop.
if grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 1
changes=$(git status --porcelain) || exit 1

unpushed=
if git rev-parse --verify --quiet HEAD >/dev/null; then
  unpushed=$(git log --oneline HEAD --not --remotes=origin) || exit 1
fi

if [ -z "$changes" ] && [ -z "$unpushed" ]; then
  exit 0
fi

{
  echo "This repo auto-commits and pushes (see CLAUDE.md). Before finishing:"
  if [ -n "$changes" ]; then
    echo "- Review the complete diff, fix any problems, then commit these changes:"
    echo "$changes"
  fi
  echo "- Push to origin (the main branch is master). Never force-push."
  echo "If something must not be committed, or the push fails, tell the user why."
} >&2
exit 2
