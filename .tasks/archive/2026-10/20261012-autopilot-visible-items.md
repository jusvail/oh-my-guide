---
id: 20261012-autopilot-visible-items
status: completed
queue: current
depends_on: []
created: 2026-10-12
updated: 2026-10-12
---

# Goal

Make Claude Code `/autopilot` items run where the user can see them, with the same tools as a desktop session, instead
of in hidden headless `claude -p` processes. Feedback from the first real run (vectori-vps, 2026-10-12):

- It feels too slow.
- The session looks finished while "1 background running" shows.
- Headless sessions seem more limited than a desktop session.

## Acceptance

1. While an item runs, the autopilot session shows as working, and the item's progress (its tool calls) is visible
   live in the session. A turn does not end with an item hidden behind a background shell.
2. An item has the tools of the session that started autopilot: in the desktop app that includes the built-in browser,
   the terminal panel, and the desktop session tools.
3. Items still run one at a time. Autopilot still waits until no other Claude Code session in the repository is busy,
   then commits each finished item and pushes once. Its authority and delegation rules are unchanged.
4. The Codex release's installed effects are unchanged.

## Design

### Verified facts

- **Where the time went in the real run.** The run used session 75dc9572 in vectori-vps, with three items. Each
  headless session's wall time, from its result JSON and transcript:
  - Item 1: 23 min.
  - Item 2: 40 min.
  - Item 3: 44.5 min.

  Model API time was 10, 15 and 23 min. Tool execution was 13.5, 25.5 and 23.5 min, nearly all of it Bash: builds of
  about 80 s and Xvfb app relaunches of 1.5 to 3 min each for GUI checks. Orchestration between items (commit plus
  the next launch) took about 30 s. Headless mode is not what makes items slow; the work is, and the user could not
  see it happening.
- **"Looks finished."** The skill ends the turn after launching `claude -p` in the background. The desktop then shows
  an idle session with "1 background running" for 20 to 45 minutes per item.
- **The headless gap.** A `claude -p` session's init lists 36 tools and a single MCP server (claude.ai Claude Docs).
  Missing compared with this desktop session:
  - Claude_Browser (built-in browser pane), terminal, visualize and claude-in-chrome.
  - All ccd_* tools (session, view, PR, host, window, settings, sidebar).
  - scheduled-tasks and mcp-registry.
  - AskUserQuestion.

  The desktop app injects these servers; a CLI process cannot load them through `--mcp-config`.
- **A subagent started from a desktop session has the full set.** A general-purpose subagent reported having
  Claude_Browser, terminal, visualize, all ccd_*, claude-in-chrome, scheduled-tasks and mcp-registry, plus Skill and
  ToolSearch. It has no AskUserQuestion. It sees the global `CLAUDE.md` and the project `AGENTS.md`.
- **No API creates a desktop session unattended.** ccd_session_mgmt can list, message, stop, clear, archive and
  configure sessions but cannot create one. `spawn_task` needs the user's click.
- **`ListAgents` is not a usable wait signal.** It shows peer sessions' busy/idle status but not their cwd, so it
  cannot filter to this repository. `claude agents --json` (used by `sessions.py`) can.

### Design

Run each item as a foreground general-purpose subagent inside the autopilot session.

- **The item prompt.** Read `${CLAUDE_SKILL_DIR}/../task/SKILL.md` and follow it for `<task-id>`. Its `Decisions`
  record the delegation, so decide instead of asking. End with:
  - the task's final status;
  - the changed paths;
  - the delegated decisions.

  `/task` stays user-only: the subagent reads the file, the same pattern Guide uses for a plain "execute it".
- **Foreground call.** The session stays visibly working, the user watches and can interrupt, and the subagent's
  result returns into the same turn.
- **Unchanged parts.** The wait for other sessions (`sessions.py`, background, which is genuine idle waiting), the
  outcome read from the task file, per-item commits and the single push all stay as they are.
- **Permissions.** An item inherits the autopilot session's permission mode; `--permission-mode auto` no longer
  applies. If the session is not running without prompts, autopilot says at the start that approvals will pause the
  run.
- **Removed.** `Bash(claude -p *)` leaves `allowed-tools`, and the report drops `claude --resume <session id>`. The
  item's transcript lives in the autopilot session as a subagent.

