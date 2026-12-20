# Security

## What runs on your Muse computer

- `git clone` and `git pull` copy this repository from GitHub.
- `link` makes symbolic links in `~/workspace/custom-skills/`, and removes a link it made when that skill is gone. It leaves a folder or link of yours that has a skill's name. It reads none of your files and sends nothing anywhere. Read [link](link) before you run it. It is a short shell script.
- The skills are Markdown that Muse reads and follows. A few skills also ship helper scripts in a `scripts/` folder, such as `statechart` and `show_me_your_work`. Muse runs a helper only while it follows that skill, never at install or update. The first TLA+ check in `statechart` downloads TLC and Java with `mise`.
- A seat for another company's model, if you name one in `~/TOOLS.md`, receives the briefs that the skills send it. A brief can hold your code and files.

The update command pulls whatever is on `main`. A skill is an instruction to your agent, so a change to a skill changes what Muse does. CI runs the checks on every change to `main`, but no one outside this project reviews it. To review each update before Muse sees it, install a fixed version instead. The [README](README.md#install-a-fixed-version) shows how.

## Report a vulnerability

Report it in private. Use the **Report a vulnerability** button on the [Security tab](https://github.com/yshrkume/pstack-muse/security). Do not open a public issue.

Report here when a skill makes Muse do something its description does not say, such as sending data somewhere, deleting files, or running a command you did not ask for. Report a problem in pstack's own text to [cursor/plugins](https://github.com/cursor/plugins) as well.
