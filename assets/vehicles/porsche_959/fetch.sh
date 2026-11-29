#!/usr/bin/env bash
# Download the author-distributed free model and verify its immutable contents.
set -euo pipefail
dest="${1:?Pass an output directory}"
mkdir -p "$dest"
cd "$dest"
archive_sha=2641a7a8630ecfd955e5cc23ee2754126ed61b529fa3c641b8eae663d5283b69
model_sha=f5341140a690e6cfe64c9b5e06b9ea17172ac5f454c6566136f39caa9b5e608a
if ! printf '%s  %s\n' "$model_sha" 87_porsche_959_WWC.fbx | sha256sum -c --status 2>/dev/null ||
   [[ ! -s License.txt ]]; then
  if ! printf '%s  %s\n' "$archive_sha" porsche.zip | sha256sum -c --status 2>/dev/null; then
    curl -fsSL --retry 2 --max-time 180 \
      'https://drive.usercontent.google.com/download?id=19eqv5piWdP7kk21NK-erRLboMVrhJ6AG&export=download&confirm=t' -o porsche.zip.tmp
    printf '%s  %s\n' "$archive_sha" porsche.zip.tmp | sha256sum -c -
    mv -- porsche.zip.tmp porsche.zip
  fi
  unzip -joq porsche.zip 'FBX/87_porsche_959_WWC.fbx' 'License.txt'
fi
printf '%s  %s\n' "$model_sha" 87_porsche_959_WWC.fbx | sha256sum -c -
