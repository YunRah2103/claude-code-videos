#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
dest="${1:?Pass an output directory}"
bash "$root/assets/vehicles/porsche_959/fetch.sh" "$dest"
bash "$root/assets/materials/fetch-cinematic-textures.sh" "$dest" warehouse
