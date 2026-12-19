---
id: 20261219-usage-review
status: completed
queue: current
depends_on: []
paths: []
created: 2026-12-19
updated: 2026-12-19
verified: 2026-12-19
---
# Goal

Independently check the Claude and Codex usage jump on 2026-12-18/19, decide whether the oh-my-guide update caused it,
and propose Skill changes that would cut cost.

## Acceptance

Report per-runtime usage against earlier days with the install times, separate Skill-caused volume from workload, and
recommend changes backed by the numbers. Separate from the earlier `20261219-usage-attribution`.

## Design

Read-only analysis of local logs (Codex `~/.codex/sessions`, Claude `~/.claude/projects`), America/New_York time.
Codex: per-call `last_token_usage`, skipping repeated counters, plus weekly-quota `used_percent` snapshots. Claude: usage
deduplicated by (message id, request id). Global installs were found in the transcripts: 12-17 01:56 (handoff guard),
12-19 01:52 (lighter ceremony, fresh review, copyable handoff) and 12-19 ~05:02 (fresh review and guard removed).

## Scope

Diagnosis only. No package, install or config changes. Scratch scripts were kept under `.tmp/` and removed afterwards.

## Execution slices

- [x] Aggregate both runtimes by day, hour, session and turn; match against install times.

## Current state

Done. Most of the increase came from workload, not from the Skills. The only measured Skill-caused cost was fresh
review, which was already removed. The user chose to close with no package change.

## Validation

Facts (logs, 2026-12-19 through 05:13):
- Codex quota per token was unchanged: about 5.3, 7.0 and 5.4 percentage points of weekly quota per 100M input tokens
  on 12-15, 12-17 and 12-19. Average context per call: 179k, 128k and 134k. The 12-19 jump (66→78% in 5 h, 3–4%/h versus 1–2%/h before)
  came from call volume: about 450–550 calls an hour against 150–250.
- The Codex volume had several sources. Claude hit its 5-hour limit around 01:10, so Codex took over that work ("claude
  run out of the 5h usage, so you take over"). Two vectori-island sessions often ran in parallel. Seven handoffs created
  new sessions, and most ran to 200–243k of the 258k window. Calls per turn were 22.5, against 13–16 before, and the
  turns were mostly `task` executions with about 100 calls each.
- Fresh review (Skill-caused) ran 20 reviewer subagents with about 170 calls. They took about 19% of uncached input but
  only about 3–4% of total input. It was removed in 4ada12c and reinstalled away around 05:02.
- Codex Skill reads were about 6 per session on every day, so they did not change. The Codex Skill text grew about
  15–20% between 12-17 and 12-19 (references are now 36 KB in total, about 9k tokens when fully read).
- Claude's 12-18 total was 2290 calls against about 700 on 12-17, with 70 user prompts against about 12. Calls per prompt fell from 58 to 29, and
  context per call was unchanged. The 12-19 5-hour limit was reached before the 01:52 install, while three projects ran
  at once (ErrantAnt, vectori-island, and oh-my-guide development with subagents). On 12-18 the installed package was
  the 12-17 one, whose guard added only a status line and a PreCompact hook, so it injected no tokens.
- Claude used only Opus from 12-17 on; earlier days were mostly Fable. Pricing was not checked, so this was not counted.

Interpretation: the Skill update explains a small share (reviewers, plus somewhat larger text). Most of the jump came from
more concurrent sessions, Codex taking over Claude's work, and long sessions near the context window.

## Decisions

- 2026-12-19: User chose to close with no change: no revert of lighter-ceremony or copyable-handoff, no reference
  trimming and no early-handoff advice, because the logs show no per-call or per-session overhead from them.
