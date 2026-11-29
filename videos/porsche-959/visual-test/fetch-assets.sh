#!/usr/bin/env bash
# Fetch the licensed dependencies from their official distribution links.
set -euo pipefail
assets="${1:?Pass a destination for the asset downloads}"
mkdir -p "$assets"
cd "$assets"

download() {
  local path="$1" hash="$2" url="$3"
  if ! printf '%s  %s\n' "$hash" "$path" | sha256sum -c --status 2>/dev/null; then
    curl --fail --silent --show-error --location --retry 2 --max-time 180 "$url" -o "$path.tmp"
    printf '%s  %s\n' "$hash" "$path.tmp" | sha256sum -c -
    mv -- "$path.tmp" "$path"
  fi
}

download porsche.zip 2641a7a8630ecfd955e5cc23ee2754126ed61b529fa3c641b8eae663d5283b69 \
  'https://drive.usercontent.google.com/download?id=19eqv5piWdP7kk21NK-erRLboMVrhJ6AG&export=download&confirm=t'
unzip -joq porsche.zip 'FBX/87_porsche_959_WWC.fbx' 'License.txt'
base='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/concrete_floor_worn_001'
download floor_color.jpg e29b45cdcd6d02fae3c087c456196ffa750779a9b62e7071aa3831dc322a0cc4 "$base/concrete_floor_worn_001_diff_2k.jpg"
download floor_normal.jpg 3b782137e34d63fd59b2e92b4e27b2ee4d082caf9dd23f00dc7ab4da5513daef "$base/concrete_floor_worn_001_nor_gl_2k.jpg"
download floor_rough.jpg b904992f0d75da2c41edf832bbb838622cca076f48f7913065a152c3b640690e "$base/concrete_floor_worn_001_rough_2k.jpg"
