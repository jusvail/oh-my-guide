---
id: 20261219-reuse-instructions
status: completed
queue: current
depends_on: []
paths: [releases/claude/default-guide.md, releases/claude/skills/guide/SKILL.md, releases/codex/default-guide.md, releases/codex/skills/oh-my-guide/SKILL.md, releases/codex/skills/oh-my-guide/references/core.md, releases/codex/skills/oh-my-guide/references/guide.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

Reuse loaded Skill instructions and read task history on demand in both releases.

## Acceptance

- Both releases keep applying the full current instructions, reusing unchanged instructions already present in the same context. Load missing, changed or incomplete instructions and newly needed routes in full. Recover after context loss.
- For targeted historical lookups use relevant search matches and sections. Read the full record when necessary or required.
- Preserve task creation, updates, state transitions, full execution and handoff reads, recovery, validation and user authority.

## Design

Clarify reuse at entry and route changes. Keep Codex whole-file loading for required references and Claude's native skill dispatch. Put the history lookup preference in shared guidance and remove competing default full-read wording. Use existing tasks.py find and show. No new state.

## Scope

Only affected instructions in the listed release files. Preserve the prior removal of fresh review and unrelated work. No bookkeeping changes, general text compression, installation into user directories or Git history changes.

## Execution slices

- [x] Align instruction reuse and targeted history lookups across both releases and verify package and read behavior.

## Current state

Completed the six scoped instruction edits. The existing uncommitted removal of independent review remains intact. No scripts, task templates or global installations changed.

## Validation

- Reviewed both entry points and route transitions against the pre-edit worktree. Required instructions load in full when absent, incomplete or changed. Existing execution, recovery, handoff, archive recap and maintenance requirements remain intact.
- bash scripts/install.sh --check and git diff --check passed. Isolated installs under .tmp/ matched their release trees and default blocks. Removed scratch installations.
- Both installed tools returned the open task in brief, found the prior archive, returned its exact Current state section (128 characters), and reproduced the complete record (2,917 characters). No live model or quota measurement.

## Decisions

2026-12-19: User selected both optimizations for both runtimes and retained all task maintenance. User authorized execution with Run now.
