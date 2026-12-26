#!/usr/bin/env bash
# Build the bgcode CLI from prusa3d/libbgcode with static dependencies.
# usage: build.sh <libbgcode-git-ref> <output-file> [extra cmake args...]
set -euo pipefail

ref=${1:?libbgcode ref required}
out=${2:?output file required}
shift 2

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

git init -q "$work/src"
git -C "$work/src" fetch -q --depth 1 https://github.com/prusa3d/libbgcode.git "$ref"
git -C "$work/src" checkout -q FETCH_HEAD

cmake -S "$work/src/deps" -B "$work/deps" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
  -DLibBGCode_Deps_SELECT_ALL=OFF -DLibBGCode_Deps_BUILD_Boost=ON \
  -DLibBGCode_Deps_BUILD_heatshrink=ON -DLibBGCode_Deps_BUILD_ZLIB=ON "$@"
cmake --build "$work/deps"

cmake -S "$work/src" -B "$work/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
  -DLibBGCode_BUILD_TESTS=OFF -DCMAKE_PREFIX_PATH="$work/deps/destdir/usr/local" "$@"
cmake --build "$work/build" --parallel
cmake --install "$work/build" --prefix "$work/install"

mkdir -p "$(dirname "$out")"
install -m 0755 "$work/install/bin/bgcode" "$out"
strip "$out"
