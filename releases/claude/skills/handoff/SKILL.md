---
name: handoff
description: Bring this session's open tasks current so a fresh session can continue from the task files alone.
disable-model-invocation: true
argument-hint: "[task-id]"
---

# Hand off to a fresh session

Task ID: $ARGUMENTS

Running `/handoff` asks for one thing: task files that carry everything the next session needs, because that session
starts with none of this conversation. The task file is the handoff document, so write only under `.tasks/` and create
no other record. Leave implementation and design where they stand, and commit nothing.

`tasks.py` below is `python3 ${CLAUDE_SKILL_DIR}/../guide/scripts/tasks.py`. The `guide` skill describes its commands
and the records rules the task files follow.

## What to cover

Without an ID, cover whatever this session holds:

- Every open task it worked on, however many. A task it completed is archived and needs nothing.
- Project work or discussion that has no task yet, such as a `/quick` change in progress or a direction discussion.
  Create its task with `tasks.py new` and fill it in as Guide does. It stays `designing` unless its contract is already
  executable, in which case run `tasks.py set <task-id> ready`.
- Nothing durable, such as general questions and lookups: say there is nothing to hand off and write nothing.

With an ID, cover that task alone. An existing task keeps its status.

## Bring each task current

1. Reconcile the file with the worktree. Compare `git status` and the diff with `Execution slices` and tick what is
   really done. Rewrite `Current state` as the recovery summary: what is done, what is open, the exact next action, and
   every half-finished or uncommitted edit by path.
2. Move what only this conversation holds into its home. The user's choices go to `Decisions`, changed requirements to
   `Acceptance` or `Design`, and each approach that was tried and failed to `Design` with the reason it failed, since
   the next session would otherwise spend its first hour repeating it.
3. Reread the file as the next session will, with nothing else to go on. Whatever it would have to ask or rediscover
   that you know now belongs in the file.

## Finish

Run `tasks.py doctor` and fix what it reports for these tasks. Then print the commands for a fresh session (`/clear`,
or a new one): `/task` with the IDs of the `ready`, `active`, and `blocked` tasks, all in one command when there are
several, and `/guide <task-id>` for each `designing` one. End the turn there.
