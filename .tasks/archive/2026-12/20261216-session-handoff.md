---
id: 20261216-session-handoff
status: completed
queue: current
depends_on: []
paths: [releases/claude/skills/handoff/*, releases/codex/skills/oh-my-guide/*, scripts/install.sh, AGENTS.md, README.md]
verified: 2026-12-16
created: 2026-12-16
updated: 2026-12-16
---
# Goal

Add a handoff command that brings a task current so a fresh session can continue it, in Claude Code and Codex

The user's aim (their note of 2026-12-16): lower usage on long-running work without losing continuity, by keeping the
repository as the persistent memory and each session's context only as large as its current task needs.

## Acceptance

- Claude Code has a user-only `/handoff` Skill and Codex has `$oh-my-guide handoff`, with the same behavior. Neither
  needs an argument: the plain command covers a session that ran several tasks, one task, or only a discussion. A task
  id is an optional narrowing to that one task.
- Running it leaves each covered task file complete enough that a fresh session given only its id continues the work
  without the old conversation, then prints the resume command and ends the turn.
- The handoff writes no second record and adds no status: what a successor needs lives in the task file's existing
  sections.
- Handoff runs only when the user invokes it. The package adds no hook, monitor, controller, or agent-initiated
  handoff.
- `AGENTS.md` and `README.md` name the new command wherever they enumerate Skills or commands.
- `bash scripts/install.sh --check` passes, and the Claude install owns and removes the new Skill like the others.

## Design

### Verified facts (2026-12-16)

- The package already has the handoff substrate. `.tasks/` is "the only durable coordination contract" (`AGENTS.md`),
  README states there are no "checkpoints, or handoff records", the Task Skill updates `Execution slices` and
  `Current state` at batch boundaries "so compaction or `/clear` can resume from the file", and README documents
  `/clear` followed by `/task <task-id>` as the fresh-context route.
- `scripts/install.sh` lists the Claude Skills in `claude_skills` and the user-only ones in `claude_user_only`.
  `AGENTS.md` line 7 and `README.md` ("nine personal Skills", the user-only list, the two command lists) enumerate
  them. The Codex `SKILL.md` routes each explicit mode to a reference file.
- `tasks.py` reads sections by heading and names only `Current state`, which `doctor` caps at about ten lines.
- Installed Codex is `codex-cli 0.178.0`. It carries an under-development, default-off feature `token_budget` with a
  `new_context_window` tool that makes the model save a checkpoint and open a fresh context at a token threshold:
  Codex is building automatic handoff natively, which is one reason this task stays manual.

### Not verified

- Claude Code: a Skill cannot run `/clear` or replace its own session. From model knowledge, not re-checked against
  the installed 2.1.332. The design does not depend on more than this.
- Any usage saving. No handoff-versus-auto-compaction measurement exists, and this task does not make one.

### What handoff does

The handoff document is the task file. The plain command, with no argument, is the normal use and covers whatever the
session holds:

- Every open task the session worked on, however many. Tasks it completed are archived and need nothing.
- Project work or discussion that has no task yet (a `/quick` change in progress, a design or direction discussion):
  it gets a task first through `tasks.py new`, as Guide does for any objective, left `designing` unless it is already
  executable.
- Nothing durable (general questions, lookups): it says there is nothing to hand off and writes nothing.

An optional task id narrows the handoff to that one task. For each covered task:

1. Reconcile the file with the worktree: `Execution slices` ticked to match what is really done, and `Current state`
   rewritten as the recovery summary (done, open, the exact next action, and any half-finished or uncommitted edit by
   path).
2. Move what only the conversation holds into its home: user choices into `Decisions`, changed requirements into
   `Acceptance` or `Design`, and each approach that was tried and failed into `Design` with the reason it failed, since
   it is a verified fact that constrains the design. No template section is added.
3. Leave the status as it is, commit nothing, print the resume command for a fresh session (`task` with the ids of
   the executable tasks, several at once when there are several; Guide with the id for each `designing` one), and end
   the turn.

It follows Guide's records rules (one home per fact, rewrite instead of appending) by reference instead of restating
them.

### Placement

- Claude Code: a tenth Skill at `releases/claude/skills/handoff/SKILL.md`, `disable-model-invocation: true`,
  `argument-hint: "[task-id]"`, added to
  both installer arrays. It uses `tasks.py` through the Guide Skill's path, as the Task Skill does.
- Codex: an explicit `handoff` route, with the same optional id, in the one Skill's `SKILL.md`. Its rules are the
  `Session handoff` section of `references/guide.md`, next to the records rules and the `.tasks/`-only write boundary
  it relies on, rather than `references/task.md`, which covers execution. No second Skill.
- `templates/task.md` and `tasks.py` are unchanged.

## Scope

Included: `releases/claude/skills/handoff/SKILL.md` (new), `releases/codex/skills/oh-my-guide/SKILL.md` and
`references/guide.md`, `scripts/install.sh` (the two Skill arrays and whatever `--check` derives from them), `AGENTS.md` (the Skill
list), `README.md` (Skill count, user-only list, both command lists).

Excluded: any hook, settings change, monitor, controller, or wrapper script; a reminder that makes the agent propose a
handoff; a second Codex Skill or custom slash command; a new task status, template section, or handoff file; changes to
`tasks.py`; usage measurement.

## Execution slices

- [x] Claude Code: write the `/handoff` Skill and add it to `claude_skills` and `claude_user_only` in
      `scripts/install.sh`.
- [x] Codex: add the `handoff` route and its rules to the one Skill, equivalent in behavior and written in that
      release's idiom.
- [x] Update `AGENTS.md` and `README.md` where they enumerate Skills and commands.
- [x] Validate as planned and remove `.tmp/`.

## Current state

Completed 2026-12-16. Both releases carry the command; nothing is committed and nothing is installed into the real
home, so the user's own Claude Code and Codex do not have it until they run the installer.

Open: the one check execution could not perform, listed last under `Validation`.

## Validation

Results, 2026-12-16:

- Both commands exist with the same behavior: the Claude Skill and the Codex `Session handoff` section were read side
  by side against `What handoff does`; coverage, the three steps, status handling, and the finish match. Codex states
  "only on that explicit request" in text where Claude Code enforces it with `disable-model-invocation`.
- Install ownership: `bash scripts/install.sh --check` reports "10 Claude Code Skills and one Codex Skill". A `--claude`
  install under `.tmp/` wrote `skills/handoff/SKILL.md`, byte-identical to the source, and listed it in the manifest;
  a second `--claude` install over it succeeded, which exercises the remove-and-replace path for owned Skills. A
  `--codex` install under `.tmp/` produced the one Skill with the route in `SKILL.md` and the section in
  `references/guide.md`. `.tmp/` is removed.
- No second record, status, hook, or template change: `git status` shows only `AGENTS.md`, `README.md`,
  `scripts/install.sh`, the Codex `SKILL.md` and `references/guide.md`, the new Claude Skill, and `.tasks/`.
- Docs: no "nine" remains in `README.md` or `AGENTS.md`; both name the command in every Skill and command list.
- Not exercised: that a real fresh session continues from a handed-off task. An install cannot prove model behavior,
  so the user's first real use is that check: run `/handoff` mid-task, `/clear`, then `/task <id>`, and see whether the
  new session asks for anything the task file should have held.

## Decisions

- 2026-12-16: Manual handoff only. The user chose it over a manual command plus an agent reminder and over automatic
  threshold-triggered handoff with hooks and an external controller.
- 2026-12-16: In Codex the command is `$oh-my-guide handoff`, a subcommand of the one Skill. The user chose it over a
  second Skill `$handoff`. Claude Code gets `/handoff`.
- 2026-12-16: The command needs no task id. The user runs sessions with many tasks, or with discussion and no task, so
  the plain command must cover all of those; an id only narrows it.
