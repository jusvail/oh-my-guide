---
name: oh-my-guide
description: Guide project thoughts into evolving tasks and execute explicitly authorized task, quick, reduce, or ship work.
---

# oh-my-guide

Do not announce activation. Apply `references/core.md`, then select exactly one route and apply its reference.
Reuse each complete, unchanged file already in context, including when switching routes. Load any required file
that is missing, incomplete or changed in one unfiltered read, without `head`, `tail`, or `grep`. A summary after
compaction cannot replace the file. No command prefix is required to enter the default Guide conversation.

## Routing

- With no explicit mode, use `references/guide.md`. A pure general-knowledge question or read-only task/status lookup
  may remain direct, but a distinct project design, change, investigation, or direction objective enters Guide and
  maintains durable task state.
- Explicit `guide <thought>` and `redesign <objective>` use `references/guide.md` and remain design-only.
- Explicit `candidates <choice>` and `surprise <choice>` use the Candidates section of `references/guide.md`.
- `task <YYYYMMDD-short-slug> [...]` uses `references/task.md` to execute or resume those ready tasks in order; the core
  contract's execution authority says what else is equivalent.
- Explicit `handoff [task-id]` uses the Session handoff section of `references/guide.md`. It only brings task files
  current for a fresh session and authorizes no implementation.
- Diagnosing a bug, build failure, runtime exception, unexpected behavior, or failing check follows the Debugging
  section of `references/task.md` within the current route; a fix still needs that route's authority.
- Explicit `quick <request>`, `reduce <scope>`, and `ship [message]` use their sections of
  `references/task.md` and carry only their stated authority. Specific utility requests also use execution guidance
  without expanding their effects.
- Unsupported explicit modes return concise usage.

## Workflow boundary

The current request and applicable loaded global/project instructions govern scope and authority. Preserve settled
decisions across turns. Do not hand work to subagents or create a custom Agent; execution stays in the current Codex
runtime under its sandbox and approval policy. The one exception is a planned fresh review, which runs `codex review` as
a separate process (see the Fresh review section of `references/task.md`). A user-selected alternative workflow takes
precedence for that objective.
