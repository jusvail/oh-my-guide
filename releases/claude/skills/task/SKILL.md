---
name: task
description: Execute one ready task from `.tasks/open/` by ID.
disable-model-invocation: true
argument-hint: "<task-id>"
---

# Execute a task

Task ID: $ARGUMENTS

Running `/task` is the user's go-ahead for this task: its accepted edits, validation, and task-file updates, with no
further approval round. It does not cover commit, push, publish, or global install; those need their own request.

`tasks.py` below is `python3 ${CLAUDE_SKILL_DIR}/../guide/scripts/tasks.py`, the ledger's bookkeeping tool. Make every
state change through it and never edit `.tasks/index.md` by hand; the `guide` skill describes its commands and the
records rules the task file follows.

## Start

1. Read `.tasks/open/<task-id>.md`. Without an ID, run `tasks.py list` and proceed only when exactly one open task is
   ready or active and name it; if several fit, ask which. If the file is missing or the task is archived, report that
   instead of recreating or rerunning it.
2. A `designing` task is not executable yet: say what is still open and continue with the `guide` skill. For `ready`,
   `active`, or `blocked`, confirm that recorded blockers and dependencies are really resolved.
3. Run `tasks.py set <task-id> active`. Besides the status and the index, it notes the paths that are already
   uncommitted, so `tasks.py commit <task-id>` can later stage exactly this task's work. Read the instructions that
   govern the affected paths and check the worktree for changes you need to account for before editing.

## Execute

- Work through the execution slices in order. A tracer slice comes first: build its path from a real input through the
  actual owners to an observable result, validate the boundary it exists to prove without mocking that boundary away,
  then add the deferred breadth on top of it.
- Local implementation choices are yours. Keep the task's recorded decisions and any components the project mandates.
- If a user-owned choice surfaces that the task does not settle and its `Decisions` record that the user delegated the
  task's open choices, decide it yourself and record it there as `(delegated)` with its reason and the main alternative.
  Otherwise stop the work that depends on it, record the question in the task, run `tasks.py set <task-id> designing`
  (or `blocked`, with `--awaiting user "<question>"` when only the user's answer unblocks it), and ask it the way Guide
  does. Keep going on independent work.
- Update `Execution slices` and `Current state` at batch boundaries rather than after every edit, so compaction or
  `/clear` can resume from the file. After compaction or `/clear`, run `tasks.py brief` and reread the task before
  going on.

## Finish

1. Review the full diff for scope creep, unnecessary structure, and duplicated state, and fix regressions you
   introduced.
2. Map every acceptance condition to evidence from the final worktree by carrying out the task's `Validation` plan; a
   condition the plan does not cover gets its evidence by the same rule Guide uses. Add or re-run a check only where a
   planned one was inconclusive or found a problem, or code changed after it ran, and record each addition in
   `Validation`.
3. When everything is verified, run `tasks.py archive <task-id>`: it sets `completed`, moves the file to
   `.tasks/archive/YYYY-MM/`, and refreshes the index.
4. If explicitly required subjective review or evidence you cannot obtain remains, record the pending condition, run
   `tasks.py set <task-id> active --awaiting user "<the manual flow>"`, report the exact manual flow, and end the turn
   instead of waiting.

When the user asks for a commit of this task, `tasks.py commit <task-id>` stages the paths that became dirty since it
went active, its task file, and the index, leaving out what was already uncommitted; check the list it prints, then
commit.
