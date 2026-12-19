---
id: 20261219-remove-handoff-guard
status: completed
queue: current
depends_on: []
paths: [scripts/install.sh, scripts/context.py, releases/claude/skills/guide/scripts/context.py, releases/codex/skills/oh-my-guide/scripts/context.py, AGENTS.md, README.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

Remove Handoff Guard from both packages while preserving manual handoff.

## Acceptance

- Neither runtime ships the context helper, offers a warning or blocks compaction. The removed install option fails before modifying either target.
- Manual handoff, context recovery, task maintenance, and the optional Claude SessionStart brief remain available.
- Upgrades remove obsolete managed files and their exact installer-owned hooks without changing unrelated configuration or the other runtime.

## Design

Remove the feature in the installer, release file lists, checks, source and both Skill payloads. Keep the existing manifest mechanism for obsolete files. Only when upgrading a manifest that lists the old helper, remove its exact generated commands before deleting it. Do not add a compatibility flag. Align the contributor instructions and README. Manual handoff has no code dependency on the helper.

## Scope

Only the listed repository paths and this record. Preserve historical archives, manual Skill text and user settings. The user separately authorized both global updates, a commit and a push to main.

## Execution slices

- [x] Remove the feature from the shared installer and both releases together, align docs, and verify clean installs and upgrades.

## Current state

Complete. Removed the source helper and both release copies, updated the installer, README and contributor instructions. Only upgrade cleanup recognizes the retired commands. Updated both global installations.

## Validation

- bash -n scripts/install.sh, bash scripts/install.sh --check and git diff --check passed.
- Exercised clean installs and upgrades from 4ada12c under .tmp/ with warnings enabled, disabled, and mixed with personal commands. Both targets rejected the former options without writes. The installer removed owned commands and scripts, kept personal status lines, hooks and instructions, and left the other runtime untouched. Repeat installs were stable. Claude brief opt-in and removal passed.
- Installed files matched both release trees. Compared manual handoff instructions and task tools with the prior version. No live model session was run. Scratch files removed.
- 2026-12-19: Verified all 19 managed files across the global installations against the release trees. Both retired scripts were absent, both manual handoff entries remained, and global instructions and configuration were byte-identical to their pre-install versions.

## Decisions

2026-12-19: User requested complete repository removal in both runtimes and retention of manual handoff. User approved execution with upgrade-only cleanup of old commands.
