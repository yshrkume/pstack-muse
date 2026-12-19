## Why

<!-- What went wrong in Muse, or what this makes possible. Link the issue. -->

## What changed

<!-- Which rule changed: rewrites.md (with rewrites.lock), config, forbidden, generate, link, or a workflow. -->

## Checklist

- [ ] I changed the rules, not `skills/`. `./generate` writes `skills/`, and CI fails on a hand edit.
- [ ] I regenerated from the commit in `upstream` and committed `skills/` and `SKILLS.md` with the rules (CONTRIBUTING.md, Make a change).
- [ ] `python3 -m unittest discover -s tests` passes.
- [ ] `./generate --check` passes.

## Verification

<!-- The generate output for the skills this touches. For a change Muse must act on, the verify-muse skill's result (.agents/skills/verify-muse). Quote result lines as text, never a screenshot of the Muse window. -->
