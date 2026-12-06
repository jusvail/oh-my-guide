# oh-my-guide

A project-independent workflow for Claude Code and Codex. Guide actively turns project thoughts into continuously updated,
instruction-aware tasks; execution completes an explicitly confirmed ready task. Natural language is sufficient.

## Request routing

- Pure general-knowledge questions and read-only lookups receive direct answers without task writes.
- Any distinct project design, change, investigation, or direction objective enters Guide and creates or updates a task;
  initial implementation wording does not bypass design ownership.
- Guide asks one highest-impact material product/design question at a time and updates the task before advancing. Agents
  decide ordinary coding details from applicable instructions, repository evidence, and engineering judgment.
- A ready task executes after its task command or an unambiguous natural-language instruction naming that task. Vague
  assent does not authorize implementation. Explicit quick/task/reduce/autopilot/utility modes retain their stated direct authority.
- Specific utility requests authorize only their named effects: a commit request does not imply a push.

At a new objective, context loss, or scope/instruction change, Guide and execution read applicable loaded/repository
instructions and the project instruction index plus affected topics when present. They reuse unchanged instructions,
apply instruction priority, and never ask the user to restate an available rule. Only unresolved material product,
architecture, scope, compatibility, or user-visible tradeoffs require a user decision.

## Durable work

`.tasks/` is the only durable ledger, shared by both runtimes. Create a task as soon as a distinct project design, change,
investigation, or direction objective appears, not only when cross-session recovery becomes necessary. Pure general
knowledge, read-only lookups, and explicit quick work are the bounded exceptions. There are no execution locks, runtime
owners, checkpoints, or handoff records.

A task at `.tasks/open/YYYYMMDD-short-slug.md` records Goal, Acceptance, Design, Scope, Execution slices, Current state,
Validation, and concise Decisions. Status is designing, ready, active, or blocked; queue is independently current or
deferred. Terminal tasks move to `.tasks/archive/YYYY-MM/`. The frontmatter can also carry `goal:` (the index line),
`paths:` (the globs the task expects to change), `awaiting:` with `awaiting_note:` (the user or a task it waits on), and
`verified:` (when its outside facts were last checked).

The task files are the only record; `tasks.py` (stdlib Python 3, shipped in both releases) does the bookkeeping, so many
tasks and concurrent sessions stay consistent and nobody edits the index by hand:

- `index` regenerates `.tasks/index.md`, one table row per open task, atomically, so any session may run it at any time.
- `brief` prints the active, ready, and blocked tasks with their Current state, and what awaits the user, in about 2 KB.
  Guide and execution read it first at a new objective and after compaction or `/clear`.
- `list`, `show <id> [section]`, `find <text>` (archive included), and `waiting` read.
- `new <slug>`, `set <id> <status> [--awaiting user|<task-id> note]`, and `archive <id>` own the frontmatter, dates, the
  archive move, and the index. A task awaiting the user leaves the active list.
- `plan` lists the ready tasks whose `paths` overlap neither each other nor uncommitted files.
- `commit <id> [-m message]` stages the paths that became dirty since the task went active, its file, and the index; the
  dirty set it notes in gitignored `.tasks/runtime/` is a commit aid, not a lock. It commits only with `-m`, which a
  route uses only when it already has commit authority.
- `doctor` flags oversized tasks, a Current state over about ten lines, old `verified:` dates, stale active tasks, and
  index drift.

Apply every material discussion change to the affected task in the same turn before asking the next question. Records
follow a few rules: one home per fact, rewrite instead of append, a Current state of about ten lines, outside facts
dated, and an outdated record corrected where it lives. Context and instruction saves still require an explicit request;
reading status alone does not rewrite it.

Mark a task ready only when acceptance, material design, scope, slices, and validation are executable without guessing a
user-owned choice. Guide then presents `/task <id>` in Claude Code or `$oh-my-guide task <id>` in Codex; that command or a
clear instruction to execute the identified ready task is the single confirmation handoff.

## Bounded execution and validation

Read applicable instructions before decisions and affected edits, reuse unchanged context, and check affected worktree
changes. Do not require full repository inventories or instruction rescans for every message.

Prefer verified reuse and local simplification. Mandated components are binding. Ordinary changes do not require a
reduction-method checklist. Tests and optional work follow the accepted task and project instructions.

When a new feature crosses meaningful boundaries or carries solution-changing integration risk, its first execution slice
is the thinnest retained production-intent path from a real input through actual owners to an observable result. The task
states the risk proved and breadth deferred; execution validates that boundary before expanding it. Local low-risk changes
do not acquire this tracer-slice ritual, and a disposable spike remains separate.

