# Exact-text rewrites, applied before the link rewrites. A heading names the
# upstream file as <skill>/<path> (or <skill>/description for the frontmatter
# description). Each block is <<< upstream text === Muse text >>>. A block whose
# text no longer appears upstream is reported as unused.


## *
<<<
 Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
===
>>>
<<<
 Pick each subagent's reasoning level for the job, per the Subagents section.
===
>>>
<<<
 using your configured bug-fix model (default `claude-opus-5-5-xhigh-fast`)
===
>>>
<<<
 using your configured feature model (default `claude-opus-5-5-xhigh-fast`)
===
>>>
<<<
 using your configured hillclimb model (default `claude-opus-5-5-xhigh-fast`)
===
>>>
<<<
 using your configured perf-issue model (default `claude-opus-5-5-xhigh-fast`)
===
>>>
<<<
 using your configured refactoring model (default `claude-opus-5-5-xhigh-fast`)
===
>>>

## arena/SKILL.md
<<<
3. Pick the runners from the `arena runners` line in `~/.cursor/rules/pstack-models.mdc`, by default `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`. An `auto` or `inherit-parent` entry is the parent model, so omit `model` and spawn `generalPurpose`. If the Task tool rejects a slug, use the nearest valid slug of the same family or drop the seat, keep at least two runners, and say so. Families go by prefix, and the longest match wins: `claude-fable-*`, `claude-*`, and `gemini-*`, after dropping a leading `cursor-`. Any other slug's family is its text before the first hyphen. Spawn more for multiple design directions, and repeat one model when the work is generation-bound, not judgment-sensitive. Pick each subagent's reasoning level per the Subagents section of the **poteto-mode** skill.
===
3. Pick the runners. A `subagent.spawn` child always runs your own model, so other vendors come from seats, the commands your `~/TOOLS.md` names for running another vendor's coding agent: one runner with `subagent.spawn` and one per seat that may write, each writing only in its own folder. Keep at least two runners that may write. With fewer, add `subagent.spawn` runners until there are two, and say which runners share your model. If a seat fails to start, drop it, keep at least two runners, and say so. Spawn more for multiple design directions, and repeat one runner when the work is generation-bound, not judgment-sensitive.
>>>
<<<
4. Give each candidate its own output location (a git worktree where possible, otherwise `/tmp/arena-<slug>/candidate-<n>/`), per the
===
4. Give each candidate its own output location under `~/workspace` (a git worktree where possible, otherwise `~/workspace/arena-<slug>/candidate-<n>/`, never `/tmp`), per the
>>>
<<<
Spawn all N subagents in one message with `run_in_background: true`, each with the task,
===
Start all N runners at once, the `subagent.spawn` ones in one turn and the seats as background `muse.exec` commands, each with the task,
>>>
<<<
After all Phase B candidates complete, spawn one readonly judge from the `arena cross-judge pool` line in `~/.cursor/rules/pstack-models.mdc`, by default `claude-opus-5-5-high-fast`, `gemini-4-neon-xhigh`. The judge is never from the parent's vendor, and Fable counts as Claude for that check, so use the first entry from another vendor. An `auto` or `inherit-parent` entry is the parent model. If you do not know the parent's model, use the first real slug and say that the vendor check did not run. If the Task tool rejects a slug, use the nearest valid slug of the same family, then the next such entry, or skip the judge, and say so.
===
After all Phase B candidates complete, start one judge that must not change files, from a seat of another vendor than your own model, run read-only. The judge is never your own model. If no such seat starts, skip the judge and say so.
>>>

## swarm/SKILL.md
<<<
3. Pick the worker model from the `swarm workers` line in `~/.cursor/rules/pstack-models.mdc`. If the rule or that line is missing, use `claude-opus-5-5-high-fast`. For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. If the Task tool rejects a slug, use the default and say so. If it rejects the default, use the closest valid slug of the same family from its error message. For a model race, name each arm's model up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
===
3. Every `subagent.spawn` worker runs your own model. For a model race, run the other arms as seats, the commands your `~/TOOLS.md` names for running another vendor's coding agent, and name each arm's seat up front.
>>>
<<<
Spawn all N workers in one message with `subagent_type: generalPurpose`, `environment: "cloud"`, `run_in_background: true`, and the step 3 model, left unset for `auto` or `inherit-parent`. Use `environment: "local"` only when the worker needs access to something on the user's computer.

