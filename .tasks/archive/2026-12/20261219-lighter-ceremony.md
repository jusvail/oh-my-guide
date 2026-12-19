---
id: 20261219-lighter-ceremony
status: completed
queue: current
depends_on: []
paths: [releases/claude/default-guide.md, releases/claude/skills/guide/SKILL.md, releases/claude/skills/task/SKILL.md, releases/codex/default-guide.md, releases/codex/skills/oh-my-guide/references/*.md, README.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

Guide's overhead shrinks with the work: rounds of one objective stay in one task, and independent questions are asked
together. From `20261219-agentic-practice-review` proposal 1 (user, 2026-12-19).

## Acceptance

1. An objective the user judges by reacting to results (listening, look, feel) keeps one task across rounds: its
   acceptance names the user's approval, so between rounds the task stays `active` awaiting the user's review instead
   of being archived, and each reaction becomes a round in that task, not a new task.
2. A reaction during such an active task that stays inside its goal and needs no new user-owned choice runs the next
   round at once under the same `/task` authority and is recorded as a round; a reaction that changes the goal or
   scope returns the task to design.
3. When a ready task has a single execution slice, Guide's hand-off asks Run now / Not yet with the question tool. Run
   now is the plain instruction to execute that task, so it runs in this session (Claude: Guide reads the Task Skill,
   at the session's effort); Not yet prints the task command. Larger tasks keep printing the task command, so they
   start in a fresh context (and, in Claude Code, at `/task`'s effort).
4. Guide asks first the question whose answer changes the most; questions that depend neither on it nor on each other
   go in the same question call, up to the tool's limit, and dependent ones wait. Each answer reaches the task before
   the next call.
5. Codex: the same behaviors in Codex's wording; the Codex release still passes `install.sh --check`, installs under
   `.tmp/`, and changes only in the files Scope names.

## Design

Facts (2026-12-19):
- vectori-island 2026-12-16/17 archived 12 tasks under 1.2 KB, each one step of an audio audition or delivery loop
  (`20261217-harbor-chip-quiet`, `-chip-only`, `-chip-null`, `-chip-full-levels` on one day).
- The rule "new requirements for the same objective go into its existing task" already exists (Claude Guide "Keep the
  task current"; Codex `guide.md` "Resolve the design"), but each step arrived after the previous task was archived, so
  it read as a new objective. Task's Finish step 4 (Codex `task.md` "Pending evidence") already keeps a task `active
  --awaiting user` for explicitly required subjective review.
- Claude AskUserQuestion takes 1-4 questions per call. Codex `request_user_input` has paging, so likely several
  (limit unverified); Codex `exec` mode does not support it.

Proposal (agent):
- Guide writes the user's approval into acceptance for reaction-judged objectives, so the existing pending-review path
  keeps the task open between rounds. No new status or `tasks.py` command.
- Claude Guide "Decide or ask" and Codex `core.md` "Resolve decisions within authority" replace "one question at a time"
  with the dependency rule in Acceptance 4.

Acceptance 2 touches the authority sentences in both default-guide blocks, Claude Task's Execute section, and Codex
`core.md` (execution authority) and `task.md` (Pending evidence).

Acceptance 3 touches Claude Guide "Hand off" and Codex `guide.md` "Hand off explicit execution"; the Run now option
carries the `(Recommended)` label convention in both.

## Scope

Claude: `default-guide.md`, Guide, Task. Codex: `default-guide.md`,
`core.md`, `guide.md`, `task.md`. README where it describes these behaviors. No `tasks.py` or template change.

## Execution slices

- [x] Claude text for Acceptance 1-4 (block, Guide, Task).
- [x] Codex text for the same.
- [x] README; checks.

## Current state

Done 2026-12-19: Claude block, Guide (description, Keep the task current, Decide or ask, Shape the design, Hand off),
Task (Execute rounds bullet, Finish step 4); Codex block, `core.md`, `guide.md`, `task.md` (Pending evidence); README
"How it works". All validation below passed.

## Validation

- `bash scripts/install.sh --check`; isolated Claude and Codex installs under `.tmp/` match their sources.
- Acceptance 1-2: one Guide run per runtime in a scratch repo under `.tmp/` with a two-round audition-like objective;
  the second round lands in the first task.
- Acceptance 3-4: read the changed text in both releases (Codex `exec` cannot use the question tool); one Claude
  Guide run on a single-slice objective shows the Run now choice.

Results, 2026-12-19:

- Package: `install.sh --check` passes; isolated `--claude` and `--codex` installs under `.tmp/` match their sources
  (Skills, both marked blocks). `git diff` touches only the Scope files; Codex changes stay in its block and three
  references. `.tmp/` removed.
- Claude (2.1.353, `claude-opus-5-5`; scratch repo with the new Guide and Task as project Skills `guide-next` and
  `task-next` and the new block as its `CLAUDE.md`): a "chime too loud, I'll judge by listening" objective got one task
  whose acceptance names the user's approval; after "run it now" it ended `active` awaiting the listening review; a
  reaction in a fresh `claude -p` session ("still a bit too loud, and harsh") ran round 2 in the same task and left it
  awaiting review again. Headless `-p` has no AskUserQuestion, so the hand-off there asked Run now in text; an
  interactive run (tmux) on a single-slice README objective showed the AskUserQuestion dialog "Run now (Recommended) /
  Not yet", and Not yet printed `/task <id>`.
- Codex (0.179.0, `codex exec`, hooks disabled, `HOME` at a scratch install, real `CODEX_HOME` for auth, so its old
  global block was also loaded): the same objective got one task with the user's approval in acceptance; the hand-off
  offered `Run now (Recommended)` / `Not yet` in the reply (exec has no question tool); "Run now." ran round 1 and left
  the task `active` awaiting review. A fresh-session reaction ("too loud, and harsh") landed in the same task; since its
  Scope preserved the tone, it returned the task to `designing` with the question (the scope-change branch), and the
  answer "Lower volume only." ran round 2 at once in that task, again awaiting review.
- Acceptance 4: read in both releases (Claude Guide "Decide or ask", Codex `core.md`); no run exercised multi-question
  calls. Side effects outside the repo: the runs' transcripts in Claude's and Codex's own history, and the scratch
  folder's trust entry in Claude's user config.

## Decisions

- 2026-12-19: User picked this direction; it must not break Codex.
- 2026-12-19: A reaction during an active review task runs the next round under the same `/task` when it stays inside
  the goal and needs no new user-owned choice; otherwise back to design (user, recommended option).
- 2026-12-19: A ready single-slice task is handed off with a Run now / Not yet choice; larger tasks keep the printed
  command (user, recommended option).
