---
id: 20261219-agentic-practice-review
status: completed
queue: current
depends_on: []
paths: []
created: 2026-12-19
updated: 2026-12-19
verified: 2026-12-19
---
# Goal

Decide which ideas from current agentic-coding practice oh-my-guide adopts to cut ceremony and tokens and raise result
quality. User request (2026-12-19): an open review of whether the package fits how Claude Code and Codex work, how
skilled users work with agents, and ideas to borrow. Once the user picks directions, each one becomes its own task.

## Acceptance

- The user has picked which proposals to pursue, deferred, or rejected; each picked one gets its own task.

## Design

### Verified facts (2026-12-19)

- Usage (local `.tasks/` and transcripts): ErrantAnt 419 tasks, vectori-island 826, vectori-vps 524. Slash commands in
  transcripts: `/task` 277 + 278 + 82, `/quick` 40 + 24 + 4, `/handoff` 2, `/reduce` 3. Roughly 9 tasks per quick.
- vectori-island archived 480 tasks in 2026-11 and 225 in 2026-12 up to the 19th. Its smallest December tasks are
  single steps of an audio audition loop, one task each (e.g. `20261216-b13-hq-mac` "Copy the B13 comparison and both
  WAVs to mac_dev", `20261217-harbor-chip-quiet`, `-chip-only`, `-chip-null`, `-chip-full-levels`).
- Task size (median/p90 bytes): vectori-island 5.9k/13k (Nov) -> 3.9k/10.8k (Dec); ErrantAnt about 6.5k/12-16k;
  vectori-vps 11.4k/31k (Sep-Oct). Outliers before `doctor`: `20261005-campaign-command-language` 136k with Current
  state 37k and Execution slices 29k.
- Global `effortLevel: xhigh`. `20261015-faster-execution` measured GUI driving at 31% of item time (~49 screenshots
  per item) and model time at ~45%.
- External (web, 2026-12-19): OpenAI's harness-engineering post (2026-02-11) keeps AGENTS.md as a ~100-line map,
  checks execution plans with progress and decision logs into the repo, and gives small changes only ephemeral plans.
  Amp retired compaction in favour of handoff. Every's compound-engineering loop writes learnings back after each
  task. Anthropic's Claude Code guidance stresses verification loops and fresh-context review.

### Interpretation (agent)

Matches the field: repo-resident task files with decisions, handoff over compaction, design/execution split with
user-owned choices, deterministic bookkeeping in `tasks.py`, transcript-measured tuning.
Gaps: ceremony does not scale down (iteration steps become tasks); review is same-context self-review; no
compounding of lessons into instructions; verification is re-performed by hand each task instead of built once; long-
lived context has four homes (`docs/instructions/`, `CLAUDE.md`/`AGENTS.md`, `.tasks/context.md`, Claude auto memory).

### Proposals (agent, not decided)

1. Fresh-context review before archive: a reviewer subagent reads the task file and diff and tries to disprove each
   acceptance condition; size-gated or opt-in. Conflicts with AGENTS.md's "no routine acceptance gate", so the user
   decides whether it is a gate or an offer.
2. Verification harness: when a task's Validation repeats a manual flow earlier tasks walked, Guide raises building a
   project probe (state dump, headless scenario, scripted check) as a user-owned choice; Validation entries become
   rerunnable commands where possible.
3. Scale ceremony to the change: iterations of one objective (auditions, tuning rounds) stay rounds in one task; an
   objective with no user-owned choice and one slice is offered as a one-step "do it now"; independent questions go
   together in one AskUserQuestion (up to 4), dependent ones stay sequential.
4. Lesson capture: at archive, when the user corrected the work or an approach failed, propose at most one line for
   `docs/instructions/` for the user to accept; settle one home for long-lived context.
5. Effort: a single `/task` runs its work at `high` as multi-id already does; broad design searches go to an Explore
   subagent so the design context stays small.
6. Bigger bet: independent ready tasks (disjoint `paths:`) dispatched to cloud sessions, one branch each, to get
   parallelism the 8 GB VM cannot give.

## Scope

Design only. Each adopted proposal becomes its own task touching `releases/`, `templates/task.md`, `scripts/`, README,
and AGENTS.md as needed.

## Execution slices

- [x] User picks proposals; open one task per pick.

## Current state

Done: proposals 1-5 picked and opened as `20261219-lighter-ceremony`, `-fresh-review`, `-reusable-checks`,
`-lesson-capture`, `-task-effort`. Proposal 6 deferred. Nothing open here.

## Validation

- Each spun-off task carries its own Validation plan; this task closes when they exist or the user rejects the rest.

## Decisions

- 2026-12-19: User picked proposals 1-5 and deferred 6, on the condition that no improvement breaks Codex; each pick
  is its own task.
