---
id: 20261215-codex-recommended-option
status: completed
queue: current
depends_on: []
paths: [releases/codex/skills/oh-my-guide/references/core.md]
created: 2026-12-15
updated: 2026-12-15
verified: 2026-12-15
---
# Goal

Mark the first Codex choice as (Recommended) in the clickable label, like Claude.

## Acceptance

The first option visibly ends with `(Recommended)` in every discrete choice, including a
non-English conversation. Exactly one option carries the marker. The user still decides.

## Design

Extend the existing question rule in Codex core. The client already preselects the first option.
Keep free-form answers and the existing wait for an explicit response.

## Scope

Continue the [Codex dialog update](20261215-codex-guide-dialogs.md) in the source release and
the local installation. Leave the Claude release and the installer unchanged.

## Execution slices

- [x] Specify the visible marker, exercise a real dialog and refresh the local Skill.

## Current state

The reviewed Codex release is installed locally.

## Validation

On December 15, 2026, a temporary Codex app-server session loaded the isolated installation.
Its Chinese dialog emitted three options with the literal suffix only on the first label.
Submitting the first answer led to a ready task and the execution command. This checks the
option data. The client controls visual preselection. Package validation passed and the local
installation matched the source. The global instructions and Claude Guide were unchanged.

## Decisions

- 2026-12-15. The user requested the same visible recommendation as Claude. Claude's first
  option ends with the English suffix `(Recommended)`.
