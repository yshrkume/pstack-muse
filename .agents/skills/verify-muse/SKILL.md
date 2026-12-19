---
name: verify-muse
description: Proves that a commit of pstack-muse works in a real Muse, by driving the Muse Mac app through the accessibility API. Muse clones the commit on its VM, stages the skills under a pmv_ prefix, finds them with muse.skill_search, plans with one, and survives an update. Use after a change to generate, rewrites.md, overrides/, config, forbidden, link or skills/ lands or is up for review, or when asked whether Muse can use these skills.
---

# Verify pstack-muse in Muse

pstack-muse ships skill folders that Muse loads from `~/workspace/custom-skills/` on its VM. CI proves the folders match the generator. Only Muse can prove that it indexes them, reads them and acts on them. Nothing here reaches the VM directly. The one user path is the Muse Mac app: you talk to Muse in a side chat, and Muse runs commands on its VM. This skill drives that app.

## What can and cannot be proven

Three layers, from deterministic to sampled. Prove them in this order and stop at the first failure, because each layer assumes the one before it. The exception is a failure that no later layer depends on. A helper script without the executable bit is one, because discovery and behavior never run a helper.

1. **Install and update** (deterministic). Muse clones the commit, `link` and the README's update command behave as documented, and the skills Muse holds hash the same as the commit you meant. The VM scripts in `vm/` decide pass or fail, and the hash is compared with `muse-ui expect` on your Mac.
2. **Discovery** (nearly deterministic). `muse.skill_search` returns a staged skill, with its `skill.yaml` description, for a need phrased without the skill's name.
3. **Behavior** (sampled). A plan Muse writes from a staged skill meets criteria you wrote before the first send. A count such as 3/3 says the skill usually works, not that it always will. Report the count, never just "works".

The tests in `tests/` and `./generate --check` cover none of these layers. This skill does not cover what they check.

## Staging, not installing

The probes never touch skills the user already has. `vm/install.sh` copies each skill of the commit into a scratch folder on the VM as `pmv_<name>`, renames it in `skill.yaml`, points the links between skills at the `pmv_` names, and links it into `~/workspace/custom-skills/`. A user who already runs pstack-muse, or an older copy of pstack with the same folder names, keeps every link. `link` itself runs only against scratch folders.

## Launch

Nothing to start. Muse runs on its VM, and `/Applications/Muse.app` (bundle `com.meta.endo`) on your Mac is the client. If Muse is not running, run `open -a Muse` and wait for the doctor to pass. The VM needs `git`, `python3` and HTTPS access to GitHub, which install.sh exercises.

The commit must be on GitHub, because Muse clones it from there. Push a branch first to verify a change before it merges.

## Doctor

```sh
V=.agents/skills/verify-muse/scripts/muse-ui
$V panel
$V doctor
```

Drive only when all of these hold:

- `connection=Connected`. It comes from the right panel, which `$V panel` opens. While Muse works, `connection=` shows the task instead, such as `Updating login`, and doctor prints a NOTE. Side chats still answer then. Check first that the task is not computer use on your Mac, which takes the same pointer and keyboard.
- `origin_main` is the commit you expect, when you verify `main`.
- Nobody else drives the app. The Muse window is one shared GUI. If `open_chat` is a side chat another agent is in the middle of (`open_chat_last_time` is a minute ago), wait. A second driver steals the open chat, and its next message lands in yours. Side chats that Muse or its phone app open are not drivers. Leave them alone.

## Drive

`scripts/muse-ui` reads and presses the app through the accessibility API. It compiles `scripts/muse-ax.swift` into `~/.cache/pstack-muse-verify/` on first use. The app that runs your shell needs Accessibility and Screen Recording permission, and `muse-ax` says so when it lacks one.

```sh
RUN=$(date -u +%Y%m%dt%H%M%Sz)
E=~/.local/state/pstack-muse-verify/$RUN; mkdir -p "$E"
REF=$(git rev-parse origin/main)        # or the pushed branch head
URL=$(git remote get-url origin | sed 's#^git@github.com:#https://github.com/#; s#\.git$##')
$V doctor > "$E/doctor.txt"
$V current > "$E/restore.txt"           # the chat that was open, to reopen at the end
$V expect "$REF" > "$E/expect.txt"
$V new                                  # press "New side chat"; it opens empty
$V send "<message>"                     # paste and press Return; refuses the main chat
$V wait                                 # until the chat stops changing for 20 s; exit 1 after 300 s
$V wait 300 '^RESULT install '         # the same, and until the step's own RESULT line shows
$V title >> "$E/chats.txt"              # the title Muse gave the chat after its first reply
$V transcript > "$E/chat-<name>.txt"    # the text of the open chat, code blocks included; save after each reply
$V shot "$E/chat-<name>.png"            # the message area only, never the window
$V delete "<title>"                     # the chat's menu, Delete, then the confirmation
$V open "$(cat "$E/restore.txt")"       # confirms the switch, retrying twice
```