Explicit reduce authorizes internal architecture redesign within its scope while preserving required behavior,
public/data contracts, lifecycle semantics, integrations, and mandated components. State acceptance and coverage before
editing. Use tracing, omission experiments, or failure reduction only when useful. Stop after that coverage and acceptance
are satisfied and introduced regressions are resolved; additional opportunities become suggestions unless broader
exploration was requested. Report real coverage and verification limits without claiming global minimality.

Guide writes Validation as a per-condition evidence plan: each changed flow is exercised once, and variants that share
its code path (themes, locales, roles, times of day) get one exercised sample plus a derived check instead of one
exercise each. Acceptance states results rather than listing combinations to walk. GUI checks measure state, text, or
pixels first and read cropped screenshots only to judge appearance.

Execution carries out that plan, adding or repeating checks only for changes, failures, inconclusive checks, or
unresolved concerns, and records what it added. Perform available objective GUI checks using applicable platform
instructions and verified targets. Missing GUI access blocks only the corresponding evidence. Complete independent work,
report the exact manual flow, and leave an existing task active only if required evidence or explicitly requested
subjective acceptance remains pending. Do not poll for user review or claim that a build proves GUI equivalence.

## Autopilot

Autopilot is the explicit route for working through a list without being asked anything. Its items are free-text asks,
bug reports, or task ids. Running it delegates every open product, architecture, scope, compatibility, and tradeoff
choice for those items to the agent, and authorizes one local commit per completed item plus one push at the end.

- Every item first becomes a ready task. The task records the delegation with its date, and each choice the agent makes
  is recorded as `(delegated)` with its reason and the rejected alternative. That record is how the user reviews the
  run, and it keeps any later session deciding instead of asking. Choices already recorded by the user, project
  instructions, and mandated components stay binding.
- Items run one at a time. A completed item is committed alone; a path that was already uncommitted before the item
  started stays out of its commit. An item that cannot finish is marked `blocked`, and the run continues with the items
  that don't depend on it.
- The run pushes once at the end and never pulls, rebases, forces, or chooses a remote. It finishes with one report of
  the outcome, commit, changed paths, and delegated decisions for each item.
- Run without items, it resumes the open tasks that record an autopilot delegation.
- `autopilot parallel` runs the ready items `tasks.py plan` lists side by side at the same time, at most the number the
  project's instructions give (else 2), each in its own git worktree committing on its branch. The run merges the
  branches back one at a time (regenerating the index when it is the only conflict) and runs the combined checks once
  per batch. Overlapping items fall back to running one at a time. Nothing is locked; the task files are the
  coordination.

Outside autopilot, telling Guide to decide a task's remaining choices delegates just that task; execution still waits for
the task command.

The runtimes differ in one deliberate way. Claude Code autopilot never runs alongside other work: before each item it
waits until no other Claude Code session in the repository is busy (read from `claude agents --json`), and then it runs
the item in a fresh foreground subagent of the autopilot session at high effort; with `parallel`, disjoint items run in
subagents in their own worktrees, several at once. Each item starts with a fresh context
and the session's tools, and its progress shows live in the session. Decisions are made while preparing the items, at
the session's own effort; the items mostly build and check, where more reasoning only adds time. Items use the autopilot
session's permission mode, so start autopilot in auto mode; otherwise every approval prompt pauses the run. Codex
exposes no stable session status and its Skill hands no work to subagents, so Codex autopilot runs the items one at a
time in its current session without waiting, `parallel` included. Claude Code
autopilot cannot see Codex sessions.

## Claude Code

The release contains ten personal Skills and one marked block in the global `CLAUDE.md`. It adds no Agent, plugin,
output style, or settings change, and a hook only on request: `--session-brief` adds a SessionStart hook that prints
`tasks.py brief` on startup, resume, `/clear`, and compaction, and nothing outside a repository with `.tasks/`.

- The `CLAUDE.md` block routes project objectives into Guide without a command and carries the engineering preferences.
  It omits rules Claude Code already enforces, such as commit authority and scratch-file placement.
- `guide` carries `tasks.py` and the task template; `task` and `autopilot` call the same copy.
- `guide` is the only workflow Skill Claude invokes on its own. It runs in the main conversation, writes only `.tasks/`
  while designing, and states that it relies on asking, so auto mode does not turn user-owned choices into assumptions.
- `/redesign`, `/task`, `/quick`, `/reduce`, `/autopilot`, and `/ship` are user-only (`disable-model-invocation`), so
  Claude cannot start execution by itself. `/ship` pre-approves only `git add -A`, `git commit`, and `git push`.
  `/autopilot` pre-approves `git add`, `git commit`, and `git push`, and carries a small `sessions.py` helper (Python 3)
  that lists or waits out the other sessions busy in the repository.
- `candidates` settles a user-owned choice the user has no preference on by a round of concrete candidates (pictures,
  pitches, scratch switches) with a recommended pick, instead of asking; Guide follows it on its own when the user does
  not know, and `/candidates surprise` skips the round and picks.
