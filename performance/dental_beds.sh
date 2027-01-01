#!/usr/bin/env bash
# Replay the five dental_duo beds in private scratch space. See performance/README.md.
set -euo pipefail
cd "$(dirname "$0")/.."
threads=1
preload=(--strategy preinitialized --preload cad)
case "$*" in
  serial) preload=() ;;
  probes) threads=2 ;;
  paired) ;;
  *) echo 'Choose serial, probes or paired' >&2; exit 2 ;;
esac

base=model/dental_duo
profiles=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
mkdir -p .execution
reports=$(mktemp -d .execution/duo-XXXXXXXX)
echo "Inspect $reports" >&2
entries=$reports/entries
mkdir "$entries"
jobs=(cove_trial rail_trial cove_case rail_case spacer)
for job in "${jobs[@]}"; do
  cp "$base/$job.py" "$entries/"
done

run_beds() {
  local job kept
  for job in "$@"; do
    ./evaluate_model.py "$entries/$job.py" --threads "$threads" --views none --summary \
      --slice --slice-keep-run --slice-placement center --slice-bed 'High Temp Plate' \
      --slice-printer "$profiles/qidi-q2c-0.4-nozzle.json" \
      --slice-filament "$profiles/generic-petg-qidi-q2c-0.4.json" \
      --slice-process "$base/notes/process_2mm_brim.json" --report "$reports/$job.json" \
      > "$reports/$job.summary"
    kept=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["slice"]["kept_run_directory"])' "$reports/$job.json")
    ./execute.py --threads 1 "${preload[@]}" cad_inspection/exchange.py "$entries/$job.step" \
      --mm .04 --fraction .002 --slice-run "$kept" > "$reports/${job}_exchange.json"
  done
}

if [[ $1 == paired ]]; then
  run_beds cove_trial cove_case spacer &
  cove=$!
  run_beds rail_trial rail_case &
  rail=$!
  # Let each group finish and require both before checking the complete set.
  status=0
  wait "$cove" || status=$?
  wait "$rail" || status=$?
  if ((status)); then exit "$status"; fi
else
  run_beds "${jobs[@]}"
fi
./execute.py --threads 1 "$base/paths.py" "$reports" "$reports/beds.json"
