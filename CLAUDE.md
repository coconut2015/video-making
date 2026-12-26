# Video Making skill repo

## Video stack

- Use Remotion for animation recording: build animations as Remotion compositions and render them with Remotion.
- Follow the installed `remotion:*` skills for Remotion details. Do not repeat their content in this repo's skill.

## Layout and tests

- The skill is in `skills/video-making/`. Keep `SKILL.md` short, and put details in `references/`.
- The videos are not about finance. Keep examples general.
- After changing a script, run `python -m unittest discover tests` from the repo root.

## Git

- The main branch is `master`; the remote is `origin`. Work directly on `master` unless told otherwise.
- Commit and push automatically when a piece of work is done. Do not ask first.
- Before each commit, review the complete diff and fix the problems you find.
- Write a commit message that says what changed and why.
- This repo is public. Never commit secrets, private data, or rendered videos and other large media.
- If the push is rejected, run `git pull --rebase` and push again. Never force-push.

A Stop hook (`.claude/hooks/require-push.sh`) reminds Claude if work is left uncommitted or unpushed.
