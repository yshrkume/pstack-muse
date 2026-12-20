# pstack-muse

[![check](https://github.com/yshrkume/pstack-muse/actions/workflows/check.yml/badge.svg)](https://github.com/yshrkume/pstack-muse/actions/workflows/check.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack) skills, rebuilt for Meta's Muse app. They make Muse plan before it builds, and prove that a change works before it reports back.

Every step on this page is a message that you paste into a new side chat in Muse.

- **Install.** Send the message in [Install](#install). Muse copies this repository and links each skill into its custom skills folder.
- **Remove.** If you added the daily update job, remove it first, as [Uninstall](#uninstall) shows. Then send `Run this command: find ~/workspace/custom-skills -maxdepth 1 -lname '*/.local/share/pstack-muse/skills/*' -delete && rm -rf ~/.local/share/pstack-muse`. Your own skills stay.
- **Safety.** Install runs `git` and [`link`](link), a short shell script that only makes and removes its own links, and leaves anything of yours with a skill's name. The skills are instructions that Muse follows. [Is it safe?](#is-it-safe) says what they can make Muse do.

## What you get

Name a skill in your request, or describe the job and let Muse pick a skill. Start with these:

| Skill | What it does |
| --- | --- |
| `poteto_mode` | Runs a whole task in pstack's style and calls the other skills as needed. Start here. |
| `arena` | Runs several attempts at one task in parallel and merges the best parts. |
| `interrogate` | Tries to break a design or a change, and keeps only the problems a run proves. |
| `how` | Explains how a piece of code works before you change it. |
| `unslop` | Removes the patterns that make text read as written by an AI. |

[SKILLS.md](SKILLS.md) lists every skill, one line each. It is rebuilt for each pstack release, so it matches the latest version.

## Install

Send:

```text
Run these two commands and show me their output:
git clone https://github.com/yshrkume/pstack-muse ~/.local/share/pstack-muse
~/.local/share/pstack-muse/link
```

`link` puts a link to each skill in `~/workspace/custom-skills/`, the folder that Muse reads custom skills from. If you already have a skill folder with the same name, `link` leaves it alone and prints a warning. A second run of `link` changes nothing.

### Check that it worked

Wait about a minute. Muse finds new skills without a restart. Then send:

```text
Use muse.skill_search to find a skill that helps me start several attempts at the same task in parallel, pick the best one, and merge in the strongest parts of the others. List the name and description of each result.
```

The results include `arena`. If `arena` is missing, ask Muse to list `~/workspace/custom-skills/`. After a good install, that folder holds one link for each skill in [SKILLS.md](SKILLS.md).

## Try it

These are example requests. Change them to fit your work.

- `Use poteto_mode to fix the failing test in my repo.`
- `arena this: write three versions of the landing page copy.`
- `interrogate this plan before I start on it.`
- `unslop this email before I send it.`

## Update

Send:

```text
Run this command and show me its output:
git -C ~/.local/share/pstack-muse pull --ff-only && ~/.local/share/pstack-muse/link
```

To update every day, send this once. The daily job is optional.

```text
Use cron.add to run this command every day:
git -C ~/.local/share/pstack-muse pull --ff-only && ~/.local/share/pstack-muse/link
```

The daily job takes whatever is on `main` of this repository. CI checks every change, but no one outside this project reviews it. To read each change before Muse follows it, [install a fixed version](#install-a-fixed-version) instead.

Do not edit the linked skills. An update can stop with an error on an edited skill, or replace your edit. To change a skill, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Uninstall

If you added the daily update job, remove it first, so that it does not link the skills again. Send:

```text
Remove the daily cron job that runs git -C ~/.local/share/pstack-muse pull.
```

Then send:

```text
Run this command and show me its output:
find ~/workspace/custom-skills -maxdepth 1 -lname '*/.local/share/pstack-muse/skills/*' -delete && rm -rf ~/.local/share/pstack-muse
```

The command works for every version, a fixed one included. It deletes only the links in `~/workspace/custom-skills/` that point into `~/.local/share/pstack-muse`, then deletes that folder. Your own skills stay.

## Is it safe?

- Install and update run `git` and `link`. `git` copies this repository from GitHub. `link` makes and removes its own links in `~/workspace/custom-skills/`, and it reads none of your files. Uninstall runs `find` and `rm` on those links and on the copy of this repository.
- The skills are text that Muse follows. `statechart` and `show_me_your_work` also include helper scripts. Muse runs a helper only while it follows the skill that ships it, never at install or update. The first TLA+ check in `statechart` downloads TLC and Java with `mise`.
- Some skills tell Muse to open pull requests. Write in `~/AGENTS.md` where Muse may open them.
- A skill is an instruction to Muse, so a new version of a skill changes what Muse does. [SECURITY.md](SECURITY.md) has the details and says how to report a problem in private.

## Install a fixed version

This repository tags each pstack release as `pstack-<version>`, such as `pstack-0.15.51`. The [tags page](https://github.com/yshrkume/pstack-muse/tags) lists them. A fixed version stays the same until you move it to another tag, so do not add the daily update job to it.

To install one, send this message with the tag you want in place of `pstack-0.15.51`:

```text
Run these two commands and show me their output:
git clone --branch pstack-0.15.51 https://github.com/yshrkume/pstack-muse ~/.local/share/pstack-muse
~/.local/share/pstack-muse/link
```

To see what changed between two tags, open `https://github.com/yshrkume/pstack-muse/compare/<old tag>...<new tag>`. To move to a newer tag, send this message with that tag in place of `<tag>`:

```text
Run this command and show me its output:
git -C ~/.local/share/pstack-muse fetch --tags && git -C ~/.local/share/pstack-muse checkout <tag> && ~/.local/share/pstack-muse/link
```

## Other vendors' models

`arena`, `swarm`, `interrogate`, and `poteto_mode` use more than one model when they can. A subagent that Muse starts with `subagent.spawn` always runs your own model. To add a model from another company, name a seat in `~/TOOLS.md`. A seat is a command that runs that company's coding agent on your Muse computer. The skills send it a brief, and the brief can hold your code and files, so the company that runs the agent receives them. If Codex is installed there, for example, send:

```text
Add this line to ~/TOOLS.md:
Run Codex as a second opinion with `codex exec --sandbox read-only "<brief>"`.
```

With no seat, the skills run your own model and say that every voice shares it.

## How it differs from upstream

The skill text names Muse's tools, such as `subagent.spawn` and `cron.add`, where pstack names the tools of Claude Code or Cursor. It also makes three other changes:

- `setup-pstack`, `make-bot-ui`, and `poteto-help` are left out. Each one needs a Cursor feature that Muse does not have. [config](config) gives the reasons.
- Some `poteto_mode` playbooks are left out for the same reason, such as the ones that run Cursor cloud agents.
- In `poteto_mode`, a subagent receives one message and nothing else, so the parent writes the whole brief into that message.

## Why skill.yaml and not frontmatter

A skill that you paste into a chat is often one `SKILL.md` with YAML frontmatter. Here, each skill is a snake_case folder with a `skill.yaml` beside a `SKILL.md` without frontmatter. `skill.yaml` holds the name, title, description, and category. The skills link to each other, so they work as a set of folders, not as text pasted one at a time.

Meta's help page [How Muse works with skills](https://www.meta.com/help/superintelligence/2797651547267109/) covers only Meta's built-in skills and says nothing about custom skills. This layout follows Muse's own template for a custom skill, which is on the Muse computer at `/opt/muse/skills/custom-connector-setup/templates/skill/`. The [verify-muse](.agents/skills/verify-muse/SKILL.md) skill tested it in the Muse Mac app on 2026-12-18 and 2026-12-20:

- Muse loads custom skills from `~/workspace/custom-skills/`. It finds a new skill folder within about a minute, with no restart.
- `muse.skill_search` reads each description from `skill.yaml`. It returned the right skill for 3 of 3 test requests.
- A folder with frontmatter and no `skill.yaml` is indexed without its description. `muse.skill_search` listed such a folder with its first heading as the description, and a search in the words of its frontmatter description did not find it.

Meta does not document any of this, so a Muse update can change it.

## Contributing

To report a problem, or to change how the skills are made, read [CONTRIBUTING.md](CONTRIBUTING.md).

## License and trademark

The pstack text, copyright 2026 Lauren Tan, and the generator are both under the MIT License. [LICENSE](LICENSE) and [NOTICE](NOTICE) have the details. This project is not affiliated with or endorsed by Meta, Cursor, or Lauren Tan. "Muse" is a trademark of Meta Platforms, Inc.
