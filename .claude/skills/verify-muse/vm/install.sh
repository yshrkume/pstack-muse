#!/bin/sh
# usage: install.sh <run> <ref> <repository url>
#
# Runs on the Muse VM, sent by `muse-ui script`. Clones pstack-muse at <ref> into
# ~/.cache/pstack-muse-verify/<run>/, checks ./link against a scratch folder, and
# stages every skill in ~/workspace/custom-skills as a pmv_<name> link, so Muse indexes
# them without touching skills the user already has under the real names.
# Prints key=value lines and ends with "RESULT install PASS" or "RESULT install FAIL".
set -u
run=$1 ref=$2 url=$3
case $run in '' | */* | .*) echo "RESULT install FAIL bad run id"; exit 2 ;; esac
R=$HOME/.cache/pstack-muse-verify/$run
home=$HOME/workspace/custom-skills
fail=0
bad() {
  echo "FAIL $*"
  fail=1
}

mkdir -p "$R"
if ! git clone -q "$url" "$R/repo" || ! git -C "$R/repo" -c advice.detachedHead=false checkout -q "$ref"; then
  echo "RESULT install FAIL clone or checkout"
  exit 1
fi
echo "head=$(git -C "$R/repo" rev-parse --short=12 HEAD)"
echo "version=$(awk '$1 == "version" {print $2}' "$R/repo/upstream")"
n=$(find "$R/repo/skills" -mindepth 1 -maxdepth 1 -type d | wc -l)
echo "skills=$n"
echo "digest=$(cd "$R/repo" && find skills -type f -print0 | LC_ALL=C sort -z | xargs -0 cat | sha256sum | cut -c1-16)"

# Skills tell Muse to run their shell helpers by path, which needs the executable bit.
scripts=0 runnable=0
shebang='^#!(/bin/(ba)?sh|/usr/bin/env (ba)?sh)$'
for f in $(grep -rlE "$shebang" "$R/repo/skills"); do
  head -1 "$f" | grep -qE "$shebang" || continue
  scripts=$((scripts + 1))
  if [ -x "$f" ]; then runnable=$((runnable + 1)); else bad "${f#"$R"/repo/} is a shell script without the executable bit"; fi
done
echo "scripts=$runnable/$scripts executable"

# ./link into a scratch folder: one link per skill, a second run changes nothing,
# and a folder of the user's own with a skill's name is kept, with a warning.
"$R/repo/link" "$R/dest" 2>"$R/link.err" || bad "link exited $?"
links=$(find "$R/dest" -mindepth 1 -maxdepth 1 -type l | wc -l)
[ "$links" -eq "$n" ] || bad "link made $links links for $n skills"
for l in "$R"/dest/*; do
  [ -f "$l/SKILL.md" ] && [ -f "$l/skill.yaml" ] || bad "link $l has no SKILL.md and skill.yaml"
done
before=$(ls -l "$R/dest" | sha256sum)
"$R/repo/link" "$R/dest" 2>>"$R/link.err" || bad "second link run exited $?"
[ "$(ls -l "$R/dest" | sha256sum)" = "$before" ] || bad "a second link run changed the links"
own=$(ls "$R/repo/skills" | head -1)
mkdir -p "$R/own/$own"
echo mine >"$R/own/$own/note"
"$R/repo/link" "$R/own" 2>"$R/own.err"
[ -f "$R/own/$own/note" ] && [ ! -L "$R/own/$own" ] || bad "link replaced the user's own folder $own"
grep -q "$own is your own" "$R/own.err" || bad "link gave no warning for the user's own folder"
echo "link=links:$links rerun:same own:kept"

# Stage under pmv_: rename each skill in skill.yaml and point the links between skills at
# the pmv_ names, so a staged skill never reads the user's real one.
stale=$(find "$home" -maxdepth 1 -name 'pmv_*' 2>/dev/null | wc -l)
if [ "$stale" -ne 0 ]; then
  bad "$stale pmv_ entries are already in $home; run cleanup.sh for that run first"
else
  mkdir -p "$R/staged" "$home"
  for d in "$R"/repo/skills/*/; do
    s=$(basename "$d")
    t=$R/staged/pmv_$s
    cp -R "$d" "$t"
    find "$t" -type f | while read -r f; do
      sed -e "s#^name: \"$s\"\$#name: \"pmv_$s\"#" -e 's#custom-skills/\([a-z0-9_]\{1,\}\)/#custom-skills/pmv_\1/#g' "$f" >"$f.tmp" && cat "$f.tmp" >"$f" && rm "$f.tmp"
    done
    ln -s "$t" "$home/pmv_$s"
  done
  staged=$(find "$home" -maxdepth 1 -name 'pmv_*' -type l | wc -l)
  [ "$staged" -eq "$n" ] || bad "staged $staged of $n skills"
  dangling=0
  for p in $(grep -rhoE 'custom-skills/[a-z0-9_]+/' "$R/staged" | sort -u); do
    [ -d "$HOME/workspace/$p" ] || dangling=$((dangling + 1))
  done
  [ "$dangling" -eq 0 ] || bad "$dangling links between staged skills lead nowhere"
  echo "stage=pmv:$staged dangling:$dangling"
fi

if [ "$fail" -eq 0 ]; then echo "RESULT install PASS"; else echo "RESULT install FAIL"; fi