When a worker must start from a non-default pushed branch, pass `cloud_base_branch`.
===
Of the N workers, spawn the child arms in one turn with `subagent.spawn`, or as one `workflow.launch` when there are many, and start the seat arms as background `muse.exec` commands. A child takes only `message` and `items`, so the brief carries everything. A worker that writes code gets its own git worktree under `~/workspace`, made by you at the branch or commit its brief names. Work that needs another machine goes through the route your `~/TOOLS.md` gives.
>>>

## how/SKILL.md
<<<
Spawn one Task subagent with `subagent_type: generalPurpose` and `readonly: true` that explores and explains in one pass.
===
Start one child with `subagent.spawn` that explores and explains in one pass, and say in its message that it must not change files.
>>>
<<<
You have read-only access to the codebase.
===
Treat the codebase as read-only and change no file.
>>>

## interrogate/SKILL.md
<<<
with four changes. Read the `interrogate reviewers` line in place of `arena runners`. Copy
===
with three changes. Copy
>>>
<<<
Spawn each adversary as `generalPurpose`.
===
Start each adversary as a `subagent.spawn` child or a seat that may write, each in its own folder under `~/workspace`.
>>>

## automate-me/description
<<<
Drafts or revises a personal -mode skill via create-skill + unslop, optionally pulling fresh evidence from recent transcripts.
===
Drafts or revises a personal -mode skill with the Muse skill template and unslop, optionally pulling fresh evidence from recent transcripts.
>>>

## automate-me/SKILL.md
<<<
Cursor's built-in `create-skill` (authoring)
===
the Muse skill template at `/opt/muse/skills/custom-connector-setup/templates/skill/` (authoring)
>>>
<<<
Look recursively for `.cursor/skills/**/*-mode/SKILL.md` and `~/.cursor/skills/*-mode/SKILL.md` matching the user's handle. Mode skills can live in a personal category directory (`.cursor/skills/<handle>/`), not only at the top level. If one exists, confirm intent with `AskQuestion` (unless they already said "update my skill" or similar):
===
Search with `muse.skill_search` and look in `~/workspace/custom-skills/*_mode/` for a mode skill matching the user's handle. If one exists, confirm intent with `muse.create_options` (unless they already said "update my skill" or similar):
>>>
<<<
Locate the active workspace's transcripts before fanning out. The system prompt names the workspace's `agent-transcripts/` directory. Use only that path. Don't glob across `~/.cursor/projects/*/`. That crosses workspace boundaries and reads private chats from unrelated projects.
===
Read past conversations with `chat.read_messages`, or `muse.db` for a wide sweep. Never scan other agents' folders under `~/agents/`.
>>>
<<<
Each slice mining subagent reads transcripts from the workspace-scoped path the parent provides,
===
Each slice mining child reads only the conversations the parent lists in its message,
>>>
<<<
(`git log -1 --format=%cI <path>`)
===
(the modification time of its `SKILL.md`, or `git log -1 --format=%cI <path>` when its folder is under git)
>>>
<<<
Work in a worktree off main. Commit and open a PR. Don't push to main directly.
===
Save the skill in `~/workspace/custom-skills/` and confirm that `muse.skill_search` finds it. Commit and open a pull request only when that folder is under git, and only where and how your `~/AGENTS.md` allows.
>>>
<<<
A `create-skill`-style test/iterate benchmark loop isn't useful here.
===
A test/iterate benchmark loop isn't useful here.
>>>
<<<
`create-skill` alone, no mining required.
===
the Muse skill template alone, no mining required.
>>>
<<<
(e.g. `jay-mode`, `priya-mode`)
===
(e.g. `jay_mode`, `priya_mode`)
>>>
<<<
Use the `AskQuestion` tool (structured multi-choice)
===
Use `muse.create_options` (structured multi-choice)
>>>
<<<
Shape: one or two questions with 4-6 options each, `allow_multiple: true` for category questions.
===
Shape: one or two questions with 4-6 options each, several answers allowed for category questions.
>>>
<<<
Use Cursor's built-in `create-skill` skill to author the skill. Placement:

