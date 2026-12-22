#!/bin/bash
# Installs what auto/lib/people.py needs for Blender's Python module (bpy):
#  - MPFB (MakeHuman plugin for Blender, GPL code; the humans it makes are CC0) at a pinned commit,
#  - the trimmed MakeHuman system assets (CC0) from this repository's char-assets branch.
set -euo pipefail
MPFB_SHA=30c159e4632ce72a6c0c6ec9650987cf432608cc
BL="$HOME/.config/blender/5.3"
EXT="$BL/extensions/user_default"
DATA="$BL/extensions/.user/user_default/mpfb/data"
WORK="$(mktemp -d)"
mkdir -p "$EXT" "$DATA"
if [ ! -f "$EXT/mpfb/__init__.py" ]; then
  git -C "$WORK" init -q mpfb2
  git -C "$WORK/mpfb2" fetch -q --depth 1 https://github.com/makehumancommunity/mpfb2 "$MPFB_SHA"
  git -C "$WORK/mpfb2" checkout -q FETCH_HEAD
  cp -r "$WORK/mpfb2/src/mpfb" "$EXT/mpfb"
fi
if [ ! -d "$DATA/skins" ]; then
  git -C "$WORK" init -q assets
  git -C "$WORK/assets" fetch -q --depth 1 "https://github.com/${GITHUB_REPOSITORY:-akshy78695/Reels-channel}" char-assets
  git -C "$WORK/assets" checkout -q FETCH_HEAD
  for d in skins eyes eyebrows eyelashes hair clothes teeth tongue proxymeshes; do
    cp -r "$WORK/assets/$d" "$DATA/"
  done
fi
echo "people: MPFB and character assets ready"
