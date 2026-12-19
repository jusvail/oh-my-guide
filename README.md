# oh-my-guide

A project-independent workflow for Claude Code and Codex. Guide turns project thoughts into continuously updated,
instruction-aware tasks; execution completes a ready task the user explicitly confirmed. Natural language is enough.
The Skills define the exact rules; this file is an overview.

## How it works

- General-knowledge questions and read-only lookups get direct answers without task writes.
- Any distinct project design, change, investigation, or direction objective enters Guide, which creates or updates a
  task, settles the user-owned choices (product behavior, architecture, scope, compatibility, user-visible tradeoffs),
  and leaves ordinary coding decisions to the agent. It asks first the question whose answer changes the most, and
  asks questions that depend neither on it nor on each other in the same round.
- A ready task runs only after its task command or a clear instruction to execute it; agreement such as "looks good" is
  not one. A ready task with a single execution slice is handed off with a Run now / Not yet choice: Run now executes
  it in the current session, Not yet prints the task command, which larger tasks always get. Telling Guide to decide a
  task's remaining choices delegates just that task.
- An objective the user judges by reacting to results (listening, a look, a feel) stays one task across rounds: its
  acceptance names the user's approval, so between rounds it waits `active` for the user's review, a reaction inside
  its goal runs the next round at once, and one that changes the goal or scope returns it to design.
- `task` with several ids runs them in order with the same authority as one: no commit or push. A task that does not
  complete blocks only the listed tasks that depend on it.
- Guide plans a fresh review for a change that crosses boundaries, touches persistence or concurrency, or is large, and
  for any task when you ask for one. Before the task completes, a reviewer that did not write the change checks it
  against the task, and the executor fixes the findings it confirms. Claude Code uses its built-in `code-review` skill;
  Codex runs `codex review` as a separate process, which in a sandbox needs your approval once to run outside it.
- When a task's validation would walk a manual flow that earlier tasks already walked by hand, Guide asks whether to
  build a reusable check for it (a state dump, headless scenario, or script). A built check's run command and what it
  proves go into the project instructions governing that flow, and later validation plans run it instead of the walk.
- Project knowledge that should outlive a session has one home, the project instructions (`docs/instructions/` when
  present, else `AGENTS.md` or `CLAUDE.md`), which both runtimes read; Claude Code's auto memory keeps your personal
  preferences. When you corrected a task's work or an approach failed for a reason likely to recur, the task's finish
  proposes one instruction line (the rule and its reason) and writes it only if you agree. Claude Code's `task` with
  several ids collects the subagents' proposals and asks once at the end.
- `quick`, `reduce`, and `ship` are direct routes around Guide with their own stated authority. Commit, push, publish,
  and global install each need an explicit request.

## Tasks

`.tasks/` is the only durable ledger, shared by both runtimes. There are no execution locks, runtime owners,
checkpoints, or handoff records. A task lives at `.tasks/open/YYYYMMDD-short-slug.md` with Goal, Acceptance, Design,
Scope, Execution slices, Current state, Validation, and Decisions, and moves to `.tasks/archive/YYYY-MM/` when it ends.

`tasks.py` (stdlib Python 3, shipped in both releases) does the bookkeeping, so concurrent sessions stay consistent and
nobody edits the index by hand:

- `index` regenerates `.tasks/index.md`, one row per open task, atomically.
- `brief` prints the active, ready, and blocked tasks with their Current state, and what awaits the user, in about 2 KB.
- `list`, `show <id> [section]`, `find <text>` (archive included), and `waiting` read.
- `new <slug>`, `set <id> <status> [--awaiting user|<task-id> note]`, and `archive <id>` own the frontmatter, dates, the
  archive move, and the index. `set <id> active` warns, without refusing, when the task's `paths` meet another active
  task or uncommitted files.
- `commit <id> [-m message]` stages the paths that became dirty while the task was active, its file, and the index, so
  tasks run back to back still commit separately; the dirty sets it notes in gitignored `.tasks/runtime/` are a commit
  aid, not a lock. It commits only with `-m`, which a route uses only when it already has commit authority.
- `doctor` flags oversized tasks, a Current state over about ten lines, old `verified:` dates, stale active tasks, and
  index drift.

## Claude Code

