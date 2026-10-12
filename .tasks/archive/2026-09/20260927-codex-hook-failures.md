---
id: 20260927-codex-hook-failures
status: completed
queue: current
depends_on: []
created: 2026-09-27
updated: 2026-09-27
---

# Goal

Determine whether oh-my-guide installed the failing Codex PreToolUse/PostToolUse hooks and explain their impact.

## Acceptance

- Identify hook configuration and commands, trace package ownership, and explain failures from available runtime evidence.
- Do not modify user configuration or package source.

## Design

Read package installation code, user hook definitions, and narrowly scoped runtime logs. Distinguish verified causes from unknowns.

## Scope

Read-only investigation; only durable task bookkeeping may change in this repository.

## Execution slices

- [x] Inspect configured hooks, installation ownership, and reproduce an environment-specific failure.

## Current state

The user-level `/home/yuki/.codex/hooks.json` configures `atuin hook codex` for PreToolUse, PostToolUse, and PostToolUseFailure, matching Bash. These are Atuin command-history hooks, absent from oh-my-guide's installer and installed ownership manifest. The running Codex app-server (PID 3991 at inspection) lacks `/home/yuki/.atuin/bin` in PATH. Running the configured command with that process environment reproduces exit 127 and `/bin/sh: 1: atuin: not found`; the absolute-path command with empty stdin exits 0. This is a strong explanation for the displayed failures, although the exact 12 run records were not available in inspected logs. No global configuration or package source was changed.

## Validation

- Read the full installer and installed manifest: only Skill assets, manifest, and marked AGENTS instruction block are owned.
- Atuin version 18.23.0 exists at `/home/yuki/.atuin/bin/atuin`; interactive shell resolves it, background app-server PATH does not.
- Reproduced missing-command failure using the live app-server environment; absolute-path empty-input check succeeds. This does not validate full history capture with real hook payloads.
- Official hook documentation distinguishes failed hooks from blocking decisions (deny/block or exit 2): https://learn.chatgpt.com/docs/hooks.
- No package changes, installation, or test fixtures; package validation not required for task-only bookkeeping.

## Decisions

- User requested diagnosis, not repair or global configuration edits.
- Potential repair is to use `/home/yuki/.atuin/bin/atuin hook codex` in the user hook definitions; disabling this optional history integration is another user choice. Neither action was performed.
