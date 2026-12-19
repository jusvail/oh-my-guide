---
id: 20261219-lesson-capture
status: completed
queue: current
depends_on: []
paths: [releases/claude/default-guide.md, releases/claude/skills/guide/SKILL.md, releases/claude/skills/task/SKILL.md, releases/codex/skills/oh-my-guide/references/*.md, scripts/tasks.py, releases/claude/skills/guide/scripts/tasks.py, releases/codex/skills/oh-my-guide/scripts/tasks.py, README.md]
created: 2026-12-19
updated: 2026-12-19
verified: 2026-12-19
---
# Goal

Corrections and failed approaches become project instructions the user approved, and each kind of long-lived knowledge
has one home that both runtimes read. From `20261219-agentic-practice-review` proposal 4 (user, 2026-12-19).

## Acceptance

1. At a task's finish (Claude `/task`, Codex task route), when the user corrected the work or an approach failed for a
   reason likely to recur, the executor proposes at most one instruction line (rule and reason) for the governing
   topic, asks with the question tool, and writes it only on yes. In a Claude multi-id run, each subagent puts its
   proposal in its final report and the orchestrator asks once at the end.
2. Long-lived project knowledge has one home, the project instructions (`docs/instructions/` when present, else the
   project's AGENTS.md or CLAUDE.md), written with the user's approval:
   - `tasks.py` no longer creates `.tasks/context.md`, and neither release names it; existing files stay untouched.
   - The Claude block says project knowledge that should outlive the session goes to those instructions, not Claude's
     auto memory, which keeps the user's personal preferences. Codex `core.md` states the same home.
3. The Codex release passes `install.sh --check` and installs under `.tmp/`; the three `tasks.py` copies stay
   byte-identical.

## Design

Facts (2026-12-19):
- `.tasks/context.md` is created by `tasks.py new` (line 359); no rule in either release says when to read it.
  Sizes: vectori-island 113,723 B (mostly a "Generation parameters" table whose values it says live once in
  `game/content/world/world.tres`, plus a rule that a value changes only on the user's request), vectori-vps 2,078,
  ErrantAnt 1,571, the rest under 300.
- ErrantAnt, ErrantCat, VUI.Avalonia, and vectori-vps have `docs/instructions/`; both releases read its index and the
  governing topics.
- Claude Code auto memory is on (per-project memory dirs under `~/.claude/projects/`); Codex cannot read it directly.
  Codex 0.179.0 lists `external_agent_memory_import` as stable and on. Its binary's import prompt (checked 2026-12-19)
  reads each Claude project's memory directory (`MEMORY.md` first, other `*.md` as detail, scoped by a `scope.json`
  cwd) into Codex's own memory pipeline as "source material, not authoritative instructions": a copy Codex treats as
  non-binding, not a shared store, so it does not change the decision.

Where `context.md` is named today: `tasks.py` lines 359-360 (all three copies); Claude Guide "Stay in design" ("long-term
context the user explicitly asks you to save"), records rules ("or in `context.md`"), Bookkeeping (`new` creates it);
Codex `guide.md` lines 87 and 100 and its "Long-term context and instruction files" sentence. Execution also checks
what Codex's `external_agent_memory_import` reads; it does not change the decision, which puts knowledge in the
repository where both runtimes and git see it.

## Scope

Claude block, Guide, Task; Codex `core.md`, `guide.md`, `task.md`; the three `tasks.py` copies; README if it names
these. Moving an existing project's `context.md` (vectori-island's 114 KB holds a parameter rule) is separate work in
that project.

## Execution slices

- [x] Lesson proposal at finish, both releases (Claude Task Finish step 4 plus the Several-tasks prompt and closing
      round; Codex `task.md` Task execution step 6, asked before archiving so `tasks.py commit` stages the line).
- [x] One home: drop `context.md` from `tasks.py` and both releases; auto-memory paragraph in the Claude block; Codex
      `core.md` home bullet.
- [x] README bullet; checks.

## Current state

Done and verified. Follow-up for the user: vectori-island's `context.md` rules belong in its instructions.

## Validation

- `bash scripts/install.sh --check`; `cmp` on `tasks.py` copies; isolated installs under `.tmp/`; `tasks.py new` in a
  scratch repo creates no `context.md`; `grep context.md releases` finds nothing.
- Acceptance 1: one Claude `/task` run in a scratch repo where the prompt corrects the work once; the finish proposes
  one line. Codex: read the changed text.

Results (2026-12-19): `install.sh --check` valid; the three `tasks.py` copies and both isolated installs' copies are
byte-identical; `tasks.py new` in a scratch repo created only the task and the index; `grep context.md` over
`releases`, `scripts`, `README.md`, and both `.tmp/` installs finds nothing; the installed Claude block carries the
auto-memory paragraph. Claude run (`claude -p`, sonnet, the `.tmp/` install's Task text, prompt with one correction):
the first run proposed exactly one `AGENTS.md` line with rule and reason and did not write it, but archived before
asking, so step 4 now says to archive only after the answer (as Codex already did); the rerun proposed the same single
line, left the task `active` awaiting the answer, and wrote nothing. Codex `task.md` step 6 and `core.md` read
against Acceptance 1 and 2.

## Decisions

- 2026-12-19: User picked this direction; it must not break Codex.
- 2026-12-19: Long-lived project knowledge lives only in the project instructions; `context.md` is retired from the
  package and Claude's auto memory keeps personal preferences (user, recommended option).
