#!/bin/sh
# usage: seats.sh
#
# Runs on the Muse VM. Prints the lines of ~/TOOLS.md that name a command in backticks,
# which the behavior probe judges its seat criterion against. Read-only.
if [ ! -f "$HOME/TOOLS.md" ]; then
  echo "seats=none (no ~/TOOLS.md)"
  exit 0
fi
grep -n '`' "$HOME/TOOLS.md" | cut -c1-200
echo "seats=$(grep -c '`' "$HOME/TOOLS.md") lines with a command"
