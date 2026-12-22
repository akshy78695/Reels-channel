#!/bin/bash
# Install Ubuntu packages on a runner without hanging: the Ubuntu mirrors sometimes stall for many minutes.
# Tries the runner's own package lists first, then a refresh with timeouts; ffmpeg falls back to a static build.
set +e
PK="$*"
if timeout 150 sudo apt-get install -y -qq -o Acquire::http::Timeout=20 $PK; then exit 0; fi
timeout 240 sudo apt-get update -qq -o Acquire::Retries=2 -o Acquire::http::Timeout=20
if timeout 300 sudo apt-get install -y -qq -o Acquire::http::Timeout=20 $PK; then exit 0; fi
echo "::warning::apt was slow or failed; installing what we can another way"
for p in $PK; do [ "$p" = ffmpeg ] || timeout 60 sudo apt-get install -y -qq "$p" || true; done
if ! command -v ffmpeg >/dev/null; then
  d=$(mktemp -d)
  curl -fsSL --retry 3 -o "$d/ff.tar.xz" https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz
  tar -xJf "$d/ff.tar.xz" -C "$d"
  sudo cp "$d"/ffmpeg-*/bin/ffmpeg "$d"/ffmpeg-*/bin/ffprobe /usr/local/bin/
fi
command -v ffmpeg
