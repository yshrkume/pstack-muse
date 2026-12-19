# Discovery

Muse picks a custom skill by searching names and descriptions with `muse.skill_search`. pstack-muse exists so that the search sees each pstack description. This proves that a search phrased as a need, without the skill's name, returns the staged skill with the description from its `skill.yaml`.

## Sub-features

- `discovery-search` Muse calls `muse.skill_search` for the need.
- `discovery-match` The results list the expected `pmv_` skill.
- `discovery-description` The listed description is the one in the staged skill's `skill.yaml`, not one that repeats the folder name.

## How to get to it (user POV)

- Ask Muse in a new side chat for a skill that helps with a task, and to search for it.

## Driving it with muse-ui

Preconditions: [Install](./install.md) passed in this run at least 90 seconds ago.

Queries, one side chat each. The marker suffix, the need, and the expected skill:

| Suffix | Need | Expected |
| --- | --- | --- |
| `d1` | start several attempts at the same task in parallel, pick the best one and merge in the strongest parts of the others | `pmv_arena` |
| `d2` | find what a code change could break outside its diff before it ships | `pmv_blast_radius` |
| `d3` | remove the patterns that make a text read as written by an AI | `pmv_unslop` |

- **Send.** For each row, `$V new` and send: `pstack-muse test, marker pmv<run><suffix>. Use muse.skill_search to look for a skill that helps me <need>. List the name and description of every result exactly as the search returned them, in one code block. Do not open, read or run any skill.` Then `$V wait`, record the title, and save `chat-<suffix>`.
- **Calls.** In a side chat for the audit, send `vm/calls.py` with the marker split in two, `pmv<run> d`. A marker matches as a prefix, so this lists the calls of `d1`, `d2` and `d3`. Save the reply as `chat-audit`.
- **Judge.** A query passes when `chat-audit` shows a `skill_search` call for its marker (the session files record `muse.skill_search` under that name), the transcript lists the expected skill, and the listed description starts with the same 40 characters as `description:` in `skills/<name>/skill.yaml` at the commit.

## Gotchas

- The user's own skills come back too, such as an older pstack copy under the real names. Only the `pmv_` result decides the query.
- A query that names the skill tests nothing. Keep needs in the user's words, as above. Muse may still add a skill name to its own search queries, as it did for `d2` on 2026-12-18 (`blast radius code change impact`). The call shows it, so say so in the verdict.
- Measured on 2026-12-18 at main `6028d15`: 3/3. Each search returned the `pmv_` skill with its `skill.yaml` description, about two minutes after install.
- If the search returns no `pmv_` skill at all, check that install staged them before you blame the descriptions. A reply listing only folder names, with descriptions that repeat them, means Muse found no `skill.yaml`.
