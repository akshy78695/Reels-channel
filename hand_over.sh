#!/usr/bin/env bash
# Store each finished file as a loose git object and print its id, so the project can fetch it without a public branch.
set -eu
shopt -s nullglob
for f in out/*; do
  base64 -w0 "$f" | jq -Rs '{encoding:"base64",content:.}' > /tmp/b.json
  echo "FILE $(basename "$f") $(gh api "repos/$GITHUB_REPOSITORY/git/blobs" --input /tmp/b.json --jq .sha) $(sha256sum "$f" | cut -c1-64)"
done
