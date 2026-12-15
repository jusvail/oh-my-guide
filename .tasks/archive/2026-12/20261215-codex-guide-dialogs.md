---
id: 20261215-codex-guide-dialogs
status: completed
queue: current
depends_on: []
paths: [releases/codex/skills/oh-my-guide/references/core.md, releases/codex/skills/oh-my-guide/references/guide.md]
created: 2026-12-15
updated: 2026-12-15
verified: 2026-12-15
---
# Goal

Carry Codex design decisions through successive choice dialogs to a ready task like Claude Guide.

## Acceptance

- Present one material decision at a time in a native question dialog when available. Give the
  recommendation first and explain its tradeoff. Support a free-form answer.
- Deliver each decision marked as waiting. Keep the conversation open when the host supports it.
  Record replies before the next question, including corrections or additions during discussion.
- Automatically hand off a ready task with a short summary and the Codex command. Preserve explicit
  execution authority, delegation, pause, answer-only requests and legitimate review waits.

## Design

Core owns how to ask, including async dispatch, input waiting and fallback. Guide owns progress from
the first design input through handoff. Replace the competing turn-ending rule. Keep the current
task as the only record. Use the existing question and wait tools, with no new integration.

## Scope

Codex release instructions and the approved local Codex installation. Include the
[December 14 changes](20261214-codex-initiative.md) in the same release. Preserve the Claude
release, shared scripts, installer and unrelated settings.

## Execution slices

- [x] Revise the decision and handoff rules.
- [x] Validate both release packages and exercise the Codex flow in a scratch project.
- [x] Install and verify the approved local Codex release.

## Current state

Implemented, validated and installed locally. The source package matches the installed Skill.

## Validation

December 15, 2026. The working-release comparison showed changes only in the two planned Codex
references. Git whitespace and installer checks passed. The isolated install matched the release.

An ephemeral Codex 0.177.4 app-server session loaded the scratch bootstrap and Skill. With two
open CSV export choices it emitted two separate structured option lists in one turn. Free-text
steering interrupted the waits. The first choice and added column order were in the task before
the second question. The second answer produced ready in the task and index, cleared the wait,
and returned the command without a status prompt. Reversing the first choice reopened the same
task. A side question and filename requirement preserved the pending dialog without duplicating
it. The answer restored ready. A later fixed encoding requirement kept the current handoff.
The scratch project's only original file retained its digest. Scratch files were removed.

This observed protocol events and task files, not desktop rendering. The sample described a
feature without its application source. It exercised interaction only. Hosts lacking a question
tool or an interruptible wait were reviewed in the text only.

The local installer completed at 05:25 EST. All seven files matched the release and the manifest
listed them. The global Codex instructions, Codex configuration, Claude instructions and Claude
Guide were byte-identical to their pre-install versions.

## Decisions

- 2026-12-15. Align Codex design interaction with Claude Guide and retain Codex command spelling.
  The user authorized starting directly.
- 2026-12-15. The user explicitly selected installation on this machine after validation.
- 2026-12-15. The user requested a commit and push in the oh-my-guide repository.
