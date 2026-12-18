# Arena

Open a todolist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick the runners. A `subagent.spawn` child always runs your own model, so other vendors come from seats, the commands your `~/TOOLS.md` names for running another vendor's coding agent: one runner with `subagent.spawn` and one per seat that may write, each writing only in its own folder. Keep at least two runners that may write. With fewer, add `subagent.spawn` runners until there are two, and say which runners share your model. If a seat fails to start, drop it, keep at least two runners, and say so. Spawn more for multiple design directions, and repeat one runner when the work is generation-bound, not judgment-sensitive.
4. Give each candidate its own output location under `~/workspace` (a git worktree where possible, otherwise `~/workspace/arena-<slug>/candidate-<n>/`, never `/tmp`), per the [principle-separate-before-serializing-shared-state](~/workspace/custom-skills/principle_separate_before_serializing_shared_state/SKILL.md) skill.

## Phase B: Fan out

Start all N runners at once, the `subagent.spawn` ones in one turn and the seats as background `muse.exec` commands, each with the task, the path to the shared grounding, its own output path, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected.

If a candidate produces no output, proceed with N-1 and note the dropout.

## Phase C: Cross-judge

After all Phase B candidates complete, start one judge that must not change files, from a seat of another vendor than your own model, run read-only. The judge is never your own model. If no such seat starts, skip the judge and say so. While you read in Phase D, the judge scores each candidate, by path label, on each rubric criterion and recommends a base.

## Phase D: Pick a base

Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare with the cross-judge when Phase C ran one. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

## Phase E: Graft

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the [principle-redesign-from-first-principles](~/workspace/custom-skills/principle_redesign_from_first_principles/SKILL.md) skill, so the result stays coherent under one mental model. Don't paste mechanically.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the [principle-prove-it-works](~/workspace/custom-skills/principle_prove_it_works/SKILL.md) skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict or that Phase C skipped the judge, each graft with its source candidate, what was rejected and why, any convergence or dropouts, and the verification result.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
