#!/bin/sh
# usage: update.sh <run>
#
# Runs on the Muse VM after install.sh. Plays an upstream release that renames one skill:
# a user's install (a clone of the scratch repository, linked into a scratch folder) runs
# the README's update command, `git pull --ff-only && link`. The old name's link must go,
# the new name's link must appear, and every other link must still work.
# Ends with "RESULT update PASS" or "RESULT update FAIL".
set -u
run=$1
case $run in '' | */* | .*) echo "RESULT update FAIL bad run id"; exit 2 ;; esac
R=$HOME/.cache/pstack-muse-verify/$run
[ -d "$R/repo/skills" ] || { echo "RESULT update FAIL no install for $run"; exit 1; }
fail=0
bad() {
  echo "FAIL $*"
  fail=1
}

git -C "$R/repo" switch -qc verify-update
git clone -q -b verify-update "$R/repo" "$R/user"
"$R/user/link" "$R/udest" 2>/dev/null
n=$(find "$R/udest" -mindepth 1 -maxdepth 1 -type l | wc -l)

old=$(ls "$R/repo/skills" | tail -1)
new=${old}_renamed
git -C "$R/repo" mv "skills/$old" "skills/$new"
git -C "$R/repo" -c user.name=verify -c user.email=verify@example.invalid commit -qm "verify: rename $old"

git -C "$R/user" pull -q --ff-only && "$R/user/link" "$R/udest" || bad "the update command exited $?"
[ "$(git -C "$R/user" rev-parse HEAD)" = "$(git -C "$R/repo" rev-parse HEAD)" ] || bad "pull did not reach the release"
[ ! -e "$R/udest/$old" ] && [ ! -L "$R/udest/$old" ] || bad "the link for $old is still there"
[ -f "$R/udest/$new/SKILL.md" ] || bad "no working link for $new"
after=$(find "$R/udest" -mindepth 1 -maxdepth 1 -type l | wc -l)
[ "$after" -eq "$n" ] || bad "$after links after the update, $n before"
for l in "$R"/udest/*; do
  [ -f "$l/SKILL.md" ] || bad "link $l leads nowhere"
done
echo "update=links:$n->$after gone:$old new:$new"

if [ "$fail" -eq 0 ]; then echo "RESULT update PASS"; else echo "RESULT update FAIL"; fi
