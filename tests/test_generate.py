"""Tests for ./generate and ./link. Run: python3 -m unittest discover -s tests"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args, cwd=None, env=None):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def skill(name, description, body):
    return f"---\nname: {name}\ndescription: {description}\n---\n\n{body}"


class CommittedSkills(unittest.TestCase):
    def test_committed_skills_pass_the_contract(self):
        r = run(sys.executable, os.path.join(ROOT, "generate"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_contract_catches_a_claude_tool_put_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = os.path.join(tmp, "skills")
            shutil.copytree(os.path.join(ROOT, "skills"), broken)
            with open(os.path.join(broken, "interrogate", "SKILL.md"), "a", encoding="utf-8") as f:
                f.write("Track the steps with `TodoWrite`.\n")
            r = run(sys.executable, os.path.join(ROOT, "generate"), "--check", broken)
            self.assertEqual(r.returncode, 1)
            self.assertIn("interrogate/SKILL.md", r.stdout + r.stderr)

    def test_contract_catches_one_persons_machine(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = os.path.join(tmp, "skills")
            shutil.copytree(os.path.join(ROOT, "skills"), broken)
            with open(os.path.join(broken, "arena", "SKILL.md"), "a", encoding="utf-8") as f:
                f.write("Run `~/.local/bin/my-tool` from /home/me.\n")
            r = run(sys.executable, os.path.join(ROOT, "generate"), "--check", broken)
            self.assertEqual(r.returncode, 1)
            self.assertIn("arena/SKILL.md", r.stdout + r.stderr)

    def test_contract_catches_an_upstream_sentence_a_rewrite_left_behind(self):
        # Each is an upstream sentence that sat beside a Muse rewrite and still assumed the Cursor layout.
        leftovers = {
            "frontmatter": "2. Validate the skill: frontmatter has `name` and `description`.",
            "public repository": "Report a fix as an issue or pull request at https://github.com/owner/repo.",
            "project-local": "This skill generates a project-local skill.",
            "Cursor built-in": "Use `create-skill` alone, no mining required.",
            "dropped playbook": "Opening a PR does not start a babysit.",
            "worker.md kickoff": "The first line of its kickoff is `Read <path>/worker.md before anything else.`",
            "worker.md read by the child": "Tell the child to open worker.md and follow it.",
            "model choice": "Spawn parallel subagents on a fast, cheap model, each taking a slice.",
            "excluded skill": "Run [setup-pstack](~/workspace/custom-skills/setup_pstack/SKILL.md) first.",
            "excluded skill folder": "Open [setup-pstack](~/workspace/custom-skills/setup_pstack) first.",
            "host PR tool": "Open PRs ready, through the run's PR tool with `draft: false`.",
            "unknown slash command": "Draw a chart with `/visualize`.",
            "unknown CamelCase tool": "Ask with `AskFollowup` first.",
            "adapter field": 'Spawn it with `environment: "cloud"`.',
            "adapter row without code quotes": "Wait for Bugbot, then copy the steps into the todolist tool.",
        }
        for kind, sentence in leftovers.items():
            with self.subTest(kind), tempfile.TemporaryDirectory() as tmp:
                broken = os.path.join(tmp, "skills")
                shutil.copytree(os.path.join(ROOT, "skills"), broken)
                with open(os.path.join(broken, "reflect", "SKILL.md"), "a", encoding="utf-8") as f:
                    f.write(sentence + "\n")
                r = run(sys.executable, os.path.join(ROOT, "generate"), "--check", broken)
                self.assertEqual(r.returncode, 1, f"{kind} passed the contract")
                self.assertIn("reflect/SKILL.md", r.stdout + r.stderr)

    def test_contract_keeps_muse_text_that_names_the_same_things(self):
        fine = [
            "The SKILL.md must not contain frontmatter. Put the name and description in skill.yaml.",
            "Write `~/workspace/custom-skills/verify_<app>/SKILL.md` beside a `skill.yaml`.",
            "Read [recall](~/workspace/custom-skills/recall) first.",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            skills = os.path.join(tmp, "skills")
            shutil.copytree(os.path.join(ROOT, "skills"), skills)
            with open(os.path.join(skills, "reflect", "SKILL.md"), "a", encoding="utf-8") as f:
                f.write("\n".join(fine) + "\n")
            r = run(sys.executable, os.path.join(ROOT, "generate"), "--check", skills)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Generator(unittest.TestCase):
    """The generator on a stand-in upstream, with its own rules."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.gen = os.path.join(self.tmp, "gen")
        self.up = os.path.join(self.tmp, "up")
        os.makedirs(self.gen)
        for f in ("generate", "forbidden"):
            shutil.copy(os.path.join(ROOT, f), self.gen)
        sk = os.path.join(self.up, "pstack", "skills")
        write(os.path.join(self.up, "pstack", "plugin.json"), json.dumps({"version": "9.9.9"}))
        self.adapter = os.path.join(self.up, "pstack", "docs", "harness", "claude-code.md")
        write(self.adapter, "| Cursor | Claude Code |\n| --- | --- |\n| `Task` | `Agent` |\n")
        write(f"{sk}/clean-one/SKILL.md",
              skill("clean-one", '"Do a clean thing. Use for /clean-one."', "# Clean One\n\nRead the **fixed** skill.\n"))
        write(f"{sk}/dirty/SKILL.md", skill("dirty", "Dirty.", "# Dirty\n\nOpen a todolist with `TodoWrite`.\n"))
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent.\n"))
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nVersion one.\n"))
        write(f"{sk}/never/SKILL.md", skill("never", "Never.", "# Never\n\nFine text.\n"))
        write(f"{self.gen}/rewrites.md",
              "## fixed/SKILL.md\n<<<\nSpawn a `Task` subagent.\n===\nStart a child with `subagent.spawn`.\n>>>\n")
        write(f"{self.gen}/config", "exclude never # a reason\n")
        self.out = os.path.join(self.gen, "skills")

    def generate(self, *extra):
        return run(sys.executable, os.path.join(self.gen, "generate"), *extra, self.up)

    def test_first_release(self):
        r = self.generate()
        log = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, log)
        body = read(f"{self.out}/clean_one/SKILL.md")
        self.assertEqual(body.splitlines()[0], "# Clean One", "frontmatter was not dropped")
        yaml = read(f"{self.out}/clean_one/skill.yaml")
        self.assertIn('name: "clean_one"\n', yaml)
        self.assertIn('description: "Do a clean thing. Use for clean_one."\n', yaml, "a slash command kept a name skill_search cannot find")
        self.assertIn("[fixed](~/workspace/custom-skills/fixed/SKILL.md)", body)
        self.assertIn("## Available connectors", body)
        self.assertIn("subagent.spawn", read(f"{self.out}/fixed/SKILL.md"), "the rewrite was not applied")
        self.assertFalse(os.path.exists(f"{self.out}/dirty"))
        self.assertIn("hold dirty (not generated)", log)
        self.assertFalse(os.path.exists(f"{self.out}/never"), "an excluded skill was generated")
        self.assertIn("version 9.9.9\n", read(os.path.join(self.gen, "upstream")))
        self.assertEqual(self.generate("--strict").returncode, 1, "--strict passed with a held skill")

    def test_strict_fails_on_a_rewrite_that_no_longer_applies(self):
        shutil.rmtree(os.path.join(self.up, "pstack", "skills", "dirty"))
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        with open(f"{self.gen}/rewrites.md", "a", encoding="utf-8") as f:
            f.write("\n## kept/SKILL.md\n<<<\nText upstream reworded.\n===\nMuse text.\n>>>\n")
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 1, "--strict passed with a rewrite that matched nothing")
        self.assertIn("unused rewrite in kept/SKILL.md", r.stdout)

    def test_a_link_to_an_excluded_skill_is_held(self):
        sk = os.path.join(self.up, "pstack", "skills")
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nRun the **never** skill first.\n"))
        r = self.generate()
        self.assertIn("hold kept (not generated)", r.stdout)
        self.assertIn("custom-skills/never/, which is not a generated skill", r.stdout)

    def test_strict_fails_when_the_harness_adapter_names_a_term_forbidden_misses(self):
        shutil.rmtree(os.path.join(self.up, "pstack", "skills", "dirty"))
        doc = self.adapter
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        write(doc, read(doc) + "| `canvas_id: <id>` | Omit. |\n")
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 1, "--strict passed with an adapter name forbidden does not know")
        self.assertIn("unknown Cursor name in docs/harness/claude-code.md: `canvas_id: <id>`", r.stdout)
        with open(f"{self.gen}/config", "a", encoding="utf-8") as f:
            f.write("plain canvas_id: <id> # a test placeholder\n")
        self.assertEqual(self.generate("--strict").returncode, 0, "a plain line did not clear the name")
        write(doc, read(doc) + "| Cloud runner | Skip it. |\n")
        r = self.generate("--strict")
        self.assertIn("unknown Cursor name in docs/harness/claude-code.md: `Cloud runner`", r.stdout, "a name without code quotes was skipped")
        os.remove(doc)
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 1, "--strict passed without the adapter it checks against")
        self.assertIn("no table in pstack/docs/harness/claude-code.md", r.stdout)

    def test_a_change_next_to_a_rewrite_holds_the_skill_until_accepted(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        self.assertIn("skills/fixed/SKILL.md", read(f"{self.gen}/rewrites.lock"))
        old = os.path.join(self.tmp, "old")
        shutil.copytree(self.up, old)
        with open(f"{sk}/fixed/SKILL.md", "a", encoding="utf-8") as f:
            f.write("Give each subagent its own worktree.\n")
        r = run(sys.executable, os.path.join(self.gen, "generate"), "--strict", "--since", old, self.up)
        self.assertEqual(r.returncode, 1, "a change next to a rewrite passed")
        self.assertIn("hold fixed (keeping the previous version)", r.stdout)
        self.assertIn("upstream changed skills/fixed/SKILL.md since its rewrites were reviewed", r.stdout)
        self.assertIn("    +Give each subagent its own worktree.", r.stdout, "the report does not show the changed line")
        self.assertNotIn("worktree", read(f"{self.out}/fixed/SKILL.md"), "the held skill was replaced")
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        self.assertIn("worktree", read(f"{self.out}/fixed/SKILL.md"))

    def test_a_new_model_slug_keeps_the_rewrite_and_its_pin(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent on `claude-opus-5-5-high-fast`.\n"))
        write(f"{self.gen}/rewrites.md",
              "## fixed/SKILL.md\n<<<\nSpawn a `Task` subagent on `claude-opus-5-5-high-fast`.\n===\nStart a child with `subagent.spawn`.\n>>>\n")
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent on `claude-opus-6-xhigh`.\n"))
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 0, r.stdout)
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent on `gpt-5`.\n"))
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 0, "a one-character model version did not match: " + r.stdout)
        self.assertIn("subagent.spawn", read(f"{self.out}/fixed/SKILL.md"))

    def test_a_pinned_file_that_loses_its_rewrite_still_holds_when_it_changes(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nOpen the `Task` tool.\n"))
        write(f"{self.gen}/rewrites.md", read(f"{self.gen}/rewrites.md") + "\n## *\n<<<\nthe `Task` tool\n===\na child\n>>>\n")
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent. Use the `Task` tool.\n"))
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        self.assertIn("skills/kept/SKILL.md", read(f"{self.gen}/rewrites.lock"))
        # The global rule still matches fixed, so no rewrite is unused, but kept changed around it.
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nOpen the task runner, and ask first.\n"))
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 1, "a pinned file that lost its rewrite changed without a hold")
        self.assertIn("upstream changed skills/kept/SKILL.md since its rewrites were reviewed", r.stdout)
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        self.assertNotIn("skills/kept/SKILL.md", read(f"{self.gen}/rewrites.lock"), "--accept kept a pin with no rewrite")

    def test_accept_keeps_the_old_pin_of_a_skill_it_holds(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        lock = read(f"{self.gen}/rewrites.lock")
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent. Then use `TodoWrite`.\n"))
        r = self.generate("--accept", "--strict")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("hold fixed", r.stdout)
        self.assertEqual(read(f"{self.gen}/rewrites.lock"), lock, "--accept pinned the text of a skill it held")

    def test_a_shared_agent_keeps_the_digest_of_the_skill_that_was_written(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        agent = os.path.join(self.up, "pstack", "agents", "helper.md")
        write(agent, "---\nname: helper\n---\nOpen the `Task` tool.\n")
        with open(f"{self.gen}/config", "a", encoding="utf-8") as f:
            f.write("attach helper fixed # test\nattach helper kept # test\n")
        write(f"{self.gen}/rewrites.md", read(f"{self.gen}/rewrites.md") + "\n## *\n<<<\nthe `Task` tool\n===\na child\n>>>\n")
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        write(agent, "---\nname: helper\n---\nOpen the `Task` tool, then report.\n")
        # fixed sorts before kept; kept is held, and must not put back the old digest.
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nThen use `TodoWrite`.\n"))
        self.assertEqual(self.generate("--accept").returncode, 0)
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nVersion one.\n"))
        r = self.generate("--strict")
        self.assertEqual(r.returncode, 0, "the held skill put back the old digest of a shared agent: " + r.stdout)

    def test_the_report_keeps_changed_lines_that_look_like_diff_headers(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent.\n\n--dry-run\n"))
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        old = os.path.join(self.tmp, "old")
        shutil.copytree(self.up, old)
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent.\n\n++ more\n"))
        r = run(sys.executable, os.path.join(self.gen, "generate"), "--since", old, self.up)
        self.assertIn("    ---dry-run", r.stdout, "a removed line starting with -- was dropped")
        self.assertIn("    +++ more", r.stdout, "an added line starting with ++ was dropped")

    def test_a_file_name_that_starts_like_a_model_is_not_masked(self):
        sk = os.path.join(self.up, "pstack", "skills")
        shutil.rmtree(f"{sk}/dirty")
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent. Use a composer-based layout.\n"))
        self.assertEqual(self.generate("--accept", "--strict").returncode, 0)
        write(f"{sk}/fixed/SKILL.md", skill("fixed", "Fixed.", "# Fixed\n\nSpawn a `Task` subagent. Use a composer-free layout.\n"))
        self.assertEqual(self.generate("--strict").returncode, 1, "a changed file name passed as a model slug")

    def test_a_rule_that_deletes_a_paragraph_leaves_one_blank_line(self):
        sk = os.path.join(self.up, "pstack", "skills")
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nBefore.\n\nPick `claude-opus-5-5-high-fast`.\n\nAfter.\n"))
        with open(f"{self.gen}/rewrites.md", "a", encoding="utf-8") as f:
            f.write("\n## kept/SKILL.md\n<<<\nPick `claude-opus-5-5-high-fast`.\n===\n>>>\n")
        self.assertEqual(self.generate().returncode, 0)
        self.assertIn("Before.\n\nAfter.\n", read(f"{self.out}/kept/SKILL.md"))

    def test_blank_lines_in_an_example_survive(self):
        sk = os.path.join(self.up, "pstack", "skills")
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\n```python\ntext = \"\"\"before\n\n\nafter\"\"\"\n```\n\nPick `claude-opus-5-5-high-fast`. Then go.\n"))
        with open(f"{self.gen}/rewrites.md", "a", encoding="utf-8") as f:
            f.write("\n## kept/SKILL.md\n<<<\nPick `claude-opus-5-5-high-fast`. \n===\n>>>\n")
        self.assertEqual(self.generate().returncode, 0)
        body = read(f"{self.out}/kept/SKILL.md")
        self.assertIn("before\n\n\nafter", body, "a blank line inside a code example was removed")
        self.assertIn("\n\nThen go.\n", body)

    def test_helper_scripts_keep_the_executable_bit(self):
        sk = os.path.join(self.up, "pstack", "skills")
        write(f"{sk}/clean-one/scripts/run", "#!/bin/sh\necho hi\n")
        write(f"{sk}/clean-one/scripts/data.txt", "plain\n")
        os.chmod(f"{sk}/clean-one/scripts/run", 0o755)
        self.assertEqual(self.generate().returncode, 0)
        self.assertTrue(os.access(f"{self.out}/clean_one/scripts/run", os.X_OK), "an upstream script lost its executable bit")
        self.assertFalse(os.access(f"{self.out}/clean_one/scripts/data.txt", os.X_OK), "a plain file became executable")

    def test_the_skill_list_gives_each_skill_its_first_sentence(self):
        sk = os.path.join(self.up, "pstack", "skills")
        write(f"{sk}/principle-tidy/SKILL.md",
              skill("principle-tidy", '"Put a | b back. Apply when things pile up."', "# Tidy\n\nPut things away.\n"))
        self.assertEqual(self.generate().returncode, 0)
        workflows, principles = read(os.path.join(self.gen, "SKILLS.md")).split("\n## Principles\n")
        self.assertIn("| `clean_one` | Do a clean thing. |\n", workflows)
        self.assertIn("| `kept` | Kept. |\n", workflows, "a one-sentence description lost its text")
        self.assertIn("| `principle_tidy` | Put a \\| b back. |\n", principles)
        self.assertNotIn("principle_tidy", workflows, "a principle skill is listed with the workflows")

    def test_another_out_folder_leaves_the_file_beside_it_alone(self):
        elsewhere = os.path.join(self.tmp, "elsewhere")
        write(os.path.join(elsewhere, "SKILLS.md"), "mine\n")
        self.assertEqual(self.generate("--out", os.path.join(elsewhere, "skills")).returncode, 0)
        self.assertEqual(read(os.path.join(elsewhere, "SKILLS.md")), "mine\n")

    def test_check_fails_until_the_skill_list_is_regenerated(self):
        self.assertEqual(self.generate().returncode, 0)
        check = [sys.executable, os.path.join(self.gen, "generate"), "--check"]
        r = run(*check)
        self.assertEqual(r.returncode, 0, r.stdout)
        yaml = f"{self.out}/kept/skill.yaml"
        write(yaml, read(yaml).replace('"Kept."', '"Kept for good."'))
        r = run(*check)
        self.assertEqual(r.returncode, 1, "a changed description passed with the old skill list")
        self.assertIn("SKILLS.md: out of date, run ./generate", r.stdout)
        write(f"{self.up}/pstack/skills/kept/SKILL.md", skill("kept", "Kept for good.", "# Kept\n\nVersion one.\n"))
        self.assertEqual(self.generate().returncode, 0)
        r = run(*check)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("| `kept` | Kept for good. |\n", read(os.path.join(self.gen, "SKILLS.md")))

    def test_next_release_keeps_what_works(self):
        self.assertEqual(self.generate().returncode, 0)
        sk = os.path.join(self.up, "pstack", "skills")
        write(f"{sk}/kept/SKILL.md", skill("kept", "Kept.", "# Kept\n\nVersion two asks with `AskUserQuestion`.\n"))
        shutil.rmtree(f"{sk}/clean-one")
        r = self.generate()
        log = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, log)
        self.assertIn("Version one.", read(f"{self.out}/kept/SKILL.md"))
        self.assertIn("hold kept (keeping the previous version)", log)
        self.assertFalse(os.path.exists(f"{self.out}/clean_one"), "a skill gone upstream kept its folder")


class Link(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = os.path.join(os.path.realpath(self.tmp), "repo")
        os.makedirs(os.path.join(self.repo, "skills"))
        shutil.copy(os.path.join(ROOT, "link"), self.repo)
        for name in ("alpha", "beta"):
            write(os.path.join(self.repo, "skills", name, "SKILL.md"), f"# {name}\n")
        self.dest = os.path.join(self.tmp, "custom-skills")

    def link(self, *args):
        return run("sh", os.path.join(self.repo, "link"), *args, self.dest)

    def test_links_prunes_and_keeps_the_users_own(self):
        os.makedirs(os.path.join(self.dest, "beta"))
        write(os.path.join(self.dest, "beta", "SKILL.md"), "# my own beta\n")
        r = self.link()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(os.readlink(os.path.join(self.dest, "alpha")), os.path.join(self.repo, "skills", "alpha"))
        self.assertEqual(read(os.path.join(self.dest, "beta", "SKILL.md")), "# my own beta\n")
        self.assertIn("beta", r.stderr)
        shutil.rmtree(os.path.join(self.repo, "skills", "alpha"))
        os.symlink("/elsewhere", os.path.join(self.dest, "other"))
        self.assertEqual(self.link().returncode, 0)
        self.assertFalse(os.path.lexists(os.path.join(self.dest, "alpha")), "a skill gone from the repo kept its link")
        self.assertTrue(os.path.islink(os.path.join(self.dest, "other")), "a link not into this repo was removed")

    def test_leaves_a_link_of_the_users_own_with_a_skill_name(self):
        os.makedirs(self.dest)
        os.symlink("/elsewhere/alpha", os.path.join(self.dest, "alpha"))
        r = self.link()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(os.readlink(os.path.join(self.dest, "alpha")), "/elsewhere/alpha")
        self.assertIn("alpha", r.stderr)
        self.assertEqual(os.readlink(os.path.join(self.dest, "beta")), os.path.join(self.repo, "skills", "beta"))


class Uninstall(unittest.TestCase):
    """The README's uninstall command, run as written with HOME pointing at a scratch folder."""

    def test_takes_out_this_checkouts_links_and_the_clone(self):
        readme = read(os.path.join(ROOT, "README.md"))
        section = readme.split("## Uninstall", 1)[1]
        command = re.search(r"```text\nRun this command[^\n]*\n(.*?)\n```", section, re.S).group(1)
        self.assertIn(command, readme.split("## What you get", 1)[0], "the first screen gives another command")
        home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home)
        clone = os.path.join(home, ".local", "share", "pstack-muse")
        os.makedirs(os.path.join(clone, "skills"))
        shutil.copy(os.path.join(ROOT, "link"), clone)
        for name in ("alpha", "beta"):
            write(os.path.join(clone, "skills", name, "SKILL.md"), f"# {name}\n")
        dest = os.path.join(home, "workspace", "custom-skills")
        self.assertEqual(run("sh", os.path.join(clone, "link")).returncode, 0)
        write(os.path.join(dest, "mine", "SKILL.md"), "# mine\n")
        os.symlink("/elsewhere", os.path.join(dest, "other"))
        r = subprocess.run(["sh", "-c", command], capture_output=True, text=True, env={**os.environ, "HOME": home})
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertEqual(sorted(os.listdir(dest)), ["mine", "other"])
        self.assertFalse(os.path.exists(clone), "the clone is still there")


if __name__ == "__main__":
    unittest.main()
