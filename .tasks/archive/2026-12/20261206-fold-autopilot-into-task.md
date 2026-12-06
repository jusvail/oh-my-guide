---
id: 20261206-fold-autopilot-into-task
status: completed
queue: current
depends_on: []
paths: [releases/**, scripts/**, README.md, AGENTS.md]
created: 2026-12-06
updated: 2026-12-06
---
# Goal

Running several ready tasks fits how the user actually works, and nothing asks them to judge when a separate route or
its `parallel` mode applies. The user (2026-12-06): most work is discussed with Guide into several ready tasks, then run
as `/task a`, `/task b`, `/task c` one after another, or in a second session while another session is still executing;
they rarely use `/autopilot` and cannot tell when `/autopilot parallel` would help.

## Acceptance

- `/autopilot` no longer exists in either release: no Skill, no `sessions.py`, no `parallel`, no Codex `autopilot`
  mode. `scripts/install.sh --claude` over an install that has it removes it (manifest), and `--check` passes with nine
  Claude Code Skills.
- `/task <id> [<id> ...]` with several ids runs them in the given order (a real dependency may reorder), each in a fresh
  foreground subagent at high effort, and ends with one report: per task its final status and changed paths, then what
  is blocked or awaiting the user. A task that does not complete blocks only the listed tasks that depend on it. A
  single id runs in the session exactly as today. `/task` still never commits or pushes on its own.
- Codex `task` accepts several ids the same way, running them one at a time in the current session.
- `tasks.py commit <id>` stages only the paths that became dirty while the task was active (between `set active` and
  archive), plus its task file and the index, so `/task a` then `/task b` without a commit in between gives `commit a`
  none of b's files. A path both tasks touched goes to whichever is committed first.
- `tasks.py set <id> active` warns, without refusing, when the task's `paths:` match another active task's `paths:` or
  files already uncommitted, naming them.
- Guide's delegation text names plain words as the route ("decide the rest"), no `/autopilot`. README, AGENTS.md, both
  default-Guide blocks and the Codex references carry no autopilot, `parallel`, `sessions.py` or `tasks.py plan` text.

## Design

Facts (from the committed package, `81f0b7e`):
- `/autopilot` bundled: free-text design with every choice decided; sequential items in fresh foreground subagents at
  high effort; waiting on other sessions (`sessions.py`) plus `parallel` worktrees and merges; per-item commit and push.
- Guide already supports delegation in plain words, recorded as `(delegated)`; `/task` already honors it.
- `tasks.py commit` today uses only the start-of-task dirty set (`.tasks/runtime/<id>.dirty`), so it sweeps in later
  tasks' files.
- `install.sh` removes skills recorded in the previous manifest that are no longer shipped, so dropping `autopilot`
  from `claude_skills`, `claude_user_only` and `claude_assets` removes an installed copy.
- `tasks.py plan` has no caller once autopilot `parallel` is gone.

Design:
- Claude `/task`: `$ARGUMENTS` may hold several ids. With several, this session reads none of the tasks' work itself;
  it starts each as a foreground general-purpose subagent with `effort: "high"` whose prompt is to follow
  `task/SKILL.md` for that one id and, on a user-owned choice without a recorded delegation, record the question and
  set the task `designing`/`blocked --awaiting user` instead of asking. The outcome is read from the task file, not the
  subagent's text. High effort carries over autopilot's reason: the choices were settled in design; execution is mostly
  builds and checks.
- Codex `references/task.md`: drop the Autopilot section; the task route takes several ids, one at a time.
- `tasks.py`: `archive` also writes `.tasks/runtime/<id>.done` (dirty set at the end) when a `.dirty` note exists;
  `commit` stages `(done − before) ∩ dirty-now` when `.done` exists, else today's rule, plus the ledger paths. The
  overlap helper factored from `plan` serves the `set active` warning (stderr); `plan` and its usage line go. Both
  release copies stay byte-identical.
- Delete `releases/claude/skills/autopilot/`; update `install.sh` lists, Guide (Claude `SKILL.md` and Codex
  `references/guide.md`, `core.md`), `default-guide.md` (both), Codex `SKILL.md` description and mode list, README
  (Autopilot section, skills list, runtime-difference paragraph), AGENTS.md (owned skills list, deliberate-difference
  paragraph now about multi-id `/task`: subagents in Claude Code, current session in Codex).

## Scope

The paths above. No new route, flag, lock or compatibility alias for `/autopilot`. No auto-commit anywhere.

## Execution slices

- [x] `tasks.py`: window-based `commit`, `set active` overlap warning, remove `plan`; copy to both releases.
- [x] Claude: delete autopilot, multi-id `/task`, Guide delegation text, default-guide, installer lists.
- [x] Codex: drop autopilot mode, multi-id task, guide/core/SKILL text.
- [x] README and AGENTS.md.

## Current state

Completed 2026-12-06. Multi-id `/task` in Claude Code is verified by text only; its first live run is the user's next
multi-id use.

## Validation

- Package: `install.sh --check` → "Package is valid: 9 Claude Code Skills and one Codex Skill"; the three `tasks.py`
  copies `cmp` identical.
- Install removal: committed package (`81f0b7e`, via a temporary worktree) installed into `.tmp/claude` gave 10 Skills
  including `autopilot`; the new one left 9, no `autopilot`; `grep -rli autopilot` over the scratch Claude and Codex
  installs found nothing.
- Commit window (scratch repo under `.tmp/`): a active, x edited, b started (both warnings printed: shared path x with
  active a, x already uncommitted), a archived, b active, y edited, b archived. `commit a` staged a's files (open and
  archive paths), the index and x; `commit b` staged b's files and y; the worktree ended clean. The first run exposed
  two leaks, now fixed: other tasks' ledger files entering a's window, and b's own `open/` removal being missed.
- `grep -rni 'autopilot|sessions.py|tasks.py plan'` over releases, scripts, README, AGENTS.md: no matches.
- Multi-id `/task`: text check only (Agent call with foreground, high effort, outcome from the task file, dependents
  blocked). Unverified at runtime. Observed while running this task: two `/task` lines sent in one message arrive as one
  invocation whose arguments contain the second `/task`, so the Skill ignores a stray `/task` among the IDs.

## Decisions


- 2026-12-06: Remove `/autopilot` (with `parallel`, worktrees, `sessions.py`) in both releases; `/task` accepts several ids
  and runs them in order, each in a fresh foreground subagent. Delegation stays Guide's plain-words route. (user)
- 2026-12-06: Keep commits manual; fix `tasks.py commit` attribution with an end-of-task dirty set, so tasks run
  back-to-back or in parallel sessions commit separately. (user)
- 2026-12-06: Several IDs may arrive with a stray `/task` between them (two queued lines sent as one message); it is
  ignored rather than treated as an ID. (local detail)
