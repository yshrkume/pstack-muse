# pstack-muse

[pstack](https://github.com/cursor/plugins/tree/main/pstack), Lauren Tan's skills for rigorous agent work, generated for the Muse app.

Each skill is in Muse's own format: a snake_case folder with a `skill.yaml` beside a `SKILL.md` that has no frontmatter. The text names Muse's tools (`subagent.spawn`, `muse.exec`, `todo.write`, `cron.add`) instead of Claude Code's or Cursor's.

## Why a generated port

Muse reads a custom skill's name and description from `skill.yaml`. A skill folder without one is listed under its folder name, with a description that only repeats the name. So a pstack skill copied as is never shows `muse.skill_search` what it is for. Its text also names tools, agent types and models that Muse does not have, and the agent tries to translate them on every run.

This repository runs the translation once, at build time. `muse.skill_search` finds each skill by what its description says, and the skill text tells the agent exactly what to call.

## Install

Ask Muse to run this in a side chat:

```sh
git clone https://github.com/yshrkume/pstack-muse ~/.local/share/pstack-muse
~/.local/share/pstack-muse/link
```

`link` puts a symlink for each skill in `~/workspace/custom-skills/`, the folder Muse loads custom skills from. It leaves a folder of your own with the same name alone. Then ask for work as usual, or name a skill such as `poteto_mode`.

To stay current, ask Muse to add a daily `cron.add` job that runs:

```sh
git -C ~/.local/share/pstack-muse pull --ff-only && ~/.local/share/pstack-muse/link
```

Do not edit the linked skills. An update replaces them. Open an issue or a pull request here instead.

## Other vendors' models

`arena`, `swarm`, `interrogate` and `poteto_mode` use more than one model when they can. A `subagent.spawn` child always runs your own model, so the skills call any other vendor a seat: a command that runs another vendor's coding agent on your Muse computer. Name yours in `~/TOOLS.md`, for example:

```md
Run Codex as a second opinion with `codex exec --sandbox read-only "<brief>"`.
```

With no seat, the skills run your own model and say that every voice shares it. Routes to other machines and where you may open pull requests work the same way: the skills follow your `~/TOOLS.md` and `~/AGENTS.md`.

## What differs from upstream

- `setup-pstack`, `make-bot-ui` and `poteto-help` are left out. Each depends on a Cursor feature with no Muse counterpart. `config` gives the reasons.

- Some poteto-mode playbooks are left out for the same reason, such as the ones that run Cursor cloud agents.

- `poteto_mode/SKILL.md` is written by hand for Muse (`overrides/poteto-mode/SKILL.md`). Muse children take one message and nothing else, so the brief carries every rule.

## How it is made

`./generate <cursor/plugins checkout>` turns each `pstack/skills/<name>/` into `skills/<snake_name>/`.

1. It writes `skill.yaml` from the frontmatter and the first heading.

2. It replaces a file with `overrides/<name>/<path>` when `overrides/REVIEWED` holds the sha256 of the upstream file it was written against.

3. It applies the exact-text rewrites in `rewrites.md`, then turns skill references into links. A model name in a rewrite matches any model name, because Muse cannot pick one.

   `rewrites.lock` pins each upstream file that a rewrite applies to. When upstream changes one, the skill is held, because the Muse sentence may no longer agree with the sentences around it. `./generate <checkout> --accept` pins the new text after someone reads it.

4. It checks the result against `forbidden`. A skill that still names a Claude Code or Cursor feature, or one person's machine, is held: its previous version stays, and a new skill is not shipped.

`./generate --check` is the contract every committed skill meets. CI runs it, the tests, and a fresh generation from the commit in `upstream` that must match `skills/` byte for byte.

Renovate watches the version in `pstack/plugin.json` on cursor/plugins main (`renovate.json`). For a new pstack release, it opens a pull request that changes the version in `upstream`. The `regenerate` workflow then regenerates `skills/` on that branch and pushes the result. When `check` passes, GitHub merges the pull request, and the `tag` workflow tags `pstack-<version>`. A held skill, a rewrite that matches nothing, or a failure is reported in an issue, and the pull request stays open.

- When upstream changed a pinned file, the issue prints the changed lines. If the Muse text still agrees with them, add the label `upstream-reviewed` to the pull request. The workflow pins the new text, and the pull request merges.
- Otherwise, fix the rules on `main`. Renovate then rebases the pull request, and the workflow regenerates again.

## License

MIT, for both the pstack text and the generator. See [LICENSE](LICENSE) and [NOTICE](NOTICE). This project is not affiliated with Cursor, Lauren Tan or the makers of the Muse app.
