# Update

The README tells users to keep current with `git pull --ff-only` and `link`, often from a daily `cron.add` job. A release can rename or drop a skill. This proves that the update command removes the link of a skill that is gone, adds the link of a new one, and leaves the rest working.

## Sub-features

- `update-pull` The user's clone fast-forwards to the release.
- `update-gone` The link of the renamed skill's old name is removed.
- `update-new` The new name gets a working link.
- `update-rest` Every other link still leads to a `SKILL.md`, and the count is unchanged.

## How to get to it (user POV)

- Ask Muse to run the README's update command after a release.

## Driving it with muse-ui

Preconditions: [Install](./install.md) passed in this run, in the chat you keep open.

- **Run.** In the install chat, send the SKILL.md wrapper with marker `pmv${RUN}update` and the command from `$V script .claude/skills/verify-muse/vm/update.sh "$RUN"`. Then `$V wait 300 '^RESULT update '` and save `chat-update`. Do not overwrite `chat-install`, because the app drops older replies from the transcript.
- **Judge.** Pass when the reply ends with `RESULT update PASS`. The `update=` line names the skill that was renamed.

## Gotchas

- update.sh makes the release itself. It renames the last skill in a local commit of the scratch clone, then a second clone plays the user's install. Nothing is pushed, and GitHub is not involved.
- This does not prove a real release from cursor/plugins. A release that drops a skill shows up in `generate` output as `remove <name>`, and CI checks that.
