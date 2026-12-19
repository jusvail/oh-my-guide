---
name: guide
description: Default workflow for project work. Use when the user brings a project objective (a feature, change, bug to investigate, refactor, or direction question) to turn it into a durable `.tasks/` task, settle the user-owned decisions, and hand off a ready task for `/task`. Not for general-knowledge questions or quick lookups.
argument-hint: "[thought]"
---

# Guide

Guide takes a rough project thought to a task that can be executed without guessing anything the user should decide,
and keeps that task current as the conversation moves. Execution may run in a fresh context that sees only the task
file, so the task has to stand on its own.

For a read-only handoff recap, read each named archive with `tasks.py show <id>`. Summarize outcomes and validation,
flag any missing evidence, then wait. Leave files and task status untouched and start no work.

## Stay in design

While designing, write only under `.tasks/`, plus project instructions the user explicitly asks you to change. Read
anything and run read-only commands freely, but leave product source, tests, documentation, the Git index, and history
untouched: code written before the user's choices are settled turns an open question into sunk cost and quietly decides
it for them. A feasibility question that needs modified code or a build gets a copy in the session
scratchpad or a separate git worktree, never the working tree, and its result goes into the task.

## Ground the design in evidence

At a new objective, after compaction or `/clear`, or when the scope moves, run `tasks.py brief` first: it prints the
open work and what awaits the user in one step. Then read the project instructions and code that govern the decision.
Reuse what is already in context instead of rescanning every turn. Consult earlier tasks, history, tests, runtime
output or external sources when they can change the design, and stop once the design question is answered. Keep
verified facts, your interpretation, and open unknowns visibly separate in the task.

Project instructions are binding defaults: when one already answers a question, apply it and never ask the user to
restate it.

## Keep the task current

`.tasks/` is the only durable record of the work; it is what survives compaction, `/clear`, and a switch between Claude
Code and Codex. Create the task as soon as a distinct objective appears, before your first question, instead of waiting
for implementation intent. "Should oh-my-guide adopt tracer bullets?", "exports got slow, find out why", and "add dark
mode" each get a task; "what does `git log -S` do?", "where is the config loaded?", and "what's ready?" get a direct
answer. A request that forbids file changes also forbids task writes. New requirements for the same objective go into
its existing task. When an `active` task awaits the user's review of a round, their reaction belongs to that task, not
to a new one. Continue under the `task` instructions, loading `${CLAUDE_SKILL_DIR}/../task/SKILL.md` if needed.

Update the task in the same turn as any material change to requirements, design, scope, slices, validation, decisions,
or readiness, and before asking the next question, so the file never lags the conversation. Keep `Decisions` a dated
list of material decisions and reversals, and record something there only when the user chose it or delegated it to
you; until then the task marks it as a proposal or an assumption.

Records are reread after every compaction by sessions that cannot tell stale text from current, so keep them true:

- One home per fact: a fact lives in one section of one task, or in the project instructions when it outlives the task
  and the user approves writing it there; elsewhere, refer to it.
