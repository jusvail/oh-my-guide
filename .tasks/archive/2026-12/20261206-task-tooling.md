---
id: 20261206-task-tooling
status: completed
queue: current
depends_on: [20261201-candidates-skill]
created: 2026-12-06
updated: 2026-12-06
---
# Goal

Task bookkeeping done by one deterministic tool instead of hand edits, so many tasks and parallel sessions stay
consistent, the latest state is read in one step, and the skills keep only the judgment parts. Evidence (ErrantAnt,
2026-12-06): its hand-edited `.tasks/index.md` was emptied to 0 bytes by concurrent sessions several times and had grown
to 91 KB with 334 finished rows; status flips, archive moves and index rows took `sed`/`git mv` work in most turns;
committing beside another session's uncommitted edits needed `git hash-object` tricks; tasks waiting only on the user sat
in "active"; superseded task text and an October context file were read as current.

## Acceptance

- A stdlib Python 3 script (`tasks`, shipped in both releases) reads the task files' frontmatter, the files staying the
  only record (no SQLite or other second copy; a cache only if a later need is measured):
  - `tasks index` writes `.tasks/index.md` (open tasks only, by queue and status, one short row each) atomically
    (temporary file, then rename); any session may run it at any time with the same result; nobody edits the index by
    hand.
  - `tasks brief` prints the active and ready tasks' Current state and everything awaiting the user, within about
    1–2 KB; `tasks list`, `tasks show <id> [section]`, `tasks find <text>` (archive included).
  - `tasks new <slug>`, `tasks set <id> <status>`, `tasks archive <id>` own frontmatter, dates, the move and the index.
  - `tasks waiting` lists the tasks with `awaiting:` (user or a task id) and its note.
  - `tasks plan` lists ready tasks whose `paths:` overlap neither each other nor the uncommitted files.
  - `tasks commit <id>` stages exactly the paths that became dirty since the task went active (the dirty set noted then,
    in gitignored `.tasks/runtime/`), plus its task file and the index; it never commits by itself unless the route
    already authorizes a commit.
  - `tasks doctor` flags files over the size budget, a Current state over about 10 lines, `verified:` dates past a
    threshold, active tasks with no recent update, and index drift.
- Task frontmatter gains `paths:` (expected globs, from Scope), `awaiting:` with `awaiting_note:`, and `verified:` for
  facts from outside the repository; a task awaiting the user leaves the active list.
- Guide and Task call the script for every state change and read `tasks brief` first at a new objective, after
  compaction or `/clear`; their text drops the mechanics it replaces. Guide gains the records rules: one home per fact,
  rewrite instead of append, a short Current state, external facts dated, outdated records corrected where they live.
- A parallel route runs ready tasks with disjoint `paths` in subagents in their own git worktrees, at most a per-project
  number at once (e.g. 2 building on a small host); each commits on its branch, and the route merges them back one at a
  time and runs the combined checks. Overlapping tasks fall back to today's wait-until-free rule. Advisory only: no locks
  or runtime owners.
- Opt-in Claude Code SessionStart hook (`install.sh --claude --session-brief`): runs `tasks brief` on startup, resume,
  clear and compact, printing nothing outside a repository with `.tasks/`. Codex: its bootstrap tells the agent to run
  `tasks brief` first (no equivalent hook assumed).
- Both releases stay equivalent in effect; `install.sh --check` validates the script and the hook option.

## Design

- One script, `scripts/tasks.py` canonical, copied byte-identical into both releases as `templates/task.md` is; skills
  reference it through their own directory variable.
- Frontmatter parsing is the existing simple `key: value` header (lists as `[a, b]`), no YAML dependency.
- The index format becomes one table (Task, Status, Queue, Goal) generated from frontmatter plus each task's first Goal
  sentence or a `goal:` field (shorter, ≤ ~100 characters).
- The parallel route extends autopilot's machinery (fresh foreground subagents, per-item commits) with worktree
  isolation and `tasks plan`; whether it is a mode of `/autopilot` or a new command is the executor's choice, recorded.
- `AGENTS.md` is updated: the script and the opt-in hook are allowed; the "no execution lock, checkpoint, runtime owner"
  rule stays, the noted dirty set being a commit aid, not a lock.

## Scope

`scripts/tasks.py`, `releases/claude/skills/{guide,task,autopilot}`, `releases/codex/skills/oh-my-guide/` (references,
bootstrap), `templates/task.md`, `scripts/install.sh`, `README.md`, `AGENTS.md`. Not: migrating existing projects'
indexes beyond running `tasks index` once in each.

## Execution slices

- [x] Tracer: `index`, `brief`, `list` (`scripts/tasks.py`, stdlib, 467 lines), on a copy of ErrantAnt's `.tasks/`.
- [x] The script's other commands: `show`, `find`, `new`, `set` (with `--awaiting`), `archive`, `waiting`, `plan`,
  `commit`, `doctor`; the `goal`, `paths`, `awaiting`, `awaiting_note` and `verified` frontmatter fields.
