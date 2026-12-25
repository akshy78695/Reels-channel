#!/usr/bin/env bash
# usage: publish_out.sh SRC_DIR DEST_DIR  -> copies SRC_DIR's files into DEST_DIR on branch illustrated-out and pushes
set -eu
src=$(realpath "$1"); dest="$2"
git config user.name "reels-bot"; git config user.email "reels-bot@users.noreply.github.com"
tmp=$(mktemp -d); git worktree add -q --detach "$tmp" HEAD
cd "$tmp"
if git fetch -q origin illustrated-out 2>/dev/null; then git checkout -q --ignore-other-worktrees -B illustrated-out FETCH_HEAD
else git checkout -q --orphan illustrated-out; git rm -rqf . ; fi
mkdir -p "$dest"; cp -r "$src"/. "$dest"/
git add "$dest"; git commit -qm "Trial output: $dest [skip ci]" || { echo nothing new; exit 0; }
for i in 1 2 3; do git push -q origin illustrated-out && exit 0; git fetch -q origin illustrated-out; git rebase -q FETCH_HEAD; done