- Path: preserve an existing mode skill's category. For a new mode, use `.cursor/skills/<handle>/<handle>-mode/SKILL.md` when the repo has an established personal category for that handle. Otherwise default to `.cursor/skills/<handle>-mode/SKILL.md` in the project (or `~/.cursor/skills/<handle>-mode/` if the user prefers a personal skill).
- Handle: the user's first name or chosen identifier.
- Frontmatter `description`: trigger on their name + `/<handle>-mode` + "work in their style", not on generic keywords like "write code" or "review PR".
- Frontmatter formatting: follow `create-skill`'s YAML rules. Keep `description` as one YAML scalar. Quote it or use `description: >-` with indented continuation lines when punctuation or wrapping requires it.
- Frontmatter `disable-model-invocation: true` by default. Opt out only if the user explicitly wants their mode to apply on every turn.
===
Author the skill from `/opt/muse/skills/custom-connector-setup/templates/skill/`. Placement:

- Path: `~/workspace/custom-skills/<handle>_mode/SKILL.md` beside its `skill.yaml`, or the existing mode skill's folder.
- Handle: the user's first name or chosen identifier.
- `skill.yaml` `description`: trigger on their name + "<handle> mode" + "work in their style", not on generic keywords like "write code" or "review PR".
- `skill.yaml` formatting: keep `description` as one YAML scalar. Quote it or use `description: >-` with indented continuation lines when punctuation or wrapping requires it.
- `skill.yaml` `include_in_prompt: false` by default. Set it to true only if the user explicitly wants their mode in every conversation.
>>>
<<<
Apply the **unslop** skill and `create-skill`'s writing guidelines to every line.
===
Apply the **unslop** skill and the template's body standard to every line.
>>>

## create-verification-skill/description
<<<
Generate a project-local verification skill
===
Generate a verification skill
>>>

## create-verification-skill/SKILL.md
<<<
as a project-local skill (`.cursor/skills/verify-<app>/`)
===
as a skill in `~/workspace/custom-skills/verify_<app>/`
>>>
<<<
Write `.cursor/skills/verify-<app>/SKILL.md` with YAML frontmatter (`name: verify-<app>` and a `description` that names the app, the surface, and when to reach for it — without frontmatter the skill never registers)
===
Write `~/workspace/custom-skills/verify_<app>/SKILL.md` beside a `skill.yaml` from `/opt/muse/skills/custom-connector-setup/templates/skill/skill.yaml` (`name: verify_<app>` and a `description` that names the app, the surface, and when to reach for it, since without it `muse.skill_search` never finds the skill)
>>>
<<<
Create `.cursor/skills/verify-<app>/features/README.md`
===
Create `~/workspace/custom-skills/verify_<app>/features/README.md`
>>>

## maintain-verification-skill/description
<<<
at most one PR of proven corrections.
===
at most one pass of proven corrections, saved in the skill folder.
>>>

## maintain-verification-skill/SKILL.md
<<<
(usually `.cursor/skills/verify-*/`)
===
(usually `~/workspace/custom-skills/verify_*/`)
>>>
<<<
the project-local skill whose body
===
the verification skill whose body
>>>
<<<
any project-local verification skill
===
any verification skill
>>>
<<<
No branch, no PR.
===
No edit.
>>>
<<<
one PR ships proven doc, harness, or map corrections.
===
one pass of proven doc, harness, or map corrections lands in the skill folder.
>>>
<<<
keep it out of this PR.
===
keep it out of this pass.
>>>
<<<
For changed: one PR of proven corrections, re-read every changed file first. For clean or blocked: no PR,
===
For changed: save the proven corrections in the skill folder, re-read every changed file first. For clean or blocked: no edit,
>>>

## maintain-formal-verification-skill/SKILL.md
<<<
or for any project-local skill that runs a model checker, prover, or code-level verifier against named code. The project-local skill handles
===
or for any skill that runs a model checker, prover, or code-level verifier against named code. That skill handles
>>>