The release contains ten personal Skills and one marked block in the global `CLAUDE.md`. It adds no Agent, plugin,
output style, or settings change, and hooks only on request: `--session-brief` adds a SessionStart hook that prints
`tasks.py brief` on startup, resume, `/clear`, and compaction, and nothing outside a repository with `.tasks/`;
`--handoff-guard` adds the [handoff guard](#handoff-guard).

- The `CLAUDE.md` block routes project objectives into Guide without a command and carries the engineering preferences.
- `guide` carries `tasks.py` and the task template, and is the only workflow Skill Claude invokes on its own.
  `candidates` (Guide follows it when the user has no preference), `debugging`, and `ast-grep` also load by description.
- `/redesign`, `/task`, `/handoff`, `/quick`, `/reduce`, and `/ship` are user-only (`disable-model-invocation`), so
  Claude cannot start execution or a handoff by itself. `/ship` pre-approves only `git add -A`, `git commit`, and
  `git push`.

Commands:

- `/guide <thought>`, `/redesign <objective>` — design only, maintaining the task.
- `/candidates [choice]`, `/candidates surprise [choice]` — show candidates to pick from, or pick and go on.
- `/task <task-id> [task-id ...]` — execute or resume ready tasks at high effort, whatever the session's level, which
  returns on the next turn; several run in order, each in a fresh subagent. A task file is the whole contract, so
  `/clear` followed by `/task <task-id>` executes it in a fresh context.
- `/handoff [task-id]` — prepare [fresh-session commands](#session-handoff) for this session or just the named task.
- `/quick <request>` — execute a small change.
- `/reduce <scope>` — perform scoped reduction.
- `/ship [message]` — stage all current changes, commit, and push.

The text is written for current Claude models: each rule is stated once with its reason, and Claude Code's built-in
behavior is not restated. Claude Code's `cleanupPeriodDays` setting handles old transcripts.

## Codex

The release contains one Skill, `oh-my-guide`, and no custom Agent, plugin, or slash command. Installation adds a marked
global instruction block that silently routes project requests into Guide and, since Codex has no session-brief hook,
tells the agent to run the Skill's `scripts/tasks.py brief` first in a repository with `.tasks/`. Explicit
`$oh-my-guide guide`, `redesign`, `candidates`, `task`, `handoff`, `quick`, `reduce`, and `ship` are optional shortcuts
with the same semantics; `task` with several ids runs them one at a time in the current session, under Codex's sandbox
and approval policy, and `handoff` runs only when the user asks for it.

## Session handoff

In Claude Code and Codex, handoff updates open tasks under `.tasks/` and records untracked project work or discussion
there first. Paste a continuation command into a fresh session in the same project. Each open task carries the
background it needs, even when related work has already finished.

If the session completed tasks, handoff also gives one read-only Guide command to recall their archived outcomes and
validation. When all work is complete, this is the command to copy. An explicit task ID limits both steps to that task.
Commands offered for copying in Markdown replies each have their own code block, including shell commands.

## Handoff guard

`--handoff-guard[=PERCENT]` (default 75) makes `/handoff`, not auto-compaction, the way a long session continues.
Auto-compaction stays on as the fallback and manual `/compact` keeps working. Both runtimes run `context.py`, shipped
next to `tasks.py`.

- Claude Code: the status line shows how full the context is and, from PERCENT, recommends `/handoff`. While a
  `/handoff` turn runs, a PreCompact hook blocks automatic compaction, so the conversation stays whole until the task
  files are written. The installer refuses to replace a status line you set yourself.
- Codex: from PERCENT, the next turn carries a one-time warning, shown as a hook message and given to the agent so its
  reply recommends `$oh-my-guide handoff`. Codex cannot hold off compaction during a handoff (its PreCompact hook can
  only end the turn), so the early warning is the whole guard there. Codex asks you to trust the new hook once.

An install of that runtime without the flag removes its guard again.

The Codex instructions target GPT-5.6 Sol and GPT-6 Astra without selecting a model; Codex uses the user's runtime
choice. Static package checks and installation checks establish structure and packaging, not model behavior or prompt
efficacy.

## Install

Validate both release sources without installation:

```bash
bash scripts/install.sh --check
```

Install the Claude Code release globally:

```bash
bash scripts/install.sh --claude
```

Add the opt-in SessionStart hook that prints the task brief, the [handoff guard](#handoff-guard), or both:

```bash
bash scripts/install.sh --claude --session-brief
bash scripts/install.sh --claude --handoff-guard=75
```

Claude Code installation writes the Skills into `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/`, records them in
`.oh-my-guide-manifest` there, and places one marked block at the start of `CLAUDE.md` in the same directory. It refuses
to replace a same-named Skill it does not own, removes Skills it owned that the release no longer ships, and preserves
other Skills, content outside the block, settings, and plugins. With `--session-brief` or `--handoff-guard` it adds
those entries to `settings.json` there; an install without the flag removes them again, and no other setting changes.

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

Codex installation updates only `$HOME/.agents/skills/oh-my-guide`, its manifest, and one marked block at the start of
the active global `${CODEX_HOME:-$HOME/.codex}/AGENTS.override.md` or `AGENTS.md`. With `--handoff-guard[=PERCENT]` it
also adds the guard's hook to `hooks.json` there, and an install without the flag removes it. It preserves content
outside that block, other hooks, Codex configuration, plugins, and project instructions.

Editing this source repository does not update active installs; rerun the target after changes. Use project-local
destinations for isolated installation checks:

```bash
OH_MY_GUIDE_CLAUDE_DIR="$PWD/.tmp/claude" bash scripts/install.sh --claude
OH_MY_GUIDE_CODEX_SKILLS_DIR="$PWD/.tmp/agents/skills" \
OH_MY_GUIDE_CODEX_DIR="$PWD/.tmp/codex" \
bash scripts/install.sh --codex
```

Start a new session of the selected application after installation.