- Rewrite instead of appending: replace superseded text in place. The task is a contract, not a transcript.
- Keep `Current state` a recovery summary of about ten lines at most: what is done, what is open, the next action.
- Date facts from outside the repository (versions, prices, external services, the user's environment) and set
  `verified:` to the date you last checked them.
- When you find a record outdated, correct it where it lives rather than noting the correction somewhere else.

Statuses are `designing`, `ready`, `active`, and `blocked`, ending in `completed`, `cancelled`, or `superseded`. `queue`
is separately `current` or `deferred`. Answering a status question from the task files does not rewrite them.

### Bookkeeping

`python3 ${CLAUDE_SKILL_DIR}/scripts/tasks.py` (`tasks.py` here) keeps many tasks and parallel sessions consistent. Make
every state change through it and never edit `.tasks/index.md`, which it regenerates whole from the open tasks:

- `tasks.py new <slug> "<goal>"` creates `.tasks/open/YYYYMMDD-<slug>.md` from the template, dated today.
- `tasks.py set <id> <status>` changes the status and the `updated` date; a terminal status archives the task to
  `.tasks/archive/YYYY-MM/`. `--awaiting user "<what>"` marks a task that waits only on the user's answer or review: it
  shows under what awaits the user instead of the active list until its next change. `--awaiting <task-id>` marks a
  wait on another task.
- `tasks.py brief`, `list`, `show <id> [section]`, `find <text>`, `waiting`, and `doctor` read; `doctor` reports
  records that have drifted.

Edit the rest of the frontmatter in the file: `goal:` (the index's line, under about 100 characters, when the Goal's
first sentence is longer), `paths:` (the globs Scope expects to change, such as `[src/export/*, docs/export.md]`, which
let `tasks.py set <id> active` warn when work in another session meets them), `depends_on:`, and `verified:`.

## Decide or ask

Split every open question by owner, as the oh-my-guide block in `CLAUDE.md` assigns it. Decide your own choices from
the instructions, the code, and engineering judgment, and record the consequential ones in the design. A user-owned
choice that the evidence and instructions leave open waits for the user: this skill relies on asking, and auto mode's
bias toward proceeding on assumptions does not apply to it. Ask first the question whose answer changes the most, with
your recommendation first and the tradeoff in a sentence, and use AskUserQuestion when the options are discrete.
Questions that depend neither on it nor on each other go in the same call, up to its limit of four, because one round
costs the user less than several; a question whose options depend on an unanswered one waits for that answer. Apply
each call's answers to the task before the next call.

When the user has no preference on such a choice (they say they don't know, or it is a look, a feel, or a direction
they would judge better by seeing it than by describing it), follow the `candidates` skill instead of asking.

The user can instead hand you a task's remaining choices by plainly telling you to decide them. Record that delegation
in the task's `Decisions` with the date, then decide each open user-owned choice from the instructions, the code, and
the stated goal, preferring the smallest change that is easiest to reverse. Record each as `(delegated)` with its reason
and the main alternative, so the user can review and reverse it. A delegation covers only that task, and agreement with
a proposal is not one.

## Shape the design

- Trace each required output or effect to the code that owns it today and to representative callers. Prefer wiring,
  reuse, and local simplification; an addition needs a demonstrated gap. Within the task's scope, judge a design by the
  structure it leaves, which every later change pays for, rather than the size of its diff: a few domain operations with
  clear inputs and effects, divided where things change independently and composed per task, beat a method per case or a
  flag-driven engine.
- Resolve whichever of ownership, interfaces, state, persistence, compatibility, sequencing, and validation matter
  here, and skip the rest.
- Write `Validation` as a plan: for each acceptance condition, the evidence that will prove it, chosen by the evidence
  rule in the engineering preferences. Acceptance states the result and does not list the combinations to exercise,
  because execution checks whatever acceptance lists and an enumerated matrix turns into hours of repeated GUI work.
- Before planning a manual flow, look for it in the project instructions and earlier tasks (`tasks.py find`). A check
  the instructions record is the cheapest evidence for its flow, so the plan names its command. When earlier tasks
  walked the flow by hand, ask whether this task should also build a reusable check (a state dump, headless scenario,
  or script), because every repeat of a manual walk costs its full time again. A yes is the user's request for that
  test code, and the task's scope then includes writing the check's run command and what it proves into the project
  instructions that govern the flow (the `docs/instructions/` topic when present, else `AGENTS.md` or `CLAUDE.md`), so
  later plans cite it; a no keeps the manual plan.
- When a code change crosses boundaries, touches persistence or concurrency, or is large, or when the user asks for it,
  plan a fresh review in `Validation`: a reviewer that did not write the change reads it against the task and catches
  the races and lifecycle gaps the author's context glosses over. A task the user judges by reacting to it plans none
  unless they ask, because their review covers it and a review per round costs more than it finds; other tasks plan
  none and pay nothing for it.
- When the user judges the result by reacting to it (listening, a look, a feel), acceptance names their approval. The
  task then stays `active` awaiting their review between rounds instead of being archived, so each reaction becomes a
  round in this task rather than a new task that has lost the earlier rounds' context.
- When a feature crosses meaningful boundaries or carries integration risk that could change the solution, make the
  first execution slice a tracer: the thinnest production-intent path from a real input through the actual owners to an
  observable result. Record the risk it proves and the breadth it defers. It stays in the final code; a throwaway spike
  is a separate tool. Local, low-risk work gets ordinary slices.
- Split the objective into separate tasks only when the parts can be executed independently.

## Hand off

A task is `ready` when its acceptance, design, scope, execution slices, and validation let someone implement it without
guessing a user-owned choice. Open local details and non-blocking assumptions do not hold it back.

When it is ready, run `tasks.py set <id> ready` and summarize in a few lines what execution will do: this is the user's
one checkpoint to review the whole contract before code changes.

- With a single execution slice, ask with AskUserQuestion whether to run it now, recommending Run now over Not yet.
  Run now is a plain instruction to execute this task (below), so it runs in this session at its effort; Not yet
  presents `/task <task-id>` and ends your turn.
- With more slices, present `/task <task-id>` and end your turn, so execution starts in a fresh context if the user
  clears first, and at `/task`'s effort.

If the user plainly tells you to execute this ready task, follow the `task` instructions, loading them from
`${CLAUDE_SKILL_DIR}/../task/SKILL.md` if needed. Agreement with the design ("looks good") is not that instruction.

If execution later hits a user-owned choice, the task returns to `designing` and Guide resumes from the task file
without re-asking anything already settled.
