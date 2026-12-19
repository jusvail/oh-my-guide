---
id: 20261219-remove-fresh-review
status: completed
queue: current
depends_on: []
paths: [AGENTS.md, README.md, releases/claude/skills/guide/SKILL.md, releases/claude/skills/task/SKILL.md, releases/codex/skills/oh-my-guide/SKILL.md, releases/codex/skills/oh-my-guide/references/guide.md, releases/codex/skills/oh-my-guide/references/task.md]
created: 2026-12-19
updated: 2026-12-19
verified: 2026-12-19
---
# Goal

Remove built-in fresh review from both releases while retaining self-review and validation.

## Acceptance

- Neither release plans, launches or requires an independent reviewer. Both retain executor self-review, regression fixes, acceptance validation and user review where requested.
- Public and contributor documentation match the workflow. Existing multi-task execution stays intact.
- Evaluate instruction reuse, archive reads and record maintenance, and instruction length without implementing those optimizations.

## Design

Remove the planning and execution rules introduced by 20261219-fresh-review and the Codex exception. Renumber Claude finish steps and callers. Retain normal task validation and self-review. No replacement trigger, setting or review command.

## Scope

Only the seven listed package and documentation paths plus this task. No user installation, unrelated workflow changes or history edits.

## Execution slices

- [x] Remove the built-in workflow in both releases, align documentation, verify both packages and report the optimization assessment.

## Current state

Completed the seven scoped edits and isolated checks. Global installations remain unchanged. No optimization changes were made.

## Validation

- Reviewed the diff and searched both packages and current docs. No independent reviewer references remain. Claude Finish steps 3 and 5 have matching callers. Both executors retain self-review, regression fixes, validation and user review.
- bash scripts/install.sh --check and git diff --check passed. Isolated installs under .tmp/ matched both Skill trees apart from manifests. Removed scratch files. No live model runs.
- Rechecked the earlier local Codex sample through 04:36 on 2026-12-19. Of 74 exact Skill document matches, 29 came from independent reviewers. Of the other 45, seven repeated within a session without an intervening recorded compaction. The archive path and show command sample contained 23 exact full archive matches and no such repeat. Matches describe tool output, not quota or semantic necessity.
- Recommend clarifying same-context reuse at entry and preferring existing section reads for targeted questions. Keep material updates, batch boundaries and required recovery reads. Defer broader wording reductions.

## Decisions

2026-12-19: User chose full removal on both runtimes, preserving self-review and necessary verification. The three remaining cost proposals are assessment only. User authorized execution with Run now.
