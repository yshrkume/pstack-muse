"""usage: calls.py <marker part> <marker part> ...

Runs on the Muse VM. Prints the tool calls of each side chat whose first message holds
the marker, read from Muse's session files (~/agents/*/sessions/*.jsonl). The chat
transcript in the app never shows tool calls, so this is the record of what Muse ran.

The marker arrives in parts and is joined here, so the chat that runs this script,
whose own message holds the parts, does not match itself.
"""
import glob
import json
import os
import sys

marker = "".join(sys.argv[1:])
files = sorted(glob.glob(os.path.expanduser("~/agents/*/sessions/*.jsonl")), key=os.path.getmtime)[-300:]
found = 0
for path in files:
    with open(path, encoding="utf-8", errors="replace") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    items = [r.get("item") or {} for r in rows if r.get("type") == "item"]
    first_user = next((i.get("text", "") for i in items if i.get("role") == "user"), "")
    if marker not in first_user:
        continue
    found += 1
    print(f"chat {found}: {first_user[:80]!r}")
    for i in items:
        if i.get("name") and "arguments" in i:
            print(f"  call {i['name']} {str(i['arguments'])[:300]}")
print(f"chats={found}")