- `debugging` and `ast-grep` load when their descriptions match the work.

Commands:

- `/guide <thought>`, `/redesign <objective>` — design only, continuously maintaining the task.
- `/candidates [choice]`, `/candidates surprise [choice]` — show candidates to pick from, or pick and go on.
- `/task <task-id>` — execute or resume a ready task. A task file is the whole contract, so `/clear` followed by
  `/task <task-id>` executes it in a fresh context.
- `/quick <request>` — execute a small change.
- `/reduce <scope>` — perform scoped reduction.
- `/autopilot [items or task ids]` — decide, execute, commit, and push a list one item at a time, each in a fresh
  high-effort foreground subagent whose progress shows in the session, after the other sessions in the repository are
  done.
- `/autopilot parallel [items or task ids]` — the same, running items with disjoint `paths` side by side in worktrees
  and merging them back.
- `/ship [message]` — stage all current changes, commit, and push.

Claude Code's `cleanupPeriodDays` setting handles old transcripts. The text is written for current Claude models: each
rule is stated once with its reason, and Claude Code's built-in behavior is not restated.

## Codex

The release contains one Skill, `oh-my-guide`, and no custom Agent, plugin, or slash command. Installation adds a marked
global instruction block that silently routes natural project requests into Guide. Pure general knowledge and read-only
lookups remain direct; project objectives create and continuously update tasks. Confirmed ready-task implementation
proceeds in the current runtime. Codex has no equivalent of the session-brief hook, so the block tells the agent to run
the Skill's `scripts/tasks.py brief` first in a repository with `.tasks/`, at session start and after context loss.

Explicit `$oh-my-guide guide`, `redesign`, `task`, `quick`, `reduce`, `autopilot [parallel]`, and `ship` remain optional
shortcuts with the same semantics as above; Codex autopilot runs its items one at a time in the current session. Skill instructions operate
under Codex's sandbox and approval policy.

The Codex instructions target GPT-5.6 Sol and GPT-6 Astra without selecting a model; Codex uses the user's runtime choice.
Static package checks and installation checks establish structure and packaging, not model behavior or prompt efficacy.

## Install

Validate both release sources without installation:

```bash
bash scripts/install.sh --check
```

Install the Claude Code release globally:

```bash
bash scripts/install.sh --claude
```

Add the opt-in SessionStart hook that prints the task brief:

```bash
bash scripts/install.sh --claude --session-brief
```

Claude Code installation writes the Skills into `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/`, records them in
`.oh-my-guide-manifest` there, and places one marked block at the start of `CLAUDE.md` in the same directory. It refuses to
replace a same-named Skill it does not own, removes Skills it owned that the release no longer ships, and preserves other
Skills, content outside the block, settings, and plugins. With `--session-brief` it adds its one hook to `settings.json`
there; a plain `--claude` removes that hook again, and no other setting changes.

Cloud sessions (Claude Code on the web, `claude --cloud`, and routines) don't read your local `~/.claude`. Give them the
same install through the cloud environment's **Setup script**, in the environment settings at claude.ai/code:

```bash
#!/bin/bash
rm -rf /opt/oh-my-guide && mkdir -p /opt/oh-my-guide
curl -fsSL https://codeload.github.com/jusvail/oh-my-guide/tar.gz/main \
  | tar -xz -C /opt/oh-my-guide --strip-components=1 \
  && bash /opt/oh-my-guide/scripts/install.sh --claude || true
```

The script runs as root before Claude Code starts and installs into the session machine's `/root/.claude`, so every
repository that uses the environment gets the Skills and the Guide block without committed copies. `|| true` keeps a
failed download from blocking the session. Cloud sessions pick up changes pushed to `main` when the environment rebuilds
its cache: right after you edit the script or its network settings, and otherwise about every seven days.

Install the Codex release:

```bash
bash scripts/install.sh --codex
```

Codex installation updates only `$HOME/.agents/skills/oh-my-guide`, its manifest, and one marked block at the start of the
active global `${CODEX_HOME:-$HOME/.codex}/AGENTS.override.md` or `AGENTS.md`. It preserves content outside that block,
Codex configuration, plugins, and project instructions.

Editing this source repository does not update active installs; rerun the target after changes. Use project-local
destinations for isolated installation checks:

```bash
OH_MY_GUIDE_CLAUDE_DIR="$PWD/.tmp/claude" bash scripts/install.sh --claude
OH_MY_GUIDE_CODEX_SKILLS_DIR="$PWD/.tmp/agents/skills" \
OH_MY_GUIDE_CODEX_DIR="$PWD/.tmp/codex" \
bash scripts/install.sh --codex
```

Start a new session of the selected application after installation.
