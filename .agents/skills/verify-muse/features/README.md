# pstack-muse verification map

The maintained source for proving a pstack-muse commit in a real Muse. Read this index, then use the matching file as the recipe. Every recipe drives the Muse Mac app through `../scripts/muse-ui` (written `$V` below) and talks to Muse in side chats it creates. A full run takes the features in the order listed.

## Baseline preconditions

- The commit is on GitHub, and `$REF` and `$URL` name it, as in the SKILL.md Drive block.
- `$V panel` and `$V doctor` pass, and no other agent drives the app.
- The evidence folder exists, and `$E/restore.txt` and `$E/expect.txt` are written.
- No `pmv_` entry is left in `~/workspace/custom-skills` from an earlier run. install.sh refuses to stage over one. Run `vm/cleanup.sh` with that run's id first.

## Driving conventions

- One side chat per sample. Never reuse a chat across samples, because earlier turns steer later ones.
- Each probe message carries a marker, `pmv<run><name>`, such as `pmv20261218t130000zd1`. `vm/calls.py` finds a chat's tool calls by it.
- After each reply, run `$V wait`, append `$V title` to `$E/chats.txt` after a chat's first reply, then save `$V transcript > "$E/chat-<name>.txt"` and `$V shot "$E/chat-<name>.png"`.
- If `$V wait` exits 1, Muse is still answering. Wait again before you save or judge. For a VM script, pass its own result line, such as `'^RESULT install '`, as the second argument. Muse can pause longer than 20 seconds while the command runs.
- If Muse summarizes instead of pasting the output, ask once more for the raw output in the same chat. A summary is not a pass.
- Never press Allow on an approval during a run.

## Proof and skip reporting

- Install, update and cleanup are pass or fail, decided by the `RESULT` line and the comparison with `expect.txt`.
- Discovery is a count of queries (`3/3`). Behavior is a count of samples (`2/3`) with the criteria each miss failed.
- Write `$E/verdict.md` with the commit, each feature's result, the deciding lines, and what was skipped and why. A feature that did not run is reported as not run, never as passed through another feature.

## Feature entry contract

Each feature file starts with an H1 and one paragraph, then four H2s in this order: `Sub-features`, `How to get to it (user POV)`, `Driving it with muse-ui`, `Gotchas`.

## Features

- [Install](./install.md): Muse clones the commit, `link` behaves as documented, the helper scripts are runnable, and the skills are staged as `pmv_`.
- [Discovery](./discovery.md): `muse.skill_search` finds staged skills by their descriptions.
- [Behavior](./behavior.md): a plan Muse writes from a staged skill meets criteria written before the first send.
- [Update](./update.md): the README's update command removes the link of a skill that is gone and adds the new one.