- [x] Guide and Task rewritten to use the script, with the records rules.
- [x] SessionStart hook option in `install.sh` and the Codex bootstrap line.
- [x] The parallel route (`/autopilot parallel`) on `plan` and `commit` with worktrees and the concurrency cap.
- [x] The script copied into both releases; README and AGENTS.md.
- [x] Validation of the hook, the parallel mechanics and the script changes.

## Current state

Completed 2026-12-06, uncommitted and not installed: the script in both releases, Guide/Task/Autopilot and the Codex
references on it, `/autopilot parallel`, the `--session-brief` hook, README and AGENTS. Installing into the home
directory and committing are the user's to ask for.

## Validation

Done 2026-12-06 (the script; copies under `.tmp/`, removed after):
- Index on a copy of ErrantAnt's `.tasks/` (367 files): 0.08 s; its 27 rows are exactly the open task files, each status
  matching the frontmatter.
- Concurrency: 5 rounds of 20 simultaneous `index` runs (the open set changing between rounds) against a reader: 190,300
  reads, none empty or partial; no temporary file left; `index --check` current after.
- `brief`: every current active, ready and blocked task listed (13) plus state lines while the budget lasts, 1,981 bytes;
  nothing printed outside a ledger.
- Scratch git repository: `new` ×3, `set ready` with `paths`; `plan` put the disjoint two side by side and held the
  third for overlapping `src/a.txt`; `set active` noted the dirty set, and `commit -m` staged and committed exactly the
  task's file, the index and its own changes (a file dirty before stayed out; `.tasks/runtime/` ignored after the first
  run committed its note, fixed); `--awaiting user` showed in `waiting` and `brief`; `archive` moved it (git mv) and the
  index dropped it; `doctor` clean there, and on the ErrantAnt copy it listed seven tasks over 8 KB and two Current
  states over 10 lines.

Done 2026-12-06 (the rest; `.tmp/`, removed after):
- Parallel mechanics, scratch repository: three ready tasks (`alpha` and `gamma` on `src/a.txt`, `beta` on `docs/*`);
  `plan` put alpha and beta side by side and held gamma for the overlap; after the preparation commit, alpha and beta ran
  in two git worktrees, each `set active`, edit, `archive`, `commit -m` on its branch (worktree clean after); merged one
  at a time, the second conflicting only in `.tasks/index.md`, resolved by `tasks.py index`; worktrees and branches
  removed; tree clean, index current, and `plan` then listed gamma. This found and fixed a bug: `commit` after
  archiving a tracked task re-added the staged rename source and failed. Not exercised: a live `/autopilot parallel`
  run, where the Agent tool's `isolation: "worktree"` makes the worktrees.
- Script changes: `--awaiting user` moved the task out of the brief's list into "Awaiting the user", the index showed
  `awaiting user`, the next `set` cleared it; `new` created `context.md`; `brief` from `/` printed 0 bytes; `doctor`
  clean on this repository.
- Hook: `--claude --session-brief` into `.tmp/claude` added one SessionStart entry beside an existing one, keeping the
  other settings; a rerun kept one; a plain `--claude` removed only it; `--codex --session-brief` is refused. A real
  `claude -p` run in this repository with that hook (via `--settings`) received
  `SessionStart:startup hook success: Open tasks (.tasks/, ...)` with this task's line.
- `bash scripts/install.sh --check` passes and fails when a release copy differs (seen before re-copying after the fix)
  or the Codex bootstrap lacks `tasks.py brief`; the Codex install under `.tmp/` carried the identical script and the
  bootstrap line.

## Decisions

- 2026-12-06: the user adopted the proposal: markdown task files stay the record with a stdlib Python `tasks` tool doing
  the bookkeeping (no SQLite as the record), a derived index of open tasks, `brief` for quick recovery, `paths`-based
  parallel execution in worktrees, per-task commits, `doctor`, and the opt-in SessionStart hook printing `tasks brief`.
- 2026-12-06 (executor's choices the design left open): the parallel route is a mode, `/autopilot parallel`, reusing
  autopilot's authority, subagents and per-item commits rather than a new command; its cap is the number the project's
  instructions give, else 2. It adds one commit of the prepared task files (worktrees start from the last commit), the
  merges, and removal of merged worktrees and branches. Codex `autopilot parallel` runs its items one at a time in
  `plan` order, extending the existing difference (its Skill hands no work to subagents). A plain `--claude` removes the
  hook, so the installed state follows the last command. Any status change clears `awaiting`. Claude Code's copy of the
  script lives in the Guide Skill; Task and Autopilot reach it through `${CLAUDE_SKILL_DIR}/../guide/`.
