#!/usr/bin/env bash
# usage: publish.sh SRC_DIR DEST_DIR -> copies SRC_DIR's files into DEST_DIR on branch pocket-media and pushes
set -eu
src=$(realpath "$1"); dest="$2"
git config user.name "reels-bot"; git config user.email "reels-bot@users.noreply.github.com"
tmp=$(mktemp -d); git worktree add -q --detach "$tmp" HEAD
cd "$tmp"
if git fetch -q origin pocket-media 2>/dev/null; then git checkout -q -B pocket-media FETCH_HEAD
else git checkout -q --orphan pocket-media; git rm -rqf . ; fi
mkdir -p "$dest"; cp -r "$src"/. "$dest"/
git add "$dest"; git commit -qm "Pocket Tales: $dest [skip ci]" || { echo nothing new; exit 0; }
for i in 1 2 3 4 5; do git push -q origin pocket-media && exit 0; sleep $((i * 3)); git fetch -q origin pocket-media; git rebase -q FETCH_HEAD; done
exit 1