## recall/SKILL.md
<<<
Transcripts live at `~/.cursor/projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl`, where `<slug>` is the workspace path with the leading slash dropped and each "/" turned into "-" (so `/Users/you/proj` becomes `Users-you-proj`). Every line is one chat message.
===
Your chats are in `chat.list` and `chat.read_messages`, and `muse.db` searches them all. A conversation's transcript is `~/agents/agent-<id>/sessions/<id>.jsonl`, one item per line. Never scan other agents' folders.
>>>
<<<
Spawn one investigator subagent per source, in agent mode because readonly strips MCP access, and ask each
===
Spawn one investigator with `subagent.spawn` per source and ask each
>>>
<<<
Spawn parallel subagents on a fast, cheap model, each taking a slice of the corpus. Tell every subagent to order candidates by real modification time (`ls -t`) and never by UUID name,
===
Spawn parallel children with `subagent.spawn`, each taking a slice of the corpus. Tell every child to order candidates by last activity from `chat.list` or `muse.db`, read them with `chat.read_messages`,
>>>
<<<
each citing the chat UUID.
===
each citing the chat id.
>>>
<<<
cite chat findings by UUID
===
cite chat findings by chat id
>>>
<<<
and the workspace (default the active one. Never read another project's transcripts without being asked).
===
and whose chats (default your own. Never scan other agents' folders).
>>>
<<<
check them with `git` and `gh`.
===
check them with `git` and `gh`, through the route your `~/TOOLS.md` gives when this machine cannot reach the host.
>>>

## reflect/SKILL.md
<<<
Never edit a skill under `plugins/cache/`. Before approval, show its destination, `.cursor/skills/<skill>/` or `~/.cursor/skills/<skill>/`. After approval, copy the skill folder there and edit the copy. Never open a PR or push.
===
Never edit a pstack skill in `~/workspace/custom-skills/`, because an update replaces it. For a fix to one, tell the user what to change and why, and let them decide whether to report it at https://github.com/yshrkume/pstack-muse. For your own custom skill, show the file before approval and edit it after. Never open a PR or push.
>>>

## show-me-your-work/SKILL.md
<<<
Read this run's transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path). Don't glob across `~/.cursor/projects/*/`. That reads unrelated private chats.
===
Read this run's transcript, `~/agents/agent-<id>/sessions/<id>.jsonl`, where `<id>` is the `session_id` that `muse.session_status` returns. Never scan other agents' folders.
>>>
<<<
Before handing back, spawn a subagent on another vendor's model than the one that did the work. Self-review is not a substitute. The subagent reads
===
Before handing back, start a reviewer on a seat, the command your `~/TOOLS.md` names for running another vendor's coding agent, run read-only. Self-review is not a substitute. With no seat, start a `subagent.spawn` child and say in the hand-back that the review ran your own model. The reviewer reads
>>>

## no-comments/SKILL.md
<<<
1. Spawn `Task` with `subagent_type: "comment-sicko"`. Pass the scope. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill. Do not restate its rules.
===
1. Start Comment Sicko with `subagent.spawn`. Its message carries the full text of `~/workspace/custom-skills/no_comments/references/comment-sicko.md`, then the scope. Do not add rules of your own.
>>>

## poteto-mode/playbooks/autonomous-run.md
<<<
2. Pick the wake mechanism using Cursor's `/loop` command (a built-in, not a pstack skill). An event to watch (CI, a merge, a ref advancing) gets a watcher subagent that wakes you on the event, with a long time-based heartbeat as fallback. No event gets a fixed-interval heartbeat sized to when the result is worth re-checking.
===
2. Pick the wake mechanism. An event Muse can see gets `hooks.add`, with a long-interval `cron.add` heartbeat as fallback. Anything else gets `cron.add` at an interval sized to when the result is worth re-checking. Load the namespace with `tool_search.load_tool_namespace` first. Nothing shows that a cron run returns to this conversation, so the cron prompt carries the goal, the predicate and where the trail lives.
>>>
<<<
Do not park reversible work for the human or use `AskQuestion`.
===
Do not park reversible work for the human or use `muse.create_options`.
>>>

## poteto-mode/playbooks/bug-fix.md
<<<
Drive a long or stubborn hunt with Cursor's `/loop` command.
===
Keep iterating on a long or stubborn hunt until runtime evidence settles it or you reach a real blocker. Use a `cron.add` job only when the user asked for a schedule.
>>>

## poteto-mode/playbooks/eval.md
<<<
 An agent that only dispatches, polls, or packs results runs on `claude-opus-5-5-medium-fast`.
===
>>>
<<<
Read each candidate's local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names this path). Do not glob across `~/.cursor/projects/*/`. That crosses workspace boundaries and reads private chats from unrelated projects.
===
Read each candidate's transcript. A `subagent.spawn` child's is `~/agents/agent-<id>/sessions/<id>.jsonl`, with `<id>` from `subagent.list`. A seat's counts only if its output records the files it read and the commands it ran. If you cannot read a transcript, report that arm as inconclusive.
>>>

## poteto-mode/playbooks/opening-a-pr.md
<<<
Run `/deslop` from `cursor-team-kit` over the diff before commit.
===
Strip slop from the diff by hand before commit. Open a pull request only where and how your `~/AGENTS.md` allows, and run `gh` through the route your `~/TOOLS.md` gives when this machine cannot reach GitHub.
>>>
<<<
Opening a PR does not start a babysit.
===
Opening a PR does not start watching it.
>>>
<<<
Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository.
===
Open PRs ready, with `gh pr create` without `--draft`.
>>>

## poteto-mode/playbooks/investigation.md
<<<
No PR, no babysit, no `architect`
===
No PR, no `architect`
>>>

## poteto-mode/playbooks/session-pickup.md
<<<
A local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path. Do not glob across `~/.cursor/projects/*/`, that crosses workspace boundaries and reads private chats from unrelated projects), a cloud-agent URL, or a pushed branch.
===
A past conversation through `chat.read_messages` or `muse.db`, a session transcript under `~/agents/agent-<id>/sessions/` for a conversation you started, or a pushed branch. Never scan other agents' folders.
>>>

## poteto-mode/playbooks/visual-parity.md
<<<
`/loop` per component until the diff is zero.
===
Repeat per component until the diff is zero.
>>>

## poteto-mode/playbooks/authoring-a-skill.md
<<<
1. Use the **create-skill** skill (Cursor's built-in for authoring SKILL.md files).
===
1. Write the skill from `/opt/muse/skills/custom-connector-setup/templates/skill/`, with `skill.yaml` beside a `SKILL.md` that has no frontmatter. Search with `muse.skill_search` first.
>>>
<<<
2. Validate the skill: frontmatter has `name` and `description`,
===
2. Validate the skill: `skill.yaml` has `name` and `description`, `SKILL.md` has no frontmatter,
>>>

## no-prose/SKILL.md
<<<
including `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/**`, `.cursor/skills/**`, and architecture or spec docs.
===
including the repository's `AGENTS.md`, its own skill and rule folders, and architecture or spec docs. Audit `~/AGENTS.md` and `~/TOOLS.md` only when the caller names them. Never edit a pstack skill in `~/workspace/custom-skills/`, because an update replaces it.
>>>
<<<
Shrink always-on root files such as `AGENTS.md` and `CLAUDE.md` to concise survivors
===
Shrink always-on root files such as the repository's `AGENTS.md`, and `~/AGENTS.md` or `~/TOOLS.md` when named, to concise survivors
>>>
<<<
Score with automated probe tests plus a separate judge model from another vendor, counterbalancing order for pairwise comparisons.
===
Score with automated probe tests plus a separate judge on a seat of another vendor, counterbalancing order for pairwise comparisons. With no seat, call the ablation inconclusive and prune nothing.
>>>

## create-formal-verification-skill/description
<<<
Generate a project-local skill that formally verifies
===
Generate a skill that formally verifies
>>>

## create-formal-verification-skill/SKILL.md
<<<
leaves a project-local skill that lets
===
leaves a skill that lets
>>>
<<<
Write a project-local skill with frontmatter that names the area and says when to use it. Without frontmatter, the skill never registers.
===
Write a skill in `~/workspace/custom-skills/<name>/` from `/opt/muse/skills/custom-connector-setup/templates/skill/`, with a `skill.yaml` whose `description` names the area and says when to use it, beside a `SKILL.md` that has no frontmatter. Without that description, `muse.skill_search` never finds the skill.
>>>

## ketchup/SKILL.md
<<<
a chart or diagram from `/visualize`,
===
a chart or diagram drawn with code,
>>>
<<<
a `/visualize` chart for numbers
===
a chart drawn with code for numbers
>>>

## poteto-mode/SKILL.md
<<<
Bundled skills live at `../<name>/SKILL.md` from this file, so put this file's absolute path in every `poteto-agent` prompt.
===
The other pstack skills live beside this one in `~/workspace/custom-skills/`, each as `<name>/SKILL.md` with the name in snake case. The operator is the user.
>>>
<<<
- Starting any agent, whether a Task subagent or a Project worker → the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of this skill's folder. The operator's rules live in skills that only load from a slash command, so they reach another agent no other way. Keep the rest of the kickoff to the goal and the task, plus this file's absolute path for a `poteto-agent`.
===
- Starting any agent → write its whole brief into the `message` of `subagent.spawn`, per the Subagents section, and paste the full text of `~/workspace/custom-skills/poteto_mode/worker.md` into it. The runtime flags a separate rules file and tells the child not to follow it, so the operator's rules reach another agent no other way. Keep the rest of the brief to the goal and the task.
>>>
<<<
- Before commit → `/deslop` from the `cursor-team-kit` plugin. Before review → **no-comments**.
===
- Before commit → strip slop from the diff by hand. Before review → **no-comments**.
>>>
<<<
- Shipping UI / IDE / CLI → `control-ui` or `control-cli` from `cursor-team-kit`.
===
- Shipping UI / IDE / CLI → the control skill, the project's verification skill that `muse.skill_search` finds. Without one, make it with **create-verification-skill**.
>>>
<<<
- PR status → the **Babysit** playbook, not Cursor's built-in babysit skill. Landing a green stack → the **Shipping** playbook.
===
- PR status → `gh` through the route your `~/TOOLS.md` gives. Open or land a pull request only where and how your `~/AGENTS.md` allows.
>>>
<<<
Each leaf is the **principle-<title>** skill, with the title in kebab case, hyphens kept and other punctuation dropped,
===
Each leaf is `~/workspace/custom-skills/principle_<title>/SKILL.md`, with the title in snake case and other punctuation dropped,
>>>
<<<
**Just do it.** Use any MCP tool. Reversible work and external actions (team chat, ticket updates, kicking off evals) proceed without asking.
===
**Just do it.** Reversible work and harmless outside actions, such as reading a connector or starting a check, proceed without asking.
>>>
<<<
**Always pause** for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages.
===
**Always pause** for irreversible writes: force-push to shared branches, deploys, data deletion, a message to someone else.
>>>
<<<
**Use `subagent_type: "poteto-agent"` for any subagent you spawn directly inside a playbook step.** The chat that receives `/poteto-mode` runs the playbook itself. Routed workflow skills (`interrogate`, `swarm`) set their own `subagent_type`. Respect it.
===
**Start a child with `subagent.spawn`.** It takes `message`, and `items` for files, and nothing else. It runs your model and effort, and has no agent type, read-only mode or worktree option. The chat that uses this skill runs the playbook itself. Routed workflow skills (`interrogate`, `swarm`) say how to start their children. Respect it.
>>>
<<<
**Defaults for every `Task` call.** `run_in_background: true`, agent mode (readonly strips MCP), file pointers not inlined context, and an explicit model per role, Project workers included. `/setup-pstack` writes `~/.cursor/rules/pstack-models.mdc`, whose per-role lines override the defaults below and the role models in the routed skills (`arena`, `swarm`, `interrogate`). A role with no line keeps its default. A line of `inherit-parent` or `auto` runs the role on the parent model, so omit `model` and spawn `generalPurpose`, because `poteto-agent` defaults to Opus 5.5. Each code playbook reads its own line (`feature, refactoring`, `bug-fix`, `perf-issue`, or `hillclimb`), prose and judgment read `judgment and prose`, and trivial mechanical edits read `swarm workers`. If the rule has no `# defaults: 3` line, an older setup wrote it. Keep honoring its lines, and tell the user once per session to rerun `/setup-pstack`.
===
**Write the whole brief into `message`.** Put these in it, in this order. The goal. The bar, which is the whole bar, so the child adds no gate or review round of its own. The task and what it may change, with its own folder under `~/workspace` when it writes. When it writes code in its own checkout, make a git worktree under `~/workspace` for it yourself. That it must not ask the user anything, and stops only for a deploy, deleted data, a force-push to a shared branch or a message to someone outside the run. That it starts no children unless you say so. The full text of `~/workspace/custom-skills/poteto_mode/worker.md`, which holds the rest of the operator's rules. That it reads `~/workspace/custom-skills/poteto_mode/SKILL.md` in full and the principle leaves it applies. Say in the message that the child must not change files when the work is read-only. Run N children with N `subagent.spawn` calls in one turn, or one `workflow.launch` for a large batch.
>>>
<<<
- Code, prose, and judgment: `claude-opus-5-5-xhigh-fast`.
- Trivial mechanical edits: `claude-opus-5-5-high-fast`.
- Diverse review and design panels: one runner each on `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`.
===

>>>
<<<
**Fable 5.2 is an exception.** It runs outside a panel only when the user named it for this task or two Opus 5.5 xhigh runs of the same brief failed its check. Say which. Difficulty alone never qualifies.
===

>>>
<<<
**Match the model to the job.** Start from the role's line or default, keep its family, and set the level the job needs. The `/setup-pstack` budget sets each role's starting level. Panel seats keep their listed level. Raise any other role one step, up to xhigh, for the hardest or subtlest work, lower it one step for judgment, and two or more steps for routine work. No role runs above xhigh. Opus 5.5 always runs its `-fast` slug. Verification always runs on the `swarm workers` model, `claude-opus-5-5-high-fast` by default. A Gemini seat runs at `gemini-4-neon-xhigh` unless its line names another level. If the Task tool rejects a slug, never pass it again. Fall back to the role's line or default, then the calling skill's fallback, then the closest valid slug of the same family, then omit `model`. Say so.
===
**Get a second opinion or a panel from another vendor through seats**, the commands your `~/TOOLS.md` names for running another vendor's coding agent. Give every seat the same prompt. Run reviewers and judges read-only. A seat that writes gets its own folder under `~/workspace`, never `/tmp`. With no seat, use `subagent.spawn` children and say that every voice ran your own model. Say in the verdict which seats ran.
>>>
<<<
A second opinion is the same prompt on another vendor's model.
===
A second opinion is the same prompt on a seat.
>>>
<<<
Resume an existing subagent only when
===
Steer a running child with `subagent.send`. Resume one with `subagent.resume` only when
>>>
<<<
Copy its steps into the todolist tool first.
===
Load the `todo` namespace with `tool_search.load_tool_namespace`, then copy its steps into `todo.write` first.
>>>
<<<
Investigation, Bug fix, Perf issue, Hillclimb, Runtime forensics, Trace forensics, Feature, Refactoring, Prototype, Visual parity, Authoring a skill, Eval, Babysit, Shipping, Autonomous run, Autopilot-full, Autopilot-stack, Session pickup, Pause safely, Multi-phase plan, Worktree cleanup, Opening a PR.
===
Investigation, Bug fix, Perf issue, Hillclimb, Runtime forensics, Trace forensics, Feature, Refactoring, Prototype, Visual parity, Authoring a skill, Eval, Autonomous run, Session pickup, Pause safely, Multi-phase plan, Opening a PR.

Run `git` and `gh` through the route your `~/TOOLS.md` gives when this machine cannot reach the host.
>>>

## poteto-mode/worker.md
<<<
- If you start an agent, the first line of its kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the folder that holds this file.
===
- If you start an agent, paste these rules into its message as you got them.
>>>
<<<
- Open every PR ready for review, never as a draft.
===
- Where your `~/AGENTS.md` allows a pull request, open it ready for review, never as a draft.
>>>
