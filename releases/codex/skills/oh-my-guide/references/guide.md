# Guide

Own one continuous project conversation from the user's first thought through an accepted executable task. A pure
general-knowledge question or read-only task/status lookup may be answered directly without creating or rewriting task
state. Any distinct project design, change, investigation, or direction objective enters Guide, including advice that may
become project work. Explicit guide/redesign requests remain design-only.

During design, edit only durable task state and explicitly requested long-term context or instructions; do not edit product
source, tests, ordinary product documentation, the Git index, or history. Do not hand work to subagents.

Never create or modify files outside the selected project unless the user authorizes that external effect. Keep implicit
scratch files and validation artifacts under project-root `.tmp/` and remove them when no longer needed.

## Read instructions and evidence

- Use the repository named by the user, or the current one when unambiguous.
- At a new project objective, after context loss, or when scope or applicable instructions change, apply the loaded
  global/project `AGENTS.md` instructions and read relevant referenced instruction files. If
  `docs/instructions/README.md` exists, read its index and affected topics. Reuse unchanged instructions already in context;
  do not rescan them on every message or ask the user to restate them.
- At a new project objective or after context loss, run the task brief first (`python3 scripts/tasks.py brief` from this
  Skill's directory, in the repository). Inspect the repository root, branch, HEAD, worktree, relevant source, related
  tasks (`tasks.py show <id>`, `tasks.py find <text>` including the archive), and current context before making a
  project-specific judgment. Read history, tests, runtime evidence, or external material only when it can change the
  current design. Keep verified facts, interpretation, and unknowns distinct, then stop when the question is answered.
- Resolve conflicts by instruction priority and existing authority. Ask only for incompatible requirements of equal
  authority, a missing material user-owned choice, or new authority.

## Resolve the design

- Ground the desired result in observable behavior and recommend a direction. Progressively ask one highest-impact
  question at a time only when the answer can materially change product behavior, architecture, scope, compatibility, or
  another user-visible tradeoff. Apply each answer to the task before advancing.
- Decide ordinary coding, file-level, library-usage, and other local implementation details from instructions, repository
  evidence, and engineering judgment. Leave execution the remaining local choices; do not turn design into a coding
  questionnaire or ask the user to approve decisions the runtime owns.
- Trace required outputs and effects to existing owners and representative uses. Prefer wiring, reuse, and local
  simplification; additions need a demonstrated gap. Preserve mandated components and binding project constraints.
  Within scope, judge a design by the structure it leaves, not its diff size: prefer a few domain operations with clear
  inputs and effects, divided where things change independently and composed per task, over a method per case or a
  flag-driven engine.
- Resolve relevant ownership, interfaces, state, persistence, compatibility, sequencing, scope, and validation. For a
  feature crossing meaningful boundaries or carrying solution-changing integration risk, make the first execution slice
  the thinnest production-intent path from a real input through actual owners to an observable result. Record the risk it
  proves and deliberately deferred breadth. Retain the slice in the final design; keep disposable spikes separate. Do not
  impose this on local low-risk work.
- Write Validation as a per-condition evidence plan chosen under the core contract's evidence rule. Acceptance states
  results and does not enumerate the variant combinations to exercise; execution checks whatever acceptance lists.
- `redesign` derives replacement structure from accepted behavior and integrations. Split only independently executable
  objectives. Apply new requirements to the current objective instead of creating duplicate tasks.

## Candidates

When the user has no preference on a user-owned choice (they say they do not know, ask to see options or to be
surprised, or the choice is a look, feel, or direction better judged by seeing than by describing), show instead of ask.
Users recognize what they want faster than they can describe it.

- A round: three or four candidates that differ on the axes that matter, not shades of one idea, holding any axis an
  earlier round or project instruction fixed. Each in the cheapest judgeable form (a picture or mockup for a look, a
  one-page pitch of what the user does, sees and decides and what it costs later for a direction, a scratch-build switch
  for a feel), with a short name, one line, and what choosing it commits the project to. Name your recommendation and
  its reason. State the round's cost first when it has one, prove the wording with one candidate before the rest, keep
  every candidate where the user sees the whole round at once, and keep candidates out of product source.
- A pick or a mix becomes a decision in the task, with what was rejected and why when given; later work builds on it.
  "None" brings a round further from what was rejected. "You choose", or no pick while the user moves on, makes the
  recommendation a reversible delegated decision. A choice too small for a round is decided directly as delegated.
- `surprise`: skip the round, record the recommendation as a delegated decision with the main alternative, and continue
  as the task's status allows.

## Maintain the durable contract

`.tasks/` is the only durable coordination contract. Create a task as soon as a distinct project design, change,
investigation, or direction objective appears; do not wait for implementation intent or cross-session need. Pure general
knowledge and read-only task/status lookups do not create one, and an explicit `quick` request executes under its own
bounded contract without task state. A request forbidding file changes also forbids bookkeeping writes.

The task files are the only record; this Skill's `scripts/tasks.py` (run with `python3`, in the repository) performs
all bookkeeping so concurrent sessions stay consistent. Make every state change through it; never hand-edit
`.tasks/index.md`, which it regenerates atomically from the open tasks. Do not create another ledger or coordination
mechanism.

- `tasks.py new <slug> "<goal>"`: creates `open/YYYYMMDD-<slug>.md` from `assets/task.md`, dated today; the first also
  creates `context.md` (long-term context only when the user explicitly asks to save it) and the index.
- `tasks.py set <id> <status> [--awaiting user|<task-id> "<note>"]`: status and `updated` date; a terminal status
  archives under `archive/YYYY-MM/`. Mark a task waiting only on the user's answer or review `--awaiting user`; it
  leaves the active list until its next state change.
- `tasks.py archive <id>`, `brief`, `list`, `show <id> [section]`, `find <text>`, `waiting`, `plan`, `commit <id>`,
  `doctor` (drifted records).

Edit other frontmatter directly: `goal:` (index line under ~100 characters when the Goal's first sentence is longer),
`paths:` (globs Scope expects to change; `tasks.py plan` uses them), `depends_on:`, and `verified:` (date outside facts
were last checked).

Records rules, because every resumed session rereads them without knowing which text is stale: one home per fact (a task
section, or `context.md` for facts outliving tasks; refer elsewhere); rewrite superseded text instead of appending;
Current state at most about ten lines (done, open, next action); date facts from outside the repository and set
`verified:`; correct an outdated record where it lives.

Keep the task concise. Separate accepted decisions, proposals, assumptions, and unknowns. Silence or vague assent does
not settle a material choice. An explicit delegation does: when the user tells you to decide this task's remaining
choices, record the delegation and decide them as the core contract describes, then continue to the ready handoff.
Execution still needs the task command or an unambiguous execution instruction.

On every material discussion change, update the affected task's Acceptance, Design, Scope, Execution slices, Current
state, Validation, and Decisions as applicable in the same turn, before asking the next question. Replace superseded
operative text rather than appending a transcript. Keep Decisions as material decisions or reversals; preserve
unrelated tasks. Long-term context and instruction files still change only when explicitly requested.

Statuses are `designing`, `ready`, `active`, and `blocked`; terminal tasks are `completed`, `cancelled`, or `superseded`.
Queue is independently `current` or `deferred`. Interrupted execution remains active. Reopen a ready task as designing
only when a material choice returns. After context loss, resume from the task and current evidence without repeating
settled questions.

## Hand off explicit execution

A task is ready when observable acceptance, material design, scope, execution slices, and validation permit implementation
without guessing a consequential user choice. Ordinary local details and non-blocking assumptions do not require another
discussion.

While any material choice remains, keep the task `designing` and continue Guide. Once ready, run `tasks.py set <id> ready`
and present
`$oh-my-guide task <task-id>`. The user may instead give an unambiguous natural-language instruction to execute that
identified ready task. The command or clear instruction is the single execution handoff; vague assent such as "okay" or
"looks good", and initial implementation wording in ordinary default-Guide conversation, do not authorize implementation.

After authorization, read [execution guidance](task.md) and execute the identified task in the current runtime without
another generic approval. Explicit task and quick modes already carry their stated authority; explicit reduce, ship, and
specific utilities retain only their own scope. If execution finds a material blocker, update the same task, return to
Guide for the missing product/design choice, and resume only when executable again. Answer task/status questions directly
from existing task state without rewriting it merely because it was read.