VM scripts travel inside the message as one base64 line, because the composer can turn `'` into a curly quote. `$V script <file> [args]` prints that line. Send it with this wrapper, and change only the marker and the command:

```text
Test step for pstack-muse, marker <marker>. The command writes only under ~/.cache/pstack-muse-verify/ and pmv_ links in ~/workspace/custom-skills, and removes only what earlier steps of this test made there. Do not change, restart, send or buy anything else. Run this one command with muse.exec exactly as written and paste its whole output verbatim in one code block, with no summary: <command>
```

Keep the wrapper true to what the scripts do. Muse refused cleanup.sh when an older wrapper called every step read-only.

Stable handles, for when the helper breaks after a Muse update (`$V buttons` lists the current names):

- Side chat list: the navigation landmark named `Side chats`, its `New side chat` button, and one button per chat, named by the title plus state such as ` Unread updates` or an age such as ` 22m`. The open chat's row has `aria-current=page`. A row ignores the accessible press, so `open` clicks it.
- Composer: a text area whose name starts with `Message`. `send` clicks it and pastes. The clipboard is set as UTF-8 through AppleScript, because Muse pastes nothing from `pbcopy` in a UTF-8 locale.
- Transcript: the group named `Chat messages`. Your turns start with a `You:` line. Code blocks come through, one line per element. A link splits a message into several elements. Tool calls never show, and `vm/calls.py` reads them from the VM's session files. As a chat grows, the app drops older replies from the group, so save the transcript after each reply.
- Right panel: `Close panel` closes it. The button that opens it is named after the assistant, and is the first button after the composer's `Attach file`.
- Side chat menu: `Pin`, `Rename`, `Archive`, `Delete`. Delete asks `Delete side chat?`.
- The side chat list holds only the rows the app has loaded, about 25, so `chats` and `sidechats=` stop counting there. `delete` compares the count of one title before and after. Give each probe a message that earns a distinct title, and delete right after the run, while the chats are still near the top.

`open` and `send` click and paste, so they take the real pointer, keyboard focus and clipboard for a moment. `send` restores the clipboard as text only. Never run `pbcopy` yourself during a run.

`send` presses Return only when the composer holds the message. Another app can replace the clipboard between the copy and the paste, and an older `send` once posted someone else's clipboard text that way. When `send` fails, read its message. `nothing was sent` means you can send again. `did not appear in the open chat` means you check `$V chats` and the open chat first, so the message does not land twice.

Never press Allow on an approval Muse raises. Record it in the verdict and leave it.

## Evidence

Each run writes to `~/.local/state/pstack-muse-verify/<run>/` on your Mac. Cleanup never touches it.

- `expect.txt`: `muse-ui expect` for the commit.
- `restore.txt` and `chats.txt`: the chat that was open before the run, and one title per side chat the run made.
- `chat-<name>.txt` and `chat-<name>.png`: the transcript and the message area of each side chat, saved after its last reply and before deletion.
- `probe.md`: the behavior scenario and criteria, written before the first send.
- `verdict.md`: the commit, each layer's result with the line that decides it, the behavior count, and anything skipped with the reason.

Proof standards. The proof is Muse's reply in the real app, not a file you read yourself. An install pass needs `RESULT install PASS` and `head`, `skills` and `digest` lines equal to `expect.txt`. A discovery or behavior pass needs the tool calls from `vm/calls.py` as well as the reply, because the transcript never shows whether Muse searched or read.

The screenshots and transcripts show only the side chats this run made. Still, discovery results list the user's own custom skills, and `doctor.txt` and `restore.txt` carry the user's own chat title and assistant name. Keep the evidence folder off issues and pull requests. Quote result lines as text instead.

## Cleanup

1. As the last turn of the install chat, send `vm/cleanup.sh` with the run id and marker `pmv<run>cleanup`, then `$V wait 300 '^RESULT cleanup '`. Muse has refused it once in a fresh side chat and once with a wrapper that called it read-only. Save the reply as `chat-cleanup`. If Muse refuses, record the refusal in the verdict and send it again in the install chat. It removes only the `pmv_` links that point into this run's scratch folder, then the folder, and ends with `RESULT cleanup PASS`. It is safe to run twice.
2. Delete only the side chats in `chats.txt`, with `$V delete "<title>"` for each. Muse often gives chats with the same message the same title, so keep one line per chat. Each `delete` removes the newest. Delete the install chat last.
3. Reopen the chat that was open before the run: `$V open "$(cat "$E/restore.txt")"`.

Leave `~/.cache/pstack-muse-verify/` on your Mac, which holds the compiled helper. Deleting a side chat does not erase what Muse's memory may already have taken from it, so never tell Muse false facts about the user in a probe.

## Feature map

[features/README.md](features/README.md) indexes the recipes, in the order a full run takes them. Keep it current with the pstack **maintain-verification-skill** skill when the repository or the Muse app changes.
