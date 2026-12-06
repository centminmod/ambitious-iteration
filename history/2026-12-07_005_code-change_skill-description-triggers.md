# 2026-12-07 01:38 -- [Code-change]

**What:** Rewrote the skill's `description` (469 → 449 chars) so agents trigger it on plain user wording, and not on neighbouring skills' requests.
**Why:** A review by `fable-5-agent` (Claude Fable 5.2, read-only) found gaps in the old description:
- One clear miss: `verify-setup` had no plain-language trigger.
- No absolute targets ("under 500 ms").
- Likely false triggers against `simplify` ("clean PR"), the consult skills ("reality check") and `loop` ("long autonomous loop").
- A 76-char list of mode names that carried no trigger meaning.
**Details:**
- Each mode now has user-facing wording:
  - `goal`: an aggressive target
  - `purge`: half the low-value tests or dead code
  - `explore-distill`: a throwaway experiment distilled into a clean PR
  - `rethink`: a core library or design rethought from first principles
  - `eval-mine`: agent failures turned into evals
  - `verify-setup`: test harnesses so the agent can verify its own work
- The description ends with "Not for routine fixes, code review or tidying a diff." Fable's draft said "cleanup". That was changed because purge mode is itself a cleanup of tests and dead code.
- Constraints kept:
  - At most about 450 chars, because this machine's 100+ skills share Claude Code's listing budget.
  - No ": " and no angle brackets.
  - Trigger text lives only in `description`, the one field all four harnesses read.
- Skipped Codex `metadata.short-description`. In some Codex listing styles it replaces the description, so Codex would see weaker trigger text than the other harnesses.
- Known trade-off: a non-performance numeric loop ("keep going until coverage is 90%") matches less strongly than before.
**Outcome:**
- Frontmatter parses as YAML, ShellCheck is clean, and all 36 install tests pass on bash 5.3 and 3.2.
- The global install was re-run. Codex, `agy` and Claude Code all show the new description.
- The trigger predictions were not measured. Fable's test set (9 should-fire and 6 near-miss prompts) is the starting point if a triggering eval is run later.
