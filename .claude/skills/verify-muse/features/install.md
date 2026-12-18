# Install

A user installs pstack-muse by asking Muse to clone the repository and run `link`. This proves that Muse can do that for the commit, that `link` behaves as the README says, and that the skills Muse ends up with are byte for byte the commit's.

## Sub-features

- `install-clone` Muse clones the repository over HTTPS and checks out the commit. `head`, `version`, `skills` and `digest` equal `expect.txt`.
- `install-link` `link` into a scratch folder makes one link per skill, each with `SKILL.md` and `skill.yaml`. A second run changes nothing. A folder of the user's own with a skill's name is kept, with a warning.
- `install-scripts` Every shell helper in `skills/` has the executable bit, because the skills tell Muse to run them by path.
- `install-stage` Every skill is linked into `~/workspace/custom-skills` as `pmv_<name>`, and no link between staged skills leads nowhere.

## How to get to it (user POV)

- Ask Muse in a new side chat to clone the repository and run `link`, as the README's Install section shows.

## Driving it with muse-ui

Preconditions: the baseline in [README.md](./README.md).

- **Run.** `$V new`, then send the SKILL.md wrapper with marker `pmv${RUN}install` and the command from `$V script .claude/skills/verify-muse/vm/install.sh "$RUN" "$REF" "$URL"`. Then `$V wait 300 '^RESULT install '`, record the title, and save `chat-install`.
- **Judge.** Pass when the reply ends with `RESULT install PASS` and its `head`, `skills` and `digest` lines equal those in `expect.txt` (`grep -F` each line in `chat-install.txt`). Each `FAIL` line says what failed: a file without the executable bit is `install-scripts`, and a `link` or `staged` line is `install-link` or `install-stage`. A failed `install-scripts` alone does not block Discovery and Behavior, which run no helper.
- **Keep the chat.** [Update](./update.md) runs its second turn here.

## Gotchas

- `expect` shortens the head to 12 characters, as install.sh does. Compare `head=` lines, not whole SHAs.
- Muse indexes a new skill folder within about a minute, with no restart. Start [Discovery](./discovery.md) 90 seconds after the install reply.
- A stale `pmv_` entry from a crashed run makes install.sh refuse to stage. Its `FAIL` line says so. Run cleanup.sh with the old run id, which is the folder name under `~/.cache/pstack-muse-verify/` on the VM.
- Measured on 2026-12-18 at main `6028d15`: install-clone, install-link and install-stage passed. install-scripts failed for `statechart/scripts/statechart` and `show_me_your_work/scripts/log.sh`, which upstream ships as executable, because `generate` wrote every file with the default mode. [#3](https://github.com/yshrkume/pstack-muse/pull/3) made `generate` keep the executable bit. Measured on 2026-12-18 at `ff963a0`: install-scripts gave `scripts=2/2 executable` and the run ended with `RESULT install PASS`.
