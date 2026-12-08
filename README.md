# ambitious-iteration

An Agent Skill that pushes coding agents past safe, incremental patches toward bold, measured results, plus an installer that sets it up for Claude Code, Codex, OpenCode and Antigravity.

The ideas come from Theo Browne's video [Your prompts should feel delusional](https://www.youtube.com/watch?v=DkNUoPbqdQ4).

## The skill

[`skills/ambitious-iteration/SKILL.md`](skills/ambitious-iteration/SKILL.md) gives the agent four rules: measure the real complaint before editing, don't stop at a small win, run a reality check before radical changes, and keep experiments off the mergeable branch. It also defines six modes:

| Mode | Use it when |
|---|---|
| `verify-setup` | The agent can't yet check its own work without you |
| `goal` | There is a numeric target: faster, smaller, fewer |
| `purge` | A lot of low-signal tests or code should go |
| `explore-distill` | The best result needs a messy experiment before a clean PR |
| `rethink` | A foundational library, tool or design may be the real problem |
| `eval-mine` | A recurring agent failure should become a repeatable eval |

Agents can load the skill on their own when you describe a bold goal, but how often depends on the model. In the trigger evals, Claude Opus 5.5 loaded it for 84% of the requests that called for it and Claude Sonnet 5.5 for 43%. Neither model loaded it for open questions such as "should we drop this framework?". To be sure it runs, call it explicitly and name a mode in the request ("goal mode, cut the payload 80%"):

| Harness | Trigger |
|---|---|
| Claude Code | `/ambitious-iteration` |
| Codex | `$ambitious-iteration`, or pick it from `/skills` |
| OpenCode | `@ambitious-iteration` |
| Antigravity | `/ambitious-iteration` (in a running `agy` session, run `/skills reload` after installing) |

## Install

```bash
git clone https://github.com/centminmod/ambitious-iteration.git
cd ambitious-iteration
./install.sh
```

That is a global install for your user. For a single project, run the installer from inside that project's repo and commit what it adds:

```bash
cd ~/code/my-project
~/path/to/ambitious-iteration/install.sh --local
```

Re-run either command to update the skill. Other options: `--uninstall`, `--dry-run`, `--help`.

| | Global | `--local` |
|---|---|---|
| Skill copy | `~/.agents/skills/ambitious-iteration/` | `<repo root>/.agents/skills/ambitious-iteration/` |
| Codex, OpenCode | Read the copy natively | Read the copy natively |
| Claude Code | Link in `~/.claude/skills/` (or `$CLAUDE_CONFIG_DIR/skills/`), if Claude Code is found | Relative link `.claude/skills/ambitious-iteration` |
| Antigravity | The `agy` CLI reads the copy natively. A link in `~/.gemini/config/skills/` covers the App and IDE | Reads the copy natively |

Notes:

- The installer never replaces a real folder where it wants a link, or a different skill at the copy's location. It warns and leaves them alone.
- Install in one scope only. If both exist, Claude Code runs the global copy and Codex lists both.
- Keep `.agents/skills/ambitious-iteration` a real folder. The Antigravity CLI skips symlinked skill folders in a workspace (seen on `agy` 1.5.25), though it follows the link in `~/.gemini/config/skills/`.
- `--local` outside a Git repo installs into the current folder, and Codex and Antigravity then see it only when started in that folder.
- The installer needs a clone of this repo; it copies the skill from `skills/ambitious-iteration/`.

## Test

```bash
bash tests/test-install.sh
```

```bash
/bin/bash tests/test-install.sh
```

The tests run the installer against a throwaway home folder and Git repo. The second command checks bash 3.2, the version macOS ships. Discovery was also checked by hand with Claude Code 2.1.337, Codex 0.174.0 and `agy` 1.5.25. OpenCode 2.4.3 is covered by its docs and source but was not checked at runtime.

## Evals

`evals/` measures the skill with `claude plugin eval`, which runs each case in an isolated Claude Code session, with and without the skill. `.claude-plugin/plugin.json` exists only so the eval can load the skill from this repo; the installer ignores it.

| Case | What it checks |
|---|---|
| `evals/trigger/` | 40 one-line requests, each run in a small app repo (`evals/trigger/repo/`): 25 that should load the skill and 15 near misses that should not. Tune descriptions on tag `trigger`, then check them on the held-out tag `heldout2`. Tag `heldout` was used in tuning, so it no longer counts as held out |
| `evals/goal-report/` | Make a slow report at least 25x faster without changing what it outputs or rejects |
| `evals/goal-report-explicit/` | The same task with the skill named in the prompt (tag `explicit`), to measure the skill's text on models that would not load it on their own |
| `evals/purge-suite/` | Cut a 40-test suite in half without losing the tests that catch real bugs |

The eval's own graders score the agent's final message. Each behaviour case also has a `grade.py` that grades the finished workspace without trusting the agent's numbers: it re-runs the benchmark, compares output on held-out data, and plants bugs the remaining tests must catch. Grading runs code the agent wrote, so `grade_runs.py` runs each grader under macOS `sandbox-exec` with no network and writes only in a fresh folder of its own. On other systems it runs unconfined and warns you.

```bash
claude plugin eval . --tag trigger heldout heldout2 --scaffold --ablation none --model claude-opus-5-5 --no-publish
```

```bash
claude plugin eval . --tag behaviour --scaffold --keep-temp --allow-tools Bash Write Edit --model claude-sonnet-5-5 --runs 5 --no-publish --json evals/results/run.json
```

```bash
python3 evals/grade_runs.py evals/results/run.json
```

Each run bills real model usage, so add `--max-cost-usd`. `--scaffold` runs each case's `scaffold.sh` to set up its workspace; the eval skips scaffolds without it. Results go to `evals/results/`, which Git ignores. `--keep-temp` leaves each run's workspace in the system temp folder (the eval prints each path) so `grade_runs.py` can grade it; delete them afterwards. The eval starts its own sandbox, so if your agent runs shell commands in a sandbox, run these outside it.
