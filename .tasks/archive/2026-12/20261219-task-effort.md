---
id: 20261219-task-effort
status: completed
queue: current
depends_on: []
paths: [releases/claude/skills/task/SKILL.md, README.md, AGENTS.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

A single `/task` runs at high effort, as multi-id task subagents already do, because design settled the hard choices
and most execution turns are builds and checks. From `20261219-agentic-practice-review` proposal 5 (user, 2026-12-19).

## Acceptance

1. A Claude Code `/task` invocation runs its work at `high` effort, whatever the session's level; multi-id runs keep
   their `effort: "high"` subagents.
2. Codex is unchanged: no Codex file changes, and its install still passes `install.sh --check`. AGENTS.md's
   deliberate-difference sentence and README state that Claude `/task` runs at high effort.

## Design

Facts (2026-12-19): global `effortLevel: xhigh`. Third-party guides report an `effort` field in Skill frontmatter
that, on a skill without `context: fork`, applies to the main conversation, with a possible cache-miss turn on
invocation; not yet confirmed for Claude Code 2.1.353, and whether it outlasts the `/task` turn is unknown.

Design (agent): add `effort: high` to the Task Skill's frontmatter. The tracer slice confirms the field takes effect
and whether it persists after the turn; if it persists, report that before going on.

Dropped (agent): routing broad design searches to Explore. Claude Code's Agent tool already directs broad sweeps to
Explore, and AGENTS.md says not to restate built-in behavior.

## Scope

Claude Task frontmatter, README, AGENTS.md. No Codex file.

## Execution slices

- [x] Tracer: install under `.tmp/`, run `/task` in a scratch repo, read the effort from the transcript, then check
      the next turn's effort.
- [x] README and AGENTS.md; checks.

## Current state

Done. `effort: high` added to the Task Skill frontmatter; AGENTS.md and README state that Claude `/task` runs at high
effort. The field takes effect and does not outlast the `/task` turn.

## Validation

- `bash scripts/install.sh --check`; isolated Claude install under `.tmp/` matches its source; `git diff --stat`
  shows no Codex file.
- Acceptance 1: the tracer's transcript.

Results (2026-12-19, Claude Code 2.1.353, global `effortLevel: xhigh`):

- Tracer: scratch git repo under `.tmp/tracer` with a ready task and a project-level copy of the edited Task Skill
  named `taskprobe` (the personal `task` Skill would shadow a project one of the same name; frontmatter otherwise
  identical). A headless stream-json session sent `/taskprobe <id>`, waited for its result, then sent a plain question.
  Transcript: every assistant message of the skill turn has `effort`/`perTurnEffort: high`; the next turn's message
  has `xhigh`, the session level, so the override is per-turn and does not persist. Multi-id runs keep the unchanged
  `effort: "high"` Agent calls.
- `bash scripts/install.sh --check`: package valid (10 Claude Code Skills, one Codex Skill). Isolated
  `OH_MY_GUIDE_CLAUDE_DIR=.tmp/claude` install: `diff -r` of the Task Skill against its source is empty.
  `git diff --stat`: only the Task Skill, README.md, AGENTS.md, and `.tasks/` changed; no Codex file.
- Scratch `.tmp/` and the tracer's session transcripts under `~/.claude/projects/` were removed.

## Decisions

- 2026-12-19: User picked this direction; it must not break Codex.
