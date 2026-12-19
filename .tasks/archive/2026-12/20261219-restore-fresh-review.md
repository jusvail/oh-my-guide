---
id: 20261219-restore-fresh-review
status: completed
queue: current
depends_on: []
paths: [releases/claude/skills/guide/SKILL.md, releases/claude/skills/task/SKILL.md, releases/codex/skills/oh-my-guide/SKILL.md, releases/codex/skills/oh-my-guide/references/guide.md, releases/codex/skills/oh-my-guide/references/task.md, AGENTS.md, README.md]
created: 2026-12-19
updated: 2026-12-19
verified: 2026-12-19
---
# Goal

Bring back fresh review in both releases with a narrower trigger, so it keeps catching code defects without reviewing
every round of user-judged work.

## Acceptance

1. Guide plans a fresh review in `Validation` only for a code change that crosses boundaries, touches persistence or
   concurrency, or is large, and for any task when the user asks. A task whose acceptance is the user's own judgment
   (listening, look, feel) plans none unless the user asks.
2. The review runs at most once per task, at Finish. Later rounds do not rerun it unless they change code the review
   covered or the user asks.
3. Claude uses the built-in `code-review` skill (high, with the task's Goal and Acceptance) and Codex uses
   `codex review` as a separate process, as in `20261219-fresh-review`. The executor checks findings, fixes confirmed
   ones and records them in `Validation`.
4. `bash scripts/install.sh --check` passes, and AGENTS.md and README describe the review and the Codex exception.

## Design

Facts (Codex logs, 2026-12-19 01:36–04:45): 13 real fresh reviews ran in vectori-island.
- Code (playground/site, 4 reviews, each a different task): all 4 found real defects at P1/P2. Examples: the queue
  delivering while a child agent is running, Desktop turns being dropped, the mobile drawer staying open, browser
  history losing deep links.
- Music auditions (9 reviews, mostly rounds of the user-judged `solo-piano-liebestraum` task): 5 found nothing. One
  exited 143 with no output. The others were P2/P3, including one real wrong pitch (B-flat where it should be
  B-natural).
- Fixes recorded in vectori-island task archives: in `20261219-site-queue-steer`, the review flagged 5 concurrency and
  lifecycle issues, which the executor fixed. In `20261219-site-external-sessions` it flagged 5 issues (masked turns,
  leaking settings, hidden output, approval fallback), and all were addressed.
- All reviewers together used about 19% of uncached input and 3–4% of total input that morning
  (`20261219-usage-review`). Under the proposed trigger only the 4 code reviews would have run, about a third of that
  cost.

Plan: reapply the guide, task, Codex and docs hunks that 4ada12c removed. Add to Guide's trigger the
exclusion of user-judged tasks and the once-per-task rule, which removes the per-round reviews. Keep the reuse-instructions
part of 4ada12c. No new setting or command.

## Scope

The paths in the frontmatter. Do not change the global installs unless the user asks.

## Execution slices

- [x] Reapply the review rules with the narrowed trigger in both releases, update AGENTS.md and README, then run the
      checks.

## Current state

Done. Both releases plan and run fresh review again with the narrowed trigger and the once-per-task rule. AGENTS.md
and README describe it. Global installs are unchanged.

## Validation

- Acceptance 1: Claude `guide/SKILL.md` and Codex `references/guide.md` plan the review only for code changes that
  cross boundaries, touch persistence or concurrency, or are large, or on the user's request. Both exclude user-judged
  tasks unless the user asks (checked by reading the final diff and with grep).
- Acceptance 2: Claude Task Finish step 2 and the Codex `## Fresh review` section both say once per task, with a rerun
  only for a later round that changed reviewed code or on request. Claude's renumbered steps 3–6 and their callers were
  updated: Several tasks now cites step 4, and the rounds rule cites step 6.
- Acceptance 3: the Claude `code-review` arguments and the Codex `codex review` section, including the sandbox and
  escalation note, match `20261219-fresh-review`. The Codex `SKILL.md` names the exception.
- Acceptance 4: `bash scripts/install.sh --check` passed ("Package is valid: 10 Claude Code Skills and one Codex
  Skill"). `git diff --check` was clean. Isolated `--claude` and `--codex` installs under `.tmp/` matched the sources
  apart from manifests, and `.tmp/` was removed afterwards. No live review run, per the plan.

## Decisions

- 2026-12-19: User chose the narrowed trigger: only risky code changes or on request, skip user-judged
  tasks, at most once per task. The alternatives were restoring the old trigger and review only on request.