Rejected:

- **Headless plus a streamed progress log.** It would fix visibility but not the tool gap.
- **All items in the autopilot session itself.** No isolation between items, and context accumulates.
- **Unattended desktop sessions.** No API exists for them.

Speed itself is mostly project work: vectori-vps relaunches its app for every GUI check, and the global
`effortLevel` is `xhigh`. This task does not change either.

Wording details are local:

- The step-2 text says why a subagent and not `-p` (missing tools, hidden progress) or `--bg` (forced worktree).
- "Could not run at all" becomes a subagent error with the task file untouched.

## Scope

Change these Claude release files:

- `releases/claude/skills/autopilot/SKILL.md`
- `README.md` (autopilot and runtime-difference text)
- `AGENTS.md` (the deliberate-difference sentence)

`sessions.py` and `scripts/install.sh` stay. No Codex release change. Do not
introduce a custom Agent definition: the built-in general-purpose subagent is used.

## Execution slices

- [x] **Autopilot Skill.**
  - Update the frontmatter description and `allowed-tools`.
  - Step 2 runs a foreground general-purpose subagent with the item prompt above.
  - Add the permission-mode note at the start of the run.
  - Drop session ids from the report.
- [x] **`README.md` and `AGENTS.md`.** Replace the "headless session" wording with the subagent route and its
  permission-mode consequence. Leave the Codex text unchanged.
- [x] **Validate and review.** Run the checks below, then review the diff to confirm the Codex release's installed
  effects are unchanged.

## Current state

`completed` on 2026-10-12. Evidence from the final worktree:

- **Acceptance 1 and 2.** Step 2 of the Skill runs each item through the Agent tool with
  `subagent_type: general-purpose` and `run_in_background: false`. In the live run, both items ran this way, so the
  orchestrator's turn stayed open and the item's tool calls streamed as the subagent's events. The tool set comes from
  the desktop-session facts above. A `-p` orchestrator can't show desktop tools or the desktop's working indicator, so
  that part is not end-to-end evidence.
- **Acceptance 3.** In the live run, items ran one at a time in order. Before item 2, the orchestrator ran
  `sessions.py`, which listed no sessions. The run made one commit per item (`d65887a`, `afbd038`) and one `git push`.
  The pre-existing `README.md` edit and untracked `notes.txt` stayed uncommitted and unchanged. The Authority section is
  unchanged.
- **Acceptance 4.** No file under `releases/codex/`, `templates/`, or `scripts/` changed, and the Codex text in
  `README.md` is unchanged. `bash scripts/install.sh --check` passes.
- **Observation.** Item 1's commit also included `.tasks/context.md`, which Guide creates when it sets up a new
  `.tasks/`. That follows the commit rule as it was before this task and is outside this task's scope.
- `.tmp/` is removed.

## Validation

- **Package check.** `bash scripts/install.sh --check` passes.
- **Live run.**
  - Install with `OH_MY_GUIDE_CLAUDE_DIR` under `.tmp/`.
  - Wrap the installed Skills as a temporary plugin under `.tmp/`. Plugin Skills are namespaced, so the user's
    installed personal Skills do not shadow them.
  - In a scratch Git repository under `.tmp/` with a bare remote, run
    `claude -p --plugin-dir ... --permission-mode auto "/<plugin>:autopilot <two items>"`.
  - Evidence:
    - the orchestrator's transcript shows one foreground subagent per item, in order, each reading the new task Skill;
    - one commit per completed item and one push;
    - pre-existing dirty files left untouched.
- **Desktop tools and live visibility.** Verified in this desktop session (facts above). A `-p` orchestrator cannot show
  either, so this stays desktop-session evidence, not an end-to-end autopilot run.
- **Waiting for other sessions.** Its code and text are unchanged, so the earlier live evidence stands and it is not
  re-run.
- **Cleanup.** Remove `.tmp/` afterwards.

## Decisions

- 2026-10-12: Each autopilot item runs as a fresh foreground subagent inside the autopilot session, replacing the
  headless `claude -p` session (user). Accepted consequences:
  - Items use the autopilot session's permission mode, so start autopilot in auto mode.
  - An item's history lives in the autopilot session instead of a resumable session.
