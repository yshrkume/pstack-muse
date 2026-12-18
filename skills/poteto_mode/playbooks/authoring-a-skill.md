### Authoring or modifying a skill

**You own the skill's voice.**

1. Write the skill from `/opt/muse/skills/custom-connector-setup/templates/skill/`, with `skill.yaml` beside a `SKILL.md` that has no frontmatter. Search with `muse.skill_search` first.
2. Validate the skill: `skill.yaml` has `name` and `description`, `SKILL.md` has no frontmatter, referenced files exist, cross-skill links resolve.
3. Test cases if structural. Skip if subjective.
4. Run **Opening a PR**.

When in doubt, delete. Keep only prose that changes a decision. Tell it to do the thing and skip the reason. Explain only when the rule is confusing without one. Match tone to scope. Point at structural sources (types, READMEs, config) per the [principle-encode-lessons-in-structure](~/workspace/custom-skills/principle_encode_lessons_in_structure/SKILL.md) skill. Delegate to other skills by path. Don't restate. A workflow you keep hitting but isn't captured → propose a new skill.

**Reply:** summary of the skill, key design decisions, validation notes.
