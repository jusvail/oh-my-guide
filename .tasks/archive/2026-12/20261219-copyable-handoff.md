---
id: 20261219-copyable-handoff
status: completed
queue: current
depends_on: []
paths: [releases/claude/**, releases/codex/**, scripts/context.py, README.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

Make session handoffs self-contained after completion and all user commands easy to copy

## Acceptance

- A fresh session in the same project can recover completed work from one paste without the prior chat, task writes or execution.
- Pending work resumes independently with relevant background. One optional command recalls all tasks completed in the covered session scope.
- Every command offered for copying in a Markdown reply has its own fenced block with concrete arguments and no commentary or prompt decoration.

## Design

Both handoff instructions previously skipped completed tasks. Use the existing Guide read-only lookup and tasks.py show, which resolves archived IDs. Emit one native Guide instruction naming the actual covered archive IDs, any necessary verified references and a request to summarize outcomes and validation then wait. Supply missing session-only context in the paste where needed. Never infer completion from unrelated archives. Respect explicit ID scope. Pure lookups with no durable context keep their no-write response.

Keep relevant completed context or precise references in each open task. Preserve grouped execution and separate design commands. Present these first, followed by the optional recap when relevant. With only archived work the recap is primary.

## Scope

Claude handoff and Guide, shared Claude defaults and Codex core and Guide, related README guidance and Codex guard reply guidance in scripts/context.py and its identical release copies. Cover all commands offered in replies, including shell commands. Leave inline mentions, plain terminal status lines and client rendering alone. No new mode, ledger, hook or installation.

## Execution slices

- [x] Align session recovery and read-only recall in both releases and describe the behavior.
- [x] Apply standalone command formatting across reply instructions and guard recommendations.

## Current state

Implemented and verified both releases in the repository. No global install or commit.

## Validation

- Reviewed both routes for completed-only recall, independent mixed continuations and explicit ID limits. Both bundled tasks.py scripts read the completed 20261219-lighter-ceremony archive by ID.
- Exercised the Codex warning at 80% with a 75% threshold. The command alone occupied the fenced block. All three context.py files matched byte for byte.
- bash scripts/install.sh --check and git diff --check passed. Model replies and client copy controls were not exercised in live sessions.

## Decisions

- 2026-12-19 User requires a usable handoff after completion and one-click copying for all commands.
- 2026-12-19 User chose self-contained pending work plus one optional recap of all covered completed tasks.
