---
id: 20261012-autopilot-mode
status: completed
queue: current
depends_on: []
created: 2026-10-12
updated: 2026-10-12
---

# Goal

Add an explicit autopilot route. The user lists work items (free-text asks, bug reports, or existing task ids), and the
agent designs each one, decides every open choice itself, and executes the items one by one without asking questions.
Autopilot never runs in parallel with other work. It waits until the other sessions working in the repository are done,
then runs each item in its own standalone session.
Inside an ordinary Guide conversation, the user can also hand the remaining open choices of a task to the agent ("you
decide").

## Acceptance

- Claude Code ships a user-only `/autopilot [items]` Skill. Codex accepts `$oh-my-guide autopilot [items]` inside its
  single Skill. Both share delegation, decision records, commits, push, and the report; only Claude Code waits for
  other sessions and uses standalone item sessions (see Decisions).
- Items can be free text (one per line or numbered), task ids, or a mix. Each distinct free-text objective becomes a task.
  Items with the same objective merge, and a matching open task is reused. A task id uses that task as it is, including a
  `designing` task.
- The run asks no questions. The agent decides every user-owned choice that is still open (product behavior,
  architecture, scope, compatibility, user-visible tradeoffs) from the project instructions, the code, and the item text.
  It picks the option that fulfills the item with the smallest and most reversible change. Choices the user already
  recorded in a task, project instructions, and mandated components stay binding.
- Each affected task records the delegation in `Decisions` (dated, naming autopilot). Each user-owned choice the agent
  makes is recorded there as `(delegated)`, with its reason and the main alternative it rejected. A later `/task` or a
  fresh context therefore keeps deciding instead of asking.
- Items run one at a time in the given order. A real dependency is the only reason to reorder. Each item follows the
  normal Task procedure: validation, acceptance mapped to evidence, then completion and archiving.
- Free-text items are designed into ready tasks, with the delegation recorded, in the autopilot session before any waiting
  starts. Execution sessions then receive only task ids.
- Before each item starts, autopilot waits until no other Claude Code session working in this repository is busy.
  "Idle" covers sessions that have finished and sessions waiting on the user; neither holds autopilot back. When it starts
  waiting, it says which sessions it is waiting for.
- Each item runs in its own headless Claude Code session (`claude -p`), started in the repository root with
  `/task <task-id>`, named after the task, and run as a background command whose exit wakes autopilot. Autopilot then
  reads the outcome from the task file (task archives and commits are the only evidence it trusts). The report lists
  each session id, so the user can `claude --resume <id>` to inspect or continue it.
- Waiting uses no model turns: a background shell loop ends when the condition holds and wakes autopilot.
- An item that cannot finish is set `blocked` and the reason is recorded. That covers an effect outside autopilot's
  authority, unavailable access or evidence, an unresolvable conflict with a recorded decision or project instruction, and
  an irreversible effect outside the worktree. The run continues with independent items and blocks any item that depends
  on a blocked one.
- `/autopilot` with no items resumes the open tasks that record autopilot delegation, in index order.
- The run ends with one report. Per item it gives the outcome, task id, commit hash, changed paths, and delegated
  decisions, so the user can review or `git revert` one item cheaply. It also gives the push result and names anything
  blocked, unverified, or left uncommitted.
- In Guide, when the user plainly hands a task's remaining choices to the agent, Guide decides them, records them as
  delegated, marks the task ready, and hands off `/task` as usual. Execution still needs `/task` or a plain instruction to
  execute.
- Each completed item becomes one local commit on the current branch. The commit stages only the paths that item changed,
  including its task file and the index. Its message follows the repository's style and names the task id and the
  delegated decisions. Changes that were uncommitted before the run began are never staged. If an item edits a file that
  was already dirty, that file stays out of its commit and the report says so. A blocked item's partial changes stay
  uncommitted.
- Before the run finishes, it pushes the current branch to its upstream once, if any commits were made. Completed items
  are pushed even when other items are blocked. If there is no upstream, or the push is rejected, the report says so. The
  run does not pick a remote, pull, rebase, or force. Hooks run normally: a failing hook is reported, not bypassed.
- Autopilot never amends, force-pushes, skips hooks, publishes a release, installs globally, switches branches, or
  discards work. It does not change sandbox behavior or permission prompts.
- `bash scripts/install.sh --check` passes, and isolated Claude Code and Codex installs under `.tmp/` succeed.

## Design

Verified facts:

- The user-only direct routes (`/quick`, `/reduce`, `/ship`) each carry their own stated authority. `/redesign` composes
  Guide by reference with a different intent (`releases/claude/skills/redesign/SKILL.md`). Autopilot uses the same pattern:
  Guide's task design plus Task's execution procedure, composed over a list, with decision authority transferred.
- Guide records a decision "only when the user actually chose it", and Task stops at an unsettled user-owned choice
  (`releases/claude/skills/guide/SKILL.md`, `releases/claude/skills/task/SKILL.md`; Codex `references/guide.md`,
  `references/task.md`, `references/core.md`). Both need one added rule: when the user's delegation is recorded, the
  agent owns that task's open choices.
- `scripts/install.sh` enumerates `claude_skills` and `claude_user_only`. `AGENTS.md` and `README.md` list the Claude
  Skills. Codex forbids a second Skill and custom slash commands, so autopilot becomes a route in
  `releases/codex/skills/oh-my-guide/SKILL.md`.
- Naming was left to the agent. `yolo` collides with Codex `--yolo` (bypass sandbox and approvals), and `auto` collides
  with Claude Code's auto permission mode. Autopilot changes neither, so both names would mislead. `fix` covers only bugs.
  `delegate` collides with the Codex text "Do not delegate", which refers to subagents.

Proposal:

- The task file's `Decisions` entry is the single source of the delegation. Autopilot writes it, and Guide and Task read
  it. There is no new frontmatter field, template change, batch file, or ledger. The run's item list lives in the
  conversation, and resumption is derived from the task files.
- Claude `releases/claude/skills/autopilot/SKILL.md` has `disable-model-invocation: true` and
  `argument-hint: "[items or task ids]"`. It states the authority, the decision rule, and the per-item loop. The loop
  creates or updates tasks under the `guide` skill's task rules and runs the `task` skill's procedure, read by path the way
  Guide reads it today. Then it commits the item. After the last item, it pushes and reports. Like `/ship`, the frontmatter
  pre-approves the git effects it authorizes (`Bash(git add *) Bash(git commit *) Bash(git push)`), so the run doesn't
  stall on those prompts.
- `scripts/sessions.py` (Python 3, shipped with the Skill) lists or waits out the other busy sessions. Busy means `claude agents --json` reports a session with `status: busy` that is not this session
  (`$CLAUDE_CODE_SESSION_ID`) and whose working directory resolves to the same git toplevel. Sessions in other worktrees
  don't conflict and are not counted. Background entries count as busy while `state == working`, interactive ones while
  `status == busy`, and `--wait` needs two clear checks in a row. It runs through Claude Code's `run_in_background`,
  which re-invokes the session when the loop exits.
- Item session: `claude -p -n "autopilot <task-id>" --permission-mode auto --permission-prompts none --output-format json
  "/task <task-id>"`, started in the repository root as a background command. Its own `/task` keeps deciding open
  choices because the delegation is recorded in the task file, and it never commits. Autopilot commits after the command
  exits and the task is archived. A task that ends `blocked`, `designing`, or still `active` is reported and not
  committed. If the session could not run at all, every later item would fail the same way, so the run stops there and
  reports. `--bg` is not used: Claude Code forces background sessions into their own worktree before they may edit.
- Codex: autopilot runs the items one by one in the current Codex session. It has the same delegation, decision records,
  per-item commits, final push, and report, but it does not wait for other sessions and does not use standalone sessions.
  `README.md` and `AGENTS.md` record this as the one deliberate behavioral difference between the releases.
- Codex: an "Autopilot" section in `references/task.md` holds the same loop with plain git commands. The existing
  `scripts/ship-project.sh` stays unchanged, because it stages everything.
- Guide (both releases): add the delegation rule to "Decide or ask", and extend "record a decision only when the user
  chose it" to cover delegated choices.
- Task (both releases): when the task records a delegation, decide a newly surfaced user-owned choice and record it as
  delegated instead of stopping.
- Default-Guide blocks: list `/autopilot` with the other direct routes in Claude. Add the explicit mode to the Codex
  routing text.
- No subagents. Fresh context comes from standalone sessions, and the task file is the whole contract between autopilot
  and an item session.

Verified on 2026-10-12 (Claude Code 2.1.282, Codex CLI 0.160.0):

- `claude agents --json` lists active interactive sessions (desktop app included) and background sessions, with `cwd`,
  `sessionId`, `kind`, `name`, and `status` (`busy`/`idle`). Background entries also carry a short `id` and `state`
  (`done`). This design session appeared as `busy` under its own `sessionId`.
- A probe ran `claude --bg --permission-mode plan -n omg-bg-probe "<prompt>"` from inside this desktop session. It ran in
  the repository root (no worktree without `-w`), loaded `AGENTS.md`, and went from `busy` to `idle`/`done` in about 10 s.
  `claude stop` and `claude rm` worked, and the probe was removed afterwards. In an untrusted directory (`.tmp/bgprobe`),
  `--bg` refused with "Workspace not trusted".
- `claude logs <id>` returns raw terminal rendering, so outcomes must come from the task file.
- A second probe, `claude --bg --permission-mode auto -n omg-probe2 "/task 20990101-missing-probe"`, showed that auto
  mode is available and that a user-only Skill works as a background session's first prompt. Its `state` moved from
  `working` to `blocked`, because its final message asked the user something; the first probe ended `done`. Its `status`
  read `idle` once while `state` was still `working`, then became `null` after the process exited by itself (no `pid`).
  So background sessions are busy while `state == working`, and interactive sessions are busy while `status == busy`.
  `sessions.py --wait` also requires two clear checks in a row.
- `CLAUDE_CODE_SESSION_ID` holds this session's `sessionId` (desktop), which `sessions.py` uses to exclude itself.
- `.tasks/` `active` status does not show whether a session is running. Interrupted sessions, and tasks waiting for
  manual review, stay `active` by design, so waiting on that status can hang indefinitely.
- Codex has no scriptable session list. `codex agents` is a TUI, and session status is reachable only through the
  experimental app-server protocol (`codex app-server proxy`). `codex exec` runs one-shot headless sessions
  (`--approve-for-me`, `-s workspace-write`).
- Claude Code autopilot cannot see Codex sessions. Cloud sessions are untested.
- Tracer run 1 (`--bg` item sessions, autopilot itself started with `--bg`): Claude Code refused the background
  autopilot's first edit with "This background session hasn't isolated its changes yet. Call EnterWorktree first", so it
  entered `.claude/worktrees/autopilot-greet-name`. Its item session then completed the task (deciding empty-argument and
  extra-argument behavior itself) inside that worktree, not in the checkout. The test sessions, worktree, and branch
  were removed.
- Probe 3: `claude -p --permission-mode auto --permission-prompts none --output-format json` in the scratch repository
  wrote to the shared checkout, appeared in `claude agents --json` as an interactive session with `status: busy` while
  running, returned `session_id` in its JSON result, and needed no workspace trust.

## Scope

Included: the new Claude Skill and its `scripts/sessions.py`; edits to Claude `guide`, `task`, and `default-guide.md`;
Codex `SKILL.md`, `references/guide.md`, `references/task.md`, and `references/core.md`; the `scripts/install.sh`
arrays; and `README.md` and `AGENTS.md`.

Excluded: waiting for other sessions and standalone sessions in Codex, task template changes, permission or settings
changes, hooks, shipped Agents, subagents, parallel execution, and any change to the semantics of `/quick`, `/reduce`,
`/ship`, or `/redesign`.

## Execution slices

- [x] Tracer (Claude): `/autopilot` with one ready task id in a trusted scratch repository that has a bare upstream.
      It waits while another session there is busy, runs the item in a background session, commits, pushes, and reports.
      Risk proved: busy/idle detection, launching `/task` in a background session, reading the outcome from the task file,
      and committing afterwards. Deferred: free-text design, several items, blocked items, and resume.
- [x] Claude release breadth: free-text items, multiple and blocked items, resume, the delegation rule in Guide and Task,
      the default-Guide route, and the `install.sh` arrays.
- [x] Codex release: the autopilot route and an in-session execution section, plus the delegation rule in Guide, Task,
      and core.
- [x] README and AGENTS.md: the Skill enumerations, plus the documented Claude-only waiting and standalone sessions.
- [x] Validation.

## Current state

Completed 2026-10-12. Every acceptance condition maps to evidence below; the limits are listed at the end of
Validation. The installed copies under `~/.claude` and `~/.codex` still hold the previous release until the user runs
`bash scripts/install.sh --claude` / `--codex`. Nothing was committed.

## Validation

- Tracer run 2 (interactive `/autopilot 20261012-greet-name` in the scratch repository, item via `claude -p`): autopilot
  recorded the delegation, listed the busy `e2e-busy` session, waited in the background, and started the item only after
  `e2e-busy` finished (08:47:10 → item at 08:48). The item session archived the task with two `(delegated)` decisions,
  and autopilot committed exactly `greet.sh`, the task move, and the index as `f31abdc`, leaving a clean worktree.
  `git push 2>&1; echo …; git status …` was denied by the auto mode classifier ("[Git Destructive]"), and autopilot
  reported it instead of working around it.
- Breadth run (Claude Code 2.1.296, `/autopilot 1. 20261012-readme 2. greet.sh should support a --shout option`, with
  an untracked `notes.txt` already present): autopilot created task `20261012-greet-shout` for the free-text item, with
  four `(delegated)` decisions (what to upper-case, option position, no option parser, README update). Each item ran in
  its own `claude -p` session. The run produced one commit per item (`61ce2e0`, `a3224bd`), each listing its delegated
  decisions, and left `notes.txt` uncommitted. A standalone `git push` succeeded (`ed5c092..a3224bd`), and the final
  report gave per-item outcomes and session ids. `./greet.sh`, `./greet.sh Ann`, and `./greet.sh --shout Ann` behaved
  as recorded.
- `bash scripts/install.sh --check`: valid, 9 Claude Code Skills and one Codex Skill. `bash -n`, `shellcheck`, and
  `git diff --check` pass, and `sessions.py` parses.
- Isolated `--claude` into `.tmp/claude`: the manifest lists `skills/autopilot/SKILL.md` and
  `skills/autopilot/scripts/sessions.py`; the installed Skill is user-only and `sessions.py` is byte-identical; the block
  sits ahead of the existing user text; reinstall succeeds. Isolated `--codex` into `.tmp/agents/skills` and
  `.tmp/codex`: the installed Skill matches its source.
- Blocked-item run (`/autopilot 1. Publish greet.sh as a formula in the official homebrew-core tap 2. greet.sh prints a
  one-line usage message for --help`): the Homebrew item became task `20261012-homebrew-core-formula`, set `blocked`
  during design. Its `(delegated)` decisions record why: it would not substitute a personal tap, and it would not create
  a release, license, or public repository. The `--help` item still ran in its own session and was committed alone
  (`8394b8e`, five delegated decisions) and pushed. The blocked task's untracked file and `notes.txt` stayed uncommitted.
- Resume run (bare `/autopilot`): it found the blocked task through its recorded delegation, rechecked the blockers,
  reported them with the choices that would unblock it, made no commit, and skipped the push because nothing was new.
- `sessions.py` against live sessions: in this repository it excluded this session and listed nothing; with
  `CLAUDE_CODE_SESSION_ID` unset it listed this session; outside a repository it exits 1 with a message.
- The item session loaded the installed `~/.claude/skills/task`, not the project-level copy: personal Skills take
  precedence over project Skills, so the new Task delegation rule is exercised only after the user reinstalls.
- An interactive session reports `status: busy` while it still has a background shell running, even after its turn
  ended. So autopilot waits for a session that keeps something like a dev server running in the background; it names
  that session when it starts waiting.

- `bash scripts/install.sh --check`.
- Isolated installs: `OH_MY_GUIDE_CLAUDE_DIR` and both Codex variables under `.tmp/`. Confirm that the Claude manifest
  lists `autopilot` and that the Skill is user-only.
- Behavioral check: a scratch git repository under `.tmp/` with a bare upstream, also under `.tmp/`, and the release
  Skills installed at project level. The user trusted that directory once (needed only by `--bg`, which the final design no
  longer uses). Scenario: an unrelated
  busy session in the scratch repository, then `/autopilot` with a ready task id plus one deliberately ambiguous free-text
  item. Expected: autopilot reports it is waiting and starts only after the other session goes idle. It asks no question.
  Each item runs in its own headless session, and both tasks are archived with their delegated decisions recorded.
  There is one commit per item, the upstream is pushed, and the final report lists the session ids. Static checks do not
  prove model compliance, so report the limits honestly.

## Decisions

- 2026-10-12: In autopilot, the agent decides every open or newly surfaced choice (user: "any agent can decide all
  solution to new question or undecided point").
- 2026-10-12: Items execute one by one (user's request).
- 2026-10-12: Each completed item is committed locally, and the run pushes before it finishes (user's answer).
- 2026-10-12: Autopilot waits until no other session in the repository is busy and runs each item in its own standalone
  session; nothing runs in parallel (user's request).
- 2026-10-12: Waiting and standalone sessions are Claude Code only. Codex autopilot runs items in-session, and the
  difference is documented as an exception to release equivalence (user's choice).
- 2026-10-12: Item sessions run in auto mode (`--permission-mode auto`) (user's choice).
- 2026-10-12: Item sessions are headless `claude -p` sessions, not `--bg` (agent's call from tracer evidence: `--bg`
  sessions are forced into their own worktree). Still a standalone session with fresh context in auto mode; reopened
  with `claude --resume <session-id>` instead of `claude attach`.
- 2026-10-12: Name `autopilot` (delegated: the user left the wording to the agent). Alternative rejected: `delegate`,
  which clashes with Codex's subagent wording.
- 2026-10-12: Pre-existing uncommitted changes are never staged. When the push is rejected or there is no upstream, the
  run reports it instead of pulling, rebasing, forcing, or picking a remote (agent's call, matching `/ship`).

Acceptance → evidence: Skill, user-only flag, installer, and Codex route → install check and isolated installs.
Mixed free-text and id items, no questions, delegation and `(delegated)` records, one item at a time, design before
waiting → breadth and blocked-item runs. Waiting for busy sessions and naming them, waiting without model turns →
tracer run 2. Own session per item, outcome from the task file, session ids in the report → breadth run. Blocked items
and continuing → blocked-item run. Resume → resume run. Per-item commits that exclude pre-existing changes, one push
at the end → breadth and blocked-item runs. Denied push reported, not worked around → tracer run 2. Guide "you decide",
Codex autopilot, and the no-upstream and rejected-push paths → text only (see limits).

Limits:

- In-conversation "you decide" in Guide and Codex autopilot were reviewed as text but not run. Codex would load the
  installed Skill, and installing globally needs the user's request.
- Item sessions loaded the installed `~/.claude/skills/task`, so the new Task delegation rule is unexercised at runtime.
  Delegation still held in these runs because autopilot records it and settles each task's choices before execution.
- A session that keeps a background shell running counts as busy, and Claude Code autopilot cannot see Codex sessions.
- A stale background entry from probe 2 (`c153f7c1`) is still listed by `claude agents`; `claude rm` kept reporting that
  the background service was restarting. It has no process and is not counted as busy.
- Runs cover one small scratch project; real use remains the feedback mechanism.
