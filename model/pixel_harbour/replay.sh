#!/bin/bash
# Keep the separate hand check reproducible from the native pose records.
set -euo pipefail
out=${1:?directory with controls, newctl, outer and fitted hand inputs}
check() {
    local src=$1
    shift
    node model/pixel_harbour/gesture.mjs "$src.json" "$@" --log "$src.result"
}
for p in "$out"/controls/*.json "$out"/newctl/*.json "$out"/outer/*.json; do
    check "${p%.json}"
done
for i in 3 4 5; do
    check "$out/h$i" --fitted
done
for i in -24 0 24; do
    check "$out/xsweep$i"
    check "$out/gsweep$i"
done
