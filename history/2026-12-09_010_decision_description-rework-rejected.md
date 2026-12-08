# 2026-12-09 00:29 -- [Decision]

**What:** Tried to rework the skill description so Sonnet 5.5 loads the skill more often (entry 009). Eight candidates were screened against prompt sets held out from tuning. None generalized, so the description stays unchanged. The trigger suite now runs in a scaffolded app repo and has two held-out sets.
**Why:** Entry 009 found Sonnet firing on 16/27 should-fire requests against Opus 5.5's 22/27. It named two suspects: the description's wording, and the empty workspace the trigger cases ran in.
**Details:**
- **Suite changes** (`evals/trigger/`):
  - Every case runs in `repo/`, a small Node "shopfront" app with React, Redux, webpack, Jest, an Express API, an importer, a Dockerfile and an agent transcript.
  - `repo.sh` copies the app in and commits it. Each case has a `scaffold.sh` shim, because a scaffold path may not leave its case folder.
  - `max_turns` went from 2 to 4.
  - New held-out sets, each written before any tuning that used it:
    - `heldout`: 8 should-fire and 5 should-not-fire.
    - `heldout2`: 8 should-fire and 4 should-not-fire.
  - That makes 40 cases: 25 should fire and 15 should not.
- **Method:**
  - Each candidate ran from a temp copy of the plugin with its own SKILL.md. The live file was never edited, and candidates ran in parallel.
  - Candidates were screened on Sonnet with the `trigger` set, then checked on `heldout`.
  - After J (below) overfit, `heldout` joined the tuning pool. A fresh `heldout2` was written, and so far only the current description has been run on it.
- **Current description in the repo** (3 runs per prompt, with-skill arm only):

| Model | `trigger` should fire | `heldout` should fire | `heldout2` should fire | All should fire | Should not fire (stayed quiet) |
|---|---|---|---|---|---|
| Opus 5.5 | 22/27 | 21/24 | 20/24 | 63/75 (84%) | 45/45 |
| Sonnet 5.5 | 17/27 | 12/24 | 3/24 | 32/75 (43%) | 45/45 |

- **The empty folder was not the cause.** Sonnet went from 16/27 in an empty folder to 17/27 in the repo, and Opus stayed at 22/27.
- **Candidates on Sonnet** (should-fire counts; "5 runs" means 5 runs per prompt):

| Candidate | What changed | `trigger` | `heldout` |
|---|---|---|---|
| Current | (none) | 17/27; 27/45 at 5 runs | 12/24 |
| F | "Playbook…", "whenever", under 200 ms, "even over hours" | 17/27 | not run |
| G | "Load it even when the request is a question or names no number"; dropped "smaller" | 14/27 | not run |
| H | Six mode labels, each with a short gloss; no latency example | 19/27; 32/45 at 5 runs | not run |
| I | Mode labels plus a concrete example for each | 33/45 | not run |
| J | Prose, with concrete examples close to the tuning prompts' wording | 40/45 | 7/24 |
| J2 | J with "pursued for hours until met" | 38/45 | 8/24 |
| K | Light edit of the current text: "pursued for hours", "harnesses so the agent verifies its own work" | 15/27 | 11/24 |
| L | Generic reframing: "however long it takes", "tool or design questioned or replaced" | 18/27 | 11/24 |

  No candidate false-fired on any should-not-fire prompt it ran.
- **J, the best on tuning, overfit.** Its text:
  `Bold, measured engineering, not safe small patches. Use for a bold target like 10x faster, 80% smaller or under 500 ms, even over hours; cutting half the weak tests or dead code; hacking a scratch branch, shipping a clean PR; asking if a core library or design is the real problem; turning agent mistakes into evals; or seed data, local DB and harnesses to test end to end alone. Not for routine fixes, code review or tidying a diff.`
  - It fixed the tuning prompts whose wording it echoed: verify-setup 0/5 → 5/5, rethink 0/5 → 4/5, eval-mine 2/5 → 5/5.
  - It did not fix their held-out counterparts, which stayed at 0/3. It also lost the held-out purge prompt (3/3 → 0/3).
- **Sonnet's trigger decision swings with small wording changes.**
  - K, a light edit, lost the bundle prompt (5/5 → 0/3).
  - J2 changed only J's long-run clause and lost rethink (4/5 → 0/5).
  - At 3 runs per prompt, a gap of 2–3 out of 27 is noise.
- **One mostly consistent effect:** every candidate mentions hours, against 0/5 for the current text on the long-run tuning prompt. F, G, H, J2 and K fixed it fully, L and J partly (2/3, 2/5), and I not at all (0/5). It was not tried alone, and any edit risks the swings above.
- **Never fires:** rethink questions ("Is Redux the real problem?", "Should we drop webpack?", "What would this app look like without it?"). Both models were 0/3 on all three sets with the current description.
- **Cost:** $54.09 at list price. That covers two full baselines ($18.75), the Opus `heldout2` baseline ($4.91), and Sonnet screening and held-out checks ($30.43).
**Outcome:**
- **Description unchanged.** No candidate met the acceptance bar set before the rework: Sonnet recall up, held-out equal or better, no false fires.
- **The gap is mostly the model.** Opus fires on 84% of the should-fire prompts and Sonnet on 43%. On fresh phrasings (`heldout2`) Sonnet fires on 3/24.
- **README updated.** It now gives these rates and advises invoking the skill by name. The Evals section covers the scaffolded suite and the held-out protocol.
- **For any future description edit:**
  - Tune on `trigger` and `heldout`.
  - Check once on `heldout2` with both models before shipping.
  - Write a fresh held-out set once `heldout2` has been used for a decision.
