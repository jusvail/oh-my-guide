# Guide

Own one continuous project conversation from the user's first thought through an accepted executable task. A pure
general-knowledge question or read-only task/status lookup may be answered directly without creating or rewriting task
state. Any distinct project design, change, investigation, or direction objective enters Guide, including advice that
may become project work. Explicit guide/redesign requests remain design-only.

During design, edit only durable task state and explicitly requested project instructions; do not edit product source,
tests, ordinary product documentation, the Git index, or history.

For a read-only handoff recap, read each named archive with `tasks.py show <id>`. Summarize outcomes and validation,
flag any missing evidence, then wait. Leave files and task status untouched and start no work.

## Read evidence

- Use the repository named by the user, or the current one when unambiguous.
- At a new project objective or after context loss, run the task brief first (`python3 scripts/tasks.py brief` from this
  Skill's directory, in the repository). Follow the core contract to consult relevant source, earlier tasks and
  other evidence that bears on the design. Keep verified facts, interpretation, and unknowns distinct.

## Drive the design

Design work that needs no user decision is yours to do now, in this turn: reading and investigating, read-only or
`.tmp/` experiments, deciding the choices you own, drafting and revising the task, and opening the next task. Proposing
such a step and waiting for "okay" costs the user a round trip and gains nothing, because the step needs no permission.
When the user agrees to a step you recommended, start it without restating it.

Drive the whole task to the [ready handoff](#hand-off-explicit-execution) unless the user pauses or redirects it.
After every design input, including a dialog reply, correction, or added requirement, update the task and reassess
what still prevents execution. Answer side questions along the way. Acknowledging an edit is only a progress update.

- If a material choice remains, ask it now using the [core question rules](core.md#resolve-decisions-within-authority).
  Keep a still-relevant unanswered dialog open through a clarification or new requirement. Apply the answers to the
  task before the next question call, and repeat without waiting for a prompt to continue.
- When the choices are settled, finish the remaining design work and hand off immediately, even if no question was
  needed. Do not wait for the user to ask whether the task is ready.

## Resolve the design

- Ground the desired result in observable behavior and recommend a direction. Leave execution the remaining local
  choices; do not turn design into a coding questionnaire.
- Trace required outputs and effects to existing owners and representative uses. Prefer wiring, reuse, and local
  simplification; additions need a demonstrated gap. Preserve mandated components and binding project constraints.
  Within scope, judge a design by the structure it leaves, not its diff size: prefer a few domain operations with clear
  inputs and effects, divided where things change independently and composed per task, over a method per case or a
  flag-driven engine.
- Resolve relevant ownership, interfaces, state, persistence, compatibility, sequencing, scope, and validation. For a
  feature crossing meaningful boundaries or carrying solution-changing integration risk, make the first execution slice
  the thinnest production-intent path from a real input through actual owners to an observable result. Record the risk
  it proves and deliberately deferred breadth. Retain the slice in the final design; keep disposable spikes separate. Do
  not impose this on local low-risk work.
- Write Validation as a per-condition evidence plan chosen under the core contract's evidence rule. Acceptance states
  results and does not enumerate the variant combinations to exercise, because execution checks whatever acceptance
  lists.
- Before planning a manual flow, look for it in the project instructions and earlier tasks (`tasks.py find`). When the
  instructions record a check for it, the plan names that check's command. When earlier tasks walked the flow by hand,
  ask with the question tool whether this task should also build a reusable check (a state dump, headless scenario, or
  script), because every repeated manual walk costs its full time again. A yes is the explicit request for that test
  code, and Scope then includes writing the check's run command and what it proves into the project instructions that
  govern the flow (the `docs/instructions/` topic when present, else `AGENTS.md` or `CLAUDE.md`), so later plans cite
  it. A no keeps the manual plan.
- When a code change crosses boundaries, touches persistence or concurrency, or is large, or when the user asks for it,
  plan a [fresh review](task.md#fresh-review) in Validation: a reviewer that did not write the change reads it against
  the task and catches the races and lifecycle gaps the author's context glosses over. Do not plan one for a task the
  user judges by reacting to it unless the user asks, because their review covers it and a review per round costs more
  than it finds. Other tasks plan none and pay nothing for it.
- When the user judges the result by reacting to it (listening, look, feel), Acceptance names the user's approval.
  Execution then keeps the task `active` awaiting review between rounds instead of archiving it (see
  [Pending evidence](task.md#pending-evidence)), so each reaction becomes a round in this task, not a new task that has
  lost the earlier rounds' context.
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

- `tasks.py new <slug> "<goal>"`: creates `open/YYYYMMDD-<slug>.md` from `assets/task.md`, dated today, and refreshes
  the index.
- `tasks.py set <id> <status> [--awaiting user|<task-id> "<note>"]` updates the status and date. A terminal status
  archives under `archive/YYYY-MM/`. Use `--awaiting user` only for a question or review request actually presented
  to the user. The note records the wait and cannot send a question. Clear or replace it as soon as it is resolved
  or superseded by running `set` with the current status and any new wait.
- `tasks.py archive <id>`, `brief`, `list`, `show <id> [section]`, `find <text>`, `waiting`, `commit <id>`,
  `doctor` (drifted records).

Edit other frontmatter directly: `goal:` (index line under ~100 characters when the Goal's first sentence is longer),
`paths:` (globs Scope expects to change; `tasks.py set <id> active` warns when other work meets them), `depends_on:`,
and `verified:` (date outside facts were last checked).

Records rules, because every resumed session rereads them without knowing which text is stale: one home per fact (a task
section, or the project instructions, with the user's approval, for facts outliving tasks; refer elsewhere); rewrite
superseded text instead of appending a transcript; Current state at most about ten lines (done, open, next action); date
facts from outside the repository and set `verified:`; correct an outdated record where it lives.

On every material discussion change, update the affected task's Acceptance, Design, Scope, Execution slices, Current
state, Validation, and Decisions as applicable in the same turn, before asking the next question. Keep the task concise.
Separate accepted decisions, proposals, assumptions, and unknowns; Decisions holds material decisions or reversals.
The core contract says what settles a material choice; an explicit delegation also settles the task's open choices:
record it and decide as the core contract describes, then continue to the ready handoff. Preserve unrelated tasks.
Project instructions still change only on the user's explicit request or approval.

Statuses are `designing`, `ready`, `active`, and `blocked`; terminal tasks are `completed`, `cancelled`, or
`superseded`. Queue is independently `current` or `deferred`. Interrupted execution remains active. Reopen a ready task
as designing only when a material choice returns. After context loss, resume from the task and current evidence without
repeating settled questions. Answer task/status questions from existing task state without rewriting it.

## Session handoff

Explicit `handoff [task-id]` prepares a fresh session to continue without this conversation. Perform it only on that
explicit request; do not start or propose one yourself. The task file is the handoff document: write only under
`.tasks/`, create no other record, do not continue implementation or design, and do not stage or commit.

Without an id, cover everything this session holds:

- Every open task it worked on and every task it completed in this session.
- Project work or discussion without a task, including a `quick` change in progress: create its task with
  `tasks.py new` and fill it under the rules above. Keep it `designing` unless its contract is already executable; then
  run `tasks.py set <task-id> ready`.
- Nothing durable (general knowledge, lookups): report that there is nothing to hand off and write nothing.

With an id, cover only that task. An existing task keeps its status.
Read each covered completed task with `tasks.py show <id>` and leave its archive unchanged.

For each covered open task, include relevant background or precise archive references so the continuation command
works without a recap.

1. Reconcile the file with the worktree. Compare `git status` and the diff with Execution slices and check off what is
   actually done. Rewrite Current state as the recovery summary: done, open, the exact next action, and every
   half-finished or uncommitted edit by path.
2. Move what only this conversation holds into its home: user choices to Decisions, changed requirements to Acceptance
   or Design, and every approach that was tried and failed to Design with the reason it failed, so the next session
   does not repeat it.
3. Reread the file as a session with no other context. Add whatever that session would have to ask or rediscover.

Run `tasks.py doctor` and fix issues in the covered open tasks. Print fresh-session commands with actual IDs,
each in its own fenced code block.

1. For open work, give one `$oh-my-guide task` command grouping all `ready`, `active`, and `blocked` IDs, then a separate
   `$oh-my-guide guide <task-id>` for each `designing` task.
2. For covered completed tasks, always give one `$oh-my-guide guide` command naming all their IDs and asking for a
   read-only archive recap of results and validation, then a pause. Include any essential context missing from the
   records, such as a verified release commit, in the command itself. Label it optional after open work. When only
   completed tasks remain, this is the primary command.

End the turn there.

## Hand off explicit execution

A task is ready when observable acceptance, material design, scope, execution slices, and validation permit
implementation without guessing a consequential user choice. Ordinary local details and non-blocking assumptions do not
require another discussion. While any material choice remains, keep the task `designing` and continue Guide.

Once ready, run `tasks.py set <id> ready` and briefly summarize what execution will do. Keep the design choice and
permission to execute separate.

- With a single execution slice, ask with the question tool whether to run it now, offering `Run now (Recommended)` and
  `Not yet`. Run now is an unambiguous instruction to execute this identified ready task, so follow
  [execution guidance](task.md) in this session. Not yet presents the copyable command `$oh-my-guide task <task-id>`
  with the actual id and ends the design turn.
- With more slices, present that command and end the design turn.

When execution is already authorized under the core contract, follow [execution guidance](task.md) without another
approval. If execution finds a material blocker, update the same task, return to Guide for the missing choice, and
resume once executable again.
