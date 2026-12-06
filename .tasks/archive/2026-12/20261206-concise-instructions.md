---
id: 20261206-concise-instructions
status: completed
queue: current
depends_on: [20261206-fold-autopilot-into-task]
paths: [releases/**, templates/task.md, README.md, AGENTS.md]
created: 2026-12-06
updated: 2026-12-06
---
# Goal

The package's instruction text says each rule once, as briefly as a current Opus model needs to follow it, so less of
every session's context goes to restated or explained rules. User request (2026-12-06): an overall update and cleanup,
revising repetitive descriptions and expressing the same ideas more concisely.

## Acceptance

- No rule, decision, or authority boundary changes meaning; only wording, placement, and duplication change. Rules
  traceable to an observed failure stay, shortened to their reason in a clause.
- Each rule has one home per release; other files refer to it instead of restating it.
- Measured word counts drop, reported per file before and after.

## Design

Facts (2026-12-06, word counts at `81f0b7e`): default-guide.md 676 (loaded in every session of every project),
guide 1544 (most objectives), task 602, autopilot 1579 (deleted by `20261206-fold-autopilot-into-task`), Codex
core/guide/task 1187/1535/1853, README 2456, AGENTS.md 487; package total ~14.3k.

Observed repetition:
- The user-owned list (product behavior, architecture, scope, compatibility, user-visible tradeoffs) in default-guide,
  Guide and README; commit/push authority in default-guide and Task (and Codex core and task).
- README re-describes runtime behavior the skills define (autopilot internals, effort, permission mode), so it drifts.
- Guide states "rewrite superseded text in place" twice; "Keep the task current" mixes tasks.py usage, records rules
  and status vocabulary.
- Text explaining reasons at length where a clause suffices (default-guide's evidence and GUI bullets, ~90 words each).

Design (bar decided, see Decisions):
- Priority by load frequency: default-guide, then Guide and Task, then Codex references, then README and AGENTS.md.
- Keep reasons that change behavior (AGENTS.md: Claude text states rules with their reasons) but at one clause.
- Cut restatements and descriptions of Claude Code's built-in behavior; keep every rule traceable to an observed
  failure in history (check `git log -S` when unsure where a rule came from).
- README becomes an overview plus install and route list, pointing to the skills for semantics.

## Scope

`releases/`, `templates/task.md`, README.md, AGENTS.md. No script behavior changes.

## Execution slices

- [x] Re-measure word counts after the removal task lands.
- [x] `releases/claude/default-guide.md` and Codex `default-guide.md`.
- [x] Claude Guide and Task (and the other Claude skills where repetition shows), `templates/task.md` with its copies.
- [x] Codex `SKILL.md` and references, staying behaviorally equivalent to the Claude text.
- [x] README (overview, install, route list, pointing to skills for semantics) and AGENTS.md.

## Current state

Completed 2026-12-06. AGENTS.md left unchanged: no restated rule found that another file owns. The Codex `core.md`
grew because it became the one home for rules that `guide.md` and `task.md` each restated.

## Validation

- `bash scripts/install.sh --check`: "Package is valid: 9 Claude Code Skills and one Codex Skill". `cmp`: the three
  template copies and the three `tasks.py` copies are identical (`tasks.py` untouched). No autopilot, `sessions.py`, or
  `tasks.py plan` text; the remaining "parallel" hits are generic wording.
- Words before (worktree after the removal task) -> after: default-guide 675->639; guide 1543->1474; task 906->816;
  quick 106->99; template (x3) 143->130; Codex default-guide 176->165, SKILL 255->238, core 1183->1226, guide
  1540->1311, task 1490->1145; README 2042->1158; AGENTS.md 456, ast-grep 273, candidates 552, debugging 275,
  redesign 104, reduce 304, ship 194 unchanged. Total 12503->10819.
- Where each removed restatement still lives:
  - Claude Guide: user-owned list -> `CLAUDE.md` block ownership paragraph (Guide refers to it);
    `docs/instructions/` reading -> `CLAUDE.md` block; candidates round description -> `candidates` skill; "after the
    user's explicit go-ahead" -> Hand off and `CLAUDE.md` block; "tasks.py does bookkeeping so sessions stay
    consistent" -> kept as the Bookkeeping lead-in (tasks.py usage split from records rules into its own subsection).
  - Claude Task: tracer definition -> Guide's Shape the design and the task's own slice text; "never edit index by
    hand" -> Guide Bookkeeping and Task's "every state change through it"; "same rule Guide uses" -> named as the
    engineering preferences' evidence rule; commit "leaving out what was already uncommitted" -> implied by "dirty
    while it was active". Kept on purpose: the commit/push exclusion in `/task`'s authority sentence (an authority
    boundary at its grant) and the `(delegated)` record format (a task subagent may not load Guide).
  - Quick: user-owned category list -> `CLAUDE.md` block. Template slice comment: tracer definition -> Guide.
  - Codex: core is now the one home for instruction reading (from guide/task, plus `docs/instructions/`), asking and
    local-decision ownership (from guide, task, quick, and core's last Verify bullet), delegation and execution
    authority (from guide Hand off, task intro), granted authority persisting (task intro/commit bullet), commit/push
    and `.tmp/` (from guide intro, task intro and commit bullet), tests and ablation and "missing evidence never
    justifies deletion" (from task), GUI equivalent-tool and no-manual-substitute rules and "a build does not prove
    visual equivalence" (from task's GUI section, which became Pending evidence). Reduce authority moved from core to
    task's Scoped reduction (now "derive and record"). Subagent ban -> SKILL Workflow boundary only. "Replace
    superseded text" -> guide's records rules. Mode authority ("task and quick carry their authority...") -> SKILL
    routing. Codex default-guide's "Guide owns intent, ... task maintenance" was description, not a rule.
  - README: routing, records, tracer, reduce, validation, GUI, and multi-session semantics -> the Skills (README says
    so); the stale "block omits commit authority and scratch-file placement" claim dropped (the block carries both).

## Decisions

- 2026-12-06: Runs after `20261206-fold-autopilot-into-task`, on the text that remains. (user)
- 2026-12-06: Bar is wording and deduplication only; behavior kept, no rule dropped. (user)
