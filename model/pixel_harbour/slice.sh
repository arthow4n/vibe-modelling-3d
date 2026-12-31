#!/usr/bin/env bash
# From the repository root. Retain the jobs locally to inspect bearing paths.
set -eu
out=${1:?Pass a directory for evaluator reports}
mkdir -p "$out"
p=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
decision=0
for job in rigid soft; do
  process=model/pixel_grip/profiles/petg.json
  material=$p/generic-petg-qidi-q2c-0.4.json
  if test "$job" = soft; then
    process=model/tpu_damping_box/profiles/tpu-selected-process.json
    material=model/tpu_damping_box/profiles/tpu95a.json
  fi
  ./evaluate_model.py "model/pixel_harbour/$job.py" --views none --slice \
    --slice-placement center --slice-keep-run --summary --report "$out/$job.json" \
    --slice-printer "$p/qidi-q2c-0.4-nozzle.json" --slice-process "$process" \
    --slice-filament "$material" --slice-bed "High Temp Plate" || {
    code=$?
    if [ "$code" -ne 2 ]; then exit "$code"; fi
    decision=2
  }
done
exit "$decision"
