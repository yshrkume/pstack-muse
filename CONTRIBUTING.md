# Contributing to pstack-muse

The skills in `skills/` are generated. Never edit them by hand. Change the rules that make them, then regenerate. CI fails a pull request that edits `skills/` by hand.

## Report a problem

Open an issue with one of the templates.

- **A skill misbehaves in Muse.** Muse did something wrong while it followed a skill.
- **A held skill.** The update workflow opens this one itself when a new pstack release cannot be generated.
- **A feature request.**

A problem in pstack's own method or wording belongs in [cursor/plugins](https://github.com/cursor/plugins/issues), unless it is specific to Muse.

## How the skills are made

`./generate <cursor/plugins checkout>` turns each `pstack/skills/<name>/` into `skills/<snake_name>/`.

1. It writes `skill.yaml` from the frontmatter and the first heading.

2. It applies the exact-text rewrites in `rewrites.md`, then turns skill references into links. A model name in a rewrite matches any model name, because Muse cannot pick one.

   `rewrites.lock` pins each upstream file that a rewrite applies to. When upstream changes one, the skill is held, because the Muse sentence may no longer agree with the sentences around it. `./generate <checkout> --accept` pins the new text after someone reads it.

3. It checks the result against `forbidden`. A skill that still names a Claude Code or Cursor feature, or one person's machine, is held. Its previous version stays, and a new skill is not shipped.

4. It writes `SKILLS.md`, the list of skills that the README links to, from each `skill.yaml`.

`config` lists the upstream skills and files that are left out, with the reason for each.

`./generate --check` is the contract every committed skill meets. CI runs it, the tests, and a fresh generation from the commit in `upstream` that must match `skills/` byte for byte.

## How updates arrive

Renovate watches the version in `pstack/plugin.json` on cursor/plugins main (`renovate.json`). For a new pstack release, it opens a pull request that changes the version in `upstream`. The `regenerate` workflow then regenerates `skills/` on that branch and pushes the result. When `check` passes, GitHub merges the pull request, and the `tag` workflow tags `pstack-<version>`. A held skill, a rewrite that matches nothing, or a failure is reported in an issue, and the pull request stays open.

- When upstream changed a pinned file, the issue prints the changed lines. If the Muse text still agrees with them, add the label `upstream-reviewed` to the pull request. The workflow pins the new text, and the pull request merges.
- Otherwise, fix the rules on `main`. Renovate then rebases the pull request, and the workflow regenerates again.

## Make a change

1. Change `rewrites.md` (with `rewrites.lock`), `config`, `forbidden`, `generate`, `link`, or a workflow.
2. Regenerate from the commit in `upstream`:

   ```sh
   commit=$(awk '$1 == "commit" {print $2}' upstream)
   .github/scripts/fetch-upstream /tmp/plugins "$commit"
   ./generate /tmp/plugins
   ```

3. Run both checks:

   ```sh
   python3 -m unittest discover -s tests
   ./generate --check
   ```

4. Commit the rules and the regenerated `skills/` together, and open a pull request.

For a change that Muse must act on, run the `verify-muse` skill in [.agents/skills/verify-muse](.agents/skills/verify-muse/SKILL.md). It drives the Muse Mac app and proves that Muse installs the commit, finds the skills with `muse.skill_search`, and plans with one. Quote its result lines in the pull request as text.

CodeRabbit does not review a pull request here by itself. Comment `@coderabbitai review` on the pull request to start one.

## Code of conduct

Everyone who takes part follows the [code of conduct](CODE_OF_CONDUCT.md).
