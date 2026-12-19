---
name: task
description: Execute one ready task from `.tasks/open/` by ID, or several in order, each in a fresh subagent.
disable-model-invocation: true
argument-hint: "<task-id> [task-id ...]"
effort: high
---

# Execute a task

Task IDs: $ARGUMENTS

Running `/task` is the user's go-ahead for the named tasks' accepted edits, validation, and task-file updates, with no
further approval round; commit, push, publish, and global install still need their own request.

`tasks.py` below is `python3 ${CLAUDE_SKILL_DIR}/../guide/scripts/tasks.py`. Make every state change through it; the
`guide` skill describes its commands and the records rules the task file follows.

## Several tasks

With more than one ID (a stray `/task` among them is not an ID), this session runs none of the work itself. It runs the
tasks one at a time, in the given order unless a recorded dependency requires another, each in a fresh general-purpose
subagent in the foreground at high effort (the Agent tool with `subagent_type: general-purpose`,
`run_in_background: false`, and `effort: "high"`), with this prompt:

> Read `${CLAUDE_SKILL_DIR}/SKILL.md` and follow it for task `<task-id>` alone. You cannot ask the user: when a
> user-owned choice the task does not settle or delegate comes up, record the question and set the status as that skill
> says, then go on with independent work. End with the task's final status, changed paths, and any proposed
> instruction line.

A fresh context keeps one task's reading from crowding the next, the foreground keeps progress visible and
interruptible, and high effort suffices because design settled the hard choices and most turns are builds and checks.
Read each outcome from the task file, not the subagent's text. A task that does not end archived as `completed` blocks
the listed tasks that depend on it; the others still run. If a subagent ends in an error with its task file untouched,
stop and report, since the rest would fail the same way. Then ask about the instruction lines the subagents reported
(Finish step 4) in one AskUserQuestion round and write those the user accepts; an archived task's `tasks.py commit`
does not stage a line written after it ended. End with one report: per task its status and changed paths, then any
instruction lines written, then what is blocked or awaiting the user.

## Start

1. Read `.tasks/open/<task-id>.md`. Without an ID, run `tasks.py list` and proceed only when exactly one open task is
   ready or active and name it; if several fit, ask which. If the file is missing or the task is archived, report that
   instead of recreating or rerunning it.
2. A `designing` task is not executable yet: say what is still open and continue with the `guide` skill. For `ready`,
   `active`, or `blocked`, confirm that recorded blockers and dependencies are really resolved.
3. Run `tasks.py set <task-id> active`. It notes the paths already uncommitted, so `tasks.py commit` can later stage
   exactly this task's work, and warns when the task's `paths:` meet another active task or uncommitted files, which
   another session may be editing. Before editing, read the instructions that govern the affected paths and account
   for the worktree changes there.

## Execute

- Work through the execution slices in order. A tracer slice comes first: validate the boundary it exists to prove
  without mocking that boundary away, then add the deferred breadth on top of it.
- Local implementation choices are yours. Keep the task's recorded decisions and any components the project mandates.
- If a user-owned choice surfaces that the task does not settle and its `Decisions` record a delegation, decide it as
  Guide does and record it there as `(delegated)` with its reason and the main alternative. Otherwise stop the work
  that depends on it, record the question in the task, run `tasks.py set <task-id> designing` (or `blocked`, with
  `--awaiting user "<question>"` when only the user's answer unblocks it), and ask it the way Guide does. Keep going on
  independent work.
- When the user reacts to a round awaiting their review (Finish step 6), add the next round to `Execution slices` with
  the reaction it answers. If the reaction stays inside the goal and needs no new user-owned choice, run
  `tasks.py set <task-id> active` and carry out the round at once under the same authority; if it changes the goal or
  scope, record the change and run `tasks.py set <task-id> designing`, so Guide settles it first.
- Update `Execution slices` and `Current state` at batch boundaries rather than after every edit, so compaction or
  `/clear` can resume from the file. After compaction or `/clear`, run `tasks.py brief` and reread the task before
  going on.

## Finish

1. Review the full diff for scope creep, unnecessary structure, and duplicated state, and fix regressions you
   introduced.
2. When `Validation` plans a fresh review, invoke the `code-review` skill with the arguments `high <the paths this
   task changed> -- also check the change against the Goal and Acceptance in .tasks/open/<task-id>.md`. It runs in a
   forked context that did not write the change, which is the point. Check each finding against the code, fix the
   confirmed ones, and record in `Validation` what it found, what you fixed, and what you rejected and why. Run it once
   per task: a later round reruns it only when it changed code the review covered or the user asks.
3. Map every acceptance condition to final-worktree evidence by carrying out the task's `Validation` plan; a condition
   the plan misses gets evidence by the engineering preferences' rule. Add or re-run a check only where a planned one
   was inconclusive or found a problem, or code changed after it ran, and record each addition in `Validation`.
4. If the user corrected the work during this task, or an approach failed for a reason likely to recur, propose at most
   one instruction line, the rule and its reason, for the project instructions that govern it (the `docs/instructions/`
   topic when present, else `AGENTS.md` or `CLAUDE.md`). Ask with AskUserQuestion and write it only on yes: a lesson
   left in the conversation is repeated by the next session, and a rule the user did not approve would bind every later
   one. Archive only after the answer, so `tasks.py commit` stages the line with this task. A subagent under Several
   tasks cannot ask, so it puts the line and its target file in its final report instead.
5. When everything is verified, run `tasks.py archive <task-id>`: it sets `completed`, moves the file to
   `.tasks/archive/YYYY-MM/`, and refreshes the index.
6. If explicitly required subjective review or evidence you cannot obtain remains, record the pending condition, run
   `tasks.py set <task-id> active --awaiting user "<the manual flow>"`, report that flow, and end the turn instead of
   waiting. When acceptance names the user's approval of a result they judge by reacting to it, this is the end of a
   round: the task stays open until they approve, and then you archive it.

When the user asks for a commit of this task, `tasks.py commit <task-id>` stages the paths that became dirty while it
was active, its task file, and the index. It can still list a path another session changed meanwhile, so check the list
it prints, then commit.
