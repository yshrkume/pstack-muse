# Automate me

A guided flow for turning the user's working conventions into a skill agents will follow. The output is one `-mode` skill tailored to them (e.g. `jay_mode`, `priya_mode`).

This skill orchestrates three others: an inline mining pass (see step 1), the Muse skill template at `/opt/muse/skills/custom-connector-setup/templates/skill/` (authoring), and the [unslop](~/workspace/custom-skills/unslop/SKILL.md) skill (prose discipline). It sequences them. It doesn't replace them.

## Flow

### 0. Check for an existing skill

Search with `muse.skill_search` and look in `~/workspace/custom-skills/*_mode/` for a mode skill matching the user's handle. If one exists, confirm intent with `muse.create_options` (unless they already said "update my skill" or similar):

- Update the existing skill (default for repeat runs)
- Start fresh (rare, ask why before doing it)

Update mode changes the rest of the flow:
- Step 1 mines only history since the skill was last edited (the modification time of its `SKILL.md`, or `git log -1 --format=%cI <path>` when its folder is under git).
- Step 2 asks what's changed or missing, not what to capture from zero.
- Step 4 edits the existing file in place. Preserve sections the user hasn't contradicted. Revise ones with new evidence. Add new sections only for genuinely new rules.

### 1. Mine their history

Read past conversations with `chat.read_messages`, or `muse.db` for a wide sweep. Never scan other agents' folders under `~/agents/`.

Survey recent agent conversations within that scope for recurring patterns. Run multiple parallel subagents across slices of history (e.g. last 2-4 weeks, split into 3 slices so each has enough material). Each slice mining child reads only the conversations the parent lists in its message, looks for the signals below, and returns a short structured list of patterns it saw with evidence pointers. Default signals worth hunting:

- Response preferences (length, tone, format, "dumb it down" corrections)
- Delegation habits (subagents, models, specialized workflows, parallelism)
- Verification posture (what "done" means, unit tests vs live repro, reviewers)
- Code and prose discipline (style, principles cited, lint/format tools)
- Process conventions (worktrees, commits, PRs, review/merge tooling)
- Meta preferences (fixing skills mid-task, proposing new ones)

Cross-check across slices before elevating a signal. Patterns seen in 2+ slices are high-confidence. Lone signals are weak and usually get dropped.

### 2. Ask the user directly

Mining misses intent that hasn't come up yet. Use `muse.create_options` (structured multi-choice) rather than asking the user to type from scratch.

Shape: one or two questions with 4-6 options each, several answers allowed for category questions. Start broad ("Which areas matter most?"), then follow up on selected areas with specific options. After the structured rounds, one free-form chat question catches anything the options missed.

Don't dump 20 questions.

### 3. Cluster findings

Group the combined signals into sections. Common ones (use only what applies):

- **Response style**: length, tone, format.
- **Autonomy**: how much to do without asking, MCP tool use.
- **Understand first**: which skills to reach for when scoping or investigating a change.
- **Subagents**: default, parallelism, model-to-task, specialized workflows.
- **Prose / code discipline**: principles, lint tools, style guides.
- **Review and verify**: repro posture, verification skills, live-testing tools.
- **Process**: git worktrees, commits, PRs, review/merge tooling.
- **Skills**: skill-authoring habits, fix-the-skill-first, proposing new skills.

The [poteto-mode](~/workspace/custom-skills/poteto_mode/SKILL.md) skill shows the shape. Read it for granularity. Don't copy its content. The user's rules are not the same as poteto-mode's.

### 4. Draft the skill

Author the skill from `/opt/muse/skills/custom-connector-setup/templates/skill/`. Placement:

- Path: `~/workspace/custom-skills/<handle>_mode/SKILL.md` beside its `skill.yaml`, or the existing mode skill's folder.
- Handle: the user's first name or chosen identifier.
- `skill.yaml` `description`: trigger on their name + "<handle> mode" + "work in their style", not on generic keywords like "write code" or "review PR".
- `skill.yaml` formatting: keep `description` as one YAML scalar. Quote it or use `description: >-` with indented continuation lines when punctuation or wrapping requires it.
- `skill.yaml` `include_in_prompt: false` by default. Set it to true only if the user explicitly wants their mode in every conversation.

### 5. Iterate on prose

Apply the [unslop](~/workspace/custom-skills/unslop/SKILL.md) skill and the template's body standard to every line.

Show the draft to the user and take feedback. Expect multiple iterations. Cut ruthlessly. A mode skill is not a manual.

### 6. Land it

Save the skill in `~/workspace/custom-skills/` and confirm that `muse.skill_search` finds it. Commit and open a pull request only when that folder is under git, and only where and how your `~/AGENTS.md` allows.

## Guardrails

- **Don't overfit to one conversation.** A preference stated once and contradicted another time is noise. Require multiple instances before codifying it.
- **Don't be clever.** Restating other skills' contents, inventing metaphors, or writing "poetic" prose for an agent reader is cost without benefit. Keep it operational.
- **Reference, don't inline.** Other skills the user relies on should appear as path references, not pasted excerpts. Same for any principle docs they maintain elsewhere.
- **Keep sections minimal.** Only add a section if the user has a specific, non-default rule there. "Communicate clearly" is not a section. "Short paragraphs. Tables when comparing options. Bullets only when items are genuinely parallel." is.
- **Name conventions generic.** Use "the user" or "the human" in imperatives, not the author's first name.
- **Don't force symmetry.** If a user has no process rules worth writing down, skip the Process section entirely.

## Evaluation

A `-mode` skill is subjective output. A test/iterate benchmark loop isn't useful here. Vibe-check with the user: does it read like them? Did it miss anything? Then ship.

Run a description-optimization loop only if the skill's trigger accuracy turns out to be a problem in practice.

## When not to use

- User wants a task-specific skill (not working conventions): the Muse skill template alone, no mining required.
- User wants to capture one narrow workflow (e.g. "how I write commit messages"). That's a regular skill, not a mode skill.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
