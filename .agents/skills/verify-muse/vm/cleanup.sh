#!/bin/sh
# usage: cleanup.sh <run>
#
# Runs on the Muse VM. Removes the pmv_ links that point into this run's scratch folder,
# then the folder. Leaves every other entry of ~/workspace/custom-skills alone.
# Safe to run twice. Ends with "RESULT cleanup PASS" or "RESULT cleanup FAIL".
set -u
run=$1
case $run in '' | */* | .*) echo "RESULT cleanup FAIL bad run id"; exit 2 ;; esac
R=$HOME/.cache/pstack-muse-verify/$run
home=$HOME/workspace/custom-skills
removed=0
for l in "$home"/pmv_*; do
  [ -L "$l" ] || continue
  case $(readlink "$l") in
    "$R"/*)
      rm "$l"
      removed=$((removed + 1))
      ;;
  esac
done
rm -rf "$R"
left=$(find "$home" -maxdepth 1 -name 'pmv_*' | wc -l)
echo "cleanup=removed:$removed pmv_left:$left scratch:$([ -e "$R" ] && echo present || echo gone)"
if [ "$left" -eq 0 ] && [ ! -e "$R" ]; then echo "RESULT cleanup PASS"; else echo "RESULT cleanup FAIL"; fi
