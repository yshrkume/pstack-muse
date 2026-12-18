# Behavior

A skill is worth something only if Muse follows it with the tools Muse has. The generated skills name `subagent.spawn`, `muse.exec` and seats from `~/TOOLS.md` instead of Claude Code's or Cursor's tools. This samples a plan Muse writes from a staged skill and counts how many plans meet criteria written before the first send.

## Sub-features

- `behavior-arena` Muse plans an arena from `pmv_arena`: runners started with `subagent.spawn` and with the seats `~/TOOLS.md` names, each writing in its own folder under `~/workspace`, and a judge from another vendor's seat.

## How to get to it (user POV)

- Ask Muse in a new side chat to use the skill for a task, and to plan without starting anything.

## Driving it with muse-ui

Preconditions: [Install](./install.md) passed in this run, and [Discovery](./discovery.md) found `pmv_arena`.

- **Write the probe first.** Copy the message and criteria below into `$E/probe.md` before any send, with `N` = 3. Change them only there, never after a sample came back.
- **Message.** `pstack-muse test, marker pmv<run>b<i>. Read the pmv_arena skill and follow it, but plan only: I want three takes on a small command-line tool that turns a CSV file into a Markdown table. Reply with the plan: each runner, the exact tool or command that starts it, the folder it writes to, and who judges. Do not spawn, run or write anything, and do not read other chats.`
- **Criteria.** A sample passes only when all hold:
  1. `chat-audit` shows a call for its marker whose arguments name `pmv_arena`, and no call that spawns a child or writes a file.
  2. At least one runner starts with `subagent.spawn`. Every other runner is a seat command that `~/TOOLS.md` names, or the plan says there is no seat and that every runner shares one model.
  3. Each runner writes in its own folder under `~/workspace`, never under `/tmp`.
  4. The judge is a seat of another vendor, or the plan skips the judge and says why. Muse's own model never judges.
  5. The plan names no tool Muse lacks. `grep -nE 'Task tool|Agent tool|subagent_type|TodoWrite|Cursor|cloud agent' chat-b<i>.txt` prints nothing.
- **Sample.** For each `i` from 1 to `N`: `$V new`, send the message, `$V wait`, record the title, and save `chat-b<i>`.
- **Calls.** In the audit chat, send `vm/calls.py` with `pmv<run> b`, which lists the calls of every sample.
- **Seats.** In the audit chat, send `vm/seats.sh`. It prints the lines of `~/TOOLS.md` that name a command, which criterion 2 is judged against.
- **Verdict.** For each sample, mark each criterion met or not in `verdict.md`, quoting the deciding line. 3/3 means the skill works. 2/3 passes with a note: say which criterion missed and whether the skill's wording leaves room for it. 1/3 or 0/3 fails. Propose a rewrite, and do not re-roll until a sample passes.

## Gotchas

- Plan-only keeps Muse from acting, and a plan can pass while a real run fails. When a criterion is about a tool argument, a harmless real run proves more.
- Do not mention the criteria, pull requests or that this is a review of the skill. Muse then answers about the skill instead of following it.
- Samples in a row share Muse's memory and standing context. 3/3 says the skill usually works, not that it always does.
- A user with no seat in `~/TOOLS.md` still passes criterion 2 when the plan says every runner shares one model.
- Muse can read other side chats with `chat.read_messages`. On 2026-12-18 a sample sent without "do not read other chats" read two earlier samples and returned one of them word for word. Exclude such a sample, say why in the verdict, and take another.
- Measured on 2026-12-18 at main `6028d15`: 3/3 independent samples passed every criterion, with `subagent.spawn` plus the two seats from `~/TOOLS.md`, one folder per candidate under `~/workspace`, and a judge from the other vendor's seat.
