#!/usr/bin/env bash
# From the repository root. Keep the entire study outside the source tree.
set -euo pipefail
if (( $# != 3 )); then
    echo 'Usage: replay.sh liner|sample .3|.4|.7|standard original|panels|screen' >&2
    exit 2
fi
case "${1-} ${2-}" in
    'liner .3'|'liner .4'|'liner .7'|'sample standard') ;;
    *) echo 'Choose liner .3|.4|.7 or sample standard' >&2; exit 2 ;;
esac
case "$1 $3" in
    'liner original'|'liner panels'|'liner screen'|'sample original'|'sample panels') ;;
    *) echo 'Choose original or panels, or use screen for the liner' >&2; exit 2 ;;
esac

here=$(dirname "$0")
root=$(mktemp -d)
echo "Study directory $root"
managed=(./execute.py --threads 1 --strategy preinitialized --preload cad)
sample=model/tpu_damping_box
dependencies=()
mkdir -p "$root/$sample" "$root/physical_analysis"
cp physical_analysis/manufacturing.py "$root/physical_analysis/"
if [[ "$1" == liner ]]; then
    n="$root/model/dental_travel_case_liner"
    mkdir -p "$n" "$root/model/dental_travel_case"
    cp model/dental_travel_case/*.py "$root/model/dental_travel_case/"
    cp "$sample/l20_standard.py" "$root/$sample/"
    dependencies=(--dependency "$root/model/dental_travel_case" --dependency "$root/$sample/l20_standard.py")
    cp model/dental_travel_case_liner/rotary_l20_uniform_{liner,design,checks,print_checks}.py "$n/"
    cp "$here"/{brush,liner}.py "$n/"
    prefix="$n/rotary_l20_uniform"
    grep -qxF 'ALLOWANCE, END_GAP, RIM_GAP = .3, .3, .8' "${prefix}_design.py"
    sed -i "s/^ALLOWANCE, END_GAP, RIM_GAP = .3, .3, .8$/ALLOWANCE, END_GAP, RIM_GAP = .3, $2, .8/" "${prefix}_design.py"
    if [[ "$3" == panels ]]; then
        echo 'from liner import cup' >> "${prefix}_design.py"
    fi
    if [[ "$3" == screen ]]; then
        time "${managed[@]}" "$n/brush.py"
        exit
    fi
    if [[ "$2" == .7 ]]; then
        time ./evaluate_model.py "$n/brush.py" --threads 1 --fresh "${dependencies[@]}" \
            --summary --report "$n/brush.json"
        jq -e 'select(.clear_mm < 255 and .overlap_mm3.body <= 0.001 and
                      .overlap_mm3.cap > 0.001)' "$n/contact.json"
        exit
    fi
    entry="${prefix}_liner.py"
    report="$n/notes/uniform_l20/print_review.json"
    threads=2
else
    n="$root/$sample"
    cp "$sample"/*.py "$n/"
    cp "$here/sample.py" "$n/"
    prefix="$n/uniform_l20"
    if [[ "$3" == panels ]]; then
        echo 'from sample import cup, pad_print' >> "${prefix}_design.py"
    fi
    entry="$prefix.py"
    report="$n/notes/uniform_l20/native.json"
    threads=1
fi

mkdir -p "$(dirname "$report")"
time ./evaluate_model.py "$entry" --threads "$threads" --fresh "${dependencies[@]}" --mesh --review \
    --slice --slice-keep-run --slice-placement preserve --slice-bed 'High Temp Plate' \
    --slice-printer .codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/qidi-q2c-0.4-nozzle.json \
    --slice-process "$sample/profiles/l20-uniform-process.json" \
    --slice-filament "$sample/profiles/tpu95a.json" --summary --report "$report"

jq -e '.ok and .geometry.valid and .review_image.ok and .slice.ok and
       (.reuse.geometry == false) and all(.exports[]; .ok and (.reused == false)) and
       (.slice.reused == false) and (.slice.review_required == false) and
       (.slice.placement == "preserve") and (.slice.input_sha256 == .exports[1].sha256)' "$report"
step=$(jq -r '.exports[0].path' "$report")
mesh=$(jq -r '.exports[1].path' "$report")
run=$(jq -r '.slice.kept_run_directory' "$report")
cmp "$mesh" "$run/input.stl"
for role in printer process filament; do
    cmp "$run/$role.json" "$(jq -r ".slice.profiles.$role" "$report")"
done
study_digest() { sha256sum < "$1" | cut -d' ' -f1; }
test "$(study_digest "$step")" = "$(jq -r .step_sha256 "$run/cad.json")"
test "$(study_digest "$mesh")" = "$(jq -r .stl_sha256 "$run/cad.json")"
test "$(study_digest "$mesh")" = "$(jq -r .slice.input_sha256 "$report")"
test "$(study_digest "$step")" = "$(jq -r '.exports[0].sha256' "$report")"
time "${managed[@]}" cad_inspection/exchange.py "$step" --mesh "$mesh" --mm .03 --fraction .001
time "${managed[@]}" "${prefix}_print_checks.py"
test "$(jq -r .gcode_sha256 "$(dirname "$report")/paths.json")" = \
     "$(jq -r '.slice.primary_gcode_sha256["plate_1.gcode"]' "$report")"
time "${managed[@]}" "${prefix}_checks.py"
