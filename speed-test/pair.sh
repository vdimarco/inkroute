#!/bin/bash
# One pair of timed runs of the same box: inkroute and vesuvius-ink3d, one after the other, each at its defaults.
#
#   bash pair.sh SCAN.zarr reader-v3.pth THEIRS OUT PAIR ours|theirs Z0 Z1 Y0 Y1 X0 X1
#
# THEIRS   the source folder of vesuvius-ink3d at commit 770107e
# OUT      a folder for the outputs, the logs and the table OUT/runs.tsv
# PAIR     the number of the pair; then who goes first. We changed the order from pair to pair
# The box of our timed runs (0_0 of the public benchmark): 13903 14520 3907 4385 3397 3978, on the scan of PHerc0841 named in entry/README.md
#
# OURS_PYTHON and THEIRS_PYTHON name the Python of each environment (default: python).
# Then:  python times.py OUT/runs.tsv
#
# These are the two command lines of our test. Left out is what only served our own computer: the queue, a sandbox around their program, and the log
# of the card. So this file is not the script we ran; it was tried with stand-ins for both programs only. Keep other programs off the card.
set -euo pipefail
[ $# = 12 ] || { grep '^#' "$0" | cut -c3-; exit 2; }
scan=$(realpath "$1"); weights=$(realpath "$2"); theirs=$(realpath "$3"); mkdir -p "$4"; out=$(realpath "$4"); pair=$5; first=$6; shift 6
entry=$(realpath "$(dirname "$0")/../entry")
case $first in ours) order=(ours theirs);; theirs) order=(theirs ours);; *) echo "STOP: ours or theirs goes first"; exit 2;; esac
at=$(git -C "$theirs" rev-parse HEAD 2>/dev/null || true)
[ "$at" = 770107e72c785aa202f92a31e0ed4d9a7c7f85fc ] || echo "NOTE: vesuvius-ink3d is not at the commit of our test, 770107e"
[ -e "$out/runs.tsv" ] || printf 'run\tset\tpair\tprogram\tbox\tbegin\tseconds\tloop_seconds\tcrops_read\tcores\tcounts\tnote\n' > "$out/runs.tsv"
for who in "${order[@]}"; do
  name=$pair-$who
  [ ! -e "$out/$name.zarr" ] || { echo "STOP: $out/$name.zarr exists; a run that goes on is no timed run"; exit 1; }
  find "$scan" -type f -exec cat {} + > /dev/null                          # both find the scan in the memory of the system
  begin=$(date +%H:%M:%S); a=$(date +%s.%N)
  if [ "$who" = ours ]; then
    program=inkroute
    (cd "$entry" && "${OURS_PYTHON:-python}" -m inkroute "$scan" "$out/$name.zarr" --weights "$weights" --z0 "$1" --z1 "$2" --y0 "$3" --y1 "$4" --x0 "$5" --x1 "$6") > "$out/$name.log" 2>&1
  else
    program=vesuvius-ink3d
    (cd "$theirs" && "${THEIRS_PYTHON:-python}" run_volume.py "$scan" "$out/$name.zarr" "$weights" "$@") > "$out/$name.log" 2>&1
  fi
  b=$(date +%s.%N)
  last=$(grep -E '^(DONE|VOLUME_DONE) ' "$out/$name.log" | tail -1)
  loop=$(sed -E 's/.*"seconds": ([0-9.]+).*/\1/' <<< "$last"); read=$(sed -E 's/.*"(read|predicted)": ([0-9]+).*/\2/' <<< "$last")
  printf '%s\tyour\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t-\tyes\t-\n' "$name" "$pair" "$program" "$*" "$begin" "$(awk -v a="$a" -v b="$b" 'BEGIN{printf "%.1f", b-a}')" "$loop" "$read" >> "$out/runs.tsv"
  tail -1 "$out/runs.tsv"
done
