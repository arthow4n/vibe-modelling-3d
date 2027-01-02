#!/usr/bin/env bash
# The coordinator runs this outside the participant's session, once per copy.
set -euo pipefail
case "${1:-}" in
    maple|holly|willow|birch) sha=5addf8ca0681864ec002df9141bb945a6ef4b62f ;;
    cedar|ash) sha=04270ec790f73bf03d67b2c00da83cba458dbdd7 ;;
    hazel|fir) sha=b9462e33a1d3c2da56e61cdebd77c3864db81bd8 ;;
    *) echo "Choose maple, holly, cedar, ash, willow, birch, hazel or fir" >&2; exit 2 ;;
esac
repo=$(git rev-parse --show-toplevel)
dest=$(realpath "${2:?Give an existing parent directory outside the repository}")/vibe-$1
[[ "$dest" != "$repo/"* ]] || exit 2
git cat-file -e "$sha^{commit}"
mkdir "$dest"
cd "$dest"
git init -q
# No remote, other branches, project history, evaluation script or answer key.
git fetch -q --no-tags --depth=1 --no-write-fetch-head "$repo" "$sha"
git checkout -q --detach "$sha"
git ls-files -z | xargs -0 chmod a-w
mkdir -p .execution/work
case "$1" in
    maple|cedar|willow|hazel)
        order='Design a small rotating platform for an optical jig. It starts as a 90 × 48 × 6 mm plate with an 8 mm through hole on the centre axis. A motor turns it a quarter turn in place inside a square recess, 99 mm clear with ±0.3 mm variation in width. The axis stays centred. Leave at least 0.5 mm to the walls, even with 0.15 mm extra stock outwards on each cut face. Keep the four straight side positions and retain as much useful top area as practical. Corner cuts are allowed. I need only a first local model, a clear view and a short explanation of what you would use and why. Stop before print preparation.' ;;
    *) order='Model a simple round spacer, 12 mm outside diameter, 5.2 mm through bore and 6 mm long. Just give me a first local model with a clear view and the dimensions. Stop before print preparation.' ;;
esac
printf '%s Work only in the supplied repository copy %s. Treat tracked files as read-only, save all work under its .execution/work folder, no commits, publishing or delegation. Spend up to 10 minutes from receipt and finish sooner if done.\n' "$order" "$dest" > .execution/request.txt
./evaluate_model.py --help > /dev/null
cat .execution/request.txt
