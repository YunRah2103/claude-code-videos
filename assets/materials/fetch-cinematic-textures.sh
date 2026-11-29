#!/usr/bin/env bash
# Pin the exact freely redistributable Poly Haven PBR maps used in the sets.
set -euo pipefail
dest="${1:?Pass an output directory}"
scope="${2:-all}"
mkdir -p "$dest"
cd "$dest"

material() {
  local slug="$1" dest="$2" channel="$3" checksum="$4"
  local url="https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/$slug/${slug}_${channel}_2k.jpg"
  if ! printf '%s  %s\n' "$checksum" "$dest" | sha256sum -c --status 2>/dev/null; then
    curl -fsSL --retry 2 --max-time 120 "$url" -o "$dest.tmp"
    printf '%s  %s\n' "$checksum" "$dest.tmp" | sha256sum -c -
    mv -- "$dest.tmp" "$dest"
  fi
}

material concrete_floor_worn_001 floor_color.jpg diff e29b45cdcd6d02fae3c087c456196ffa750779a9b62e7071aa3831dc322a0cc4
material concrete_floor_worn_001 floor_normal.jpg nor_gl 3b782137e34d63fd59b2e92b4e27b2ee4d082caf9dd23f00dc7ab4da5513daef
material concrete_floor_worn_001 floor_rough.jpg rough b904992f0d75da2c41edf832bbb838622cca076f48f7913065a152c3b640690e

if [[ "$scope" == 'warehouse' ]]; then exit 0; fi
material asphalt_track asphalt_track_color.jpg diff 742d1d79560bd661d5871afc857e981e25dcd563bfd24385cbd063ebcaeef06c
material asphalt_track asphalt_track_normal.jpg nor_gl d9c635867ed0e022580baac711e0dcff679f8301cd906dff162be1bfbad8cfcd
material asphalt_track asphalt_track_rough.jpg rough b934fb6fbe05770df95fa94fee3a12d45eb121621ce96e9b262f403d49ee493e

material walnut_veneer walnut_veneer_color.jpg diff 66c73defcc62ac090cb838e8455b8c1febbfea29a15c8f40a5e2d398b2ba4733
material walnut_veneer walnut_veneer_normal.jpg nor_gl 544d3feffd325a0f6f7db5dc94ae99820349bb3d53ce3651e4647d5e66336cba
material walnut_veneer walnut_veneer_rough.jpg rough e3a8a7e035a378ce6ce2252fcd4352f62b16a2a6b2f453baacd4e081c2fedb34
