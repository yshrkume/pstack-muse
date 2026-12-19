# pstack-muse

[README.md](README.md) explains what this repository makes and how to install it. [CONTRIBUTING.md](CONTRIBUTING.md) explains how `generate` makes it.

## Checks

Run both checks before you push. CI runs them too.

```sh
python3 -m unittest discover -s tests
./generate --check
```

## Skills for this repository

`.agents/skills/` holds the skills that work on this repository, such as `verify-muse`. Codex reads them there. Claude Code reads `.claude/skills/`, which holds a symlink to each one. To add a skill, put its folder in `.agents/skills/` and link it from `.claude/skills/`:

```sh
ln -s ../../.agents/skills/<name> .claude/skills/<name>
```

## Pull requests

CodeRabbit does not start a review on a pull request here by itself. Comment `@coderabbitai review` on the pull request to start one.
