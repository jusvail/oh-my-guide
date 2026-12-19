# oh-my-guide contributor instructions

Keep this package project-independent and make only the requested bounded change.

## Canonical package

- `releases/claude/skills/` owns exactly the Guide, Redesign, Candidates, Task, Handoff, Quick, Reduce, Ship,
  Debugging, and AST-Grep Skills; `releases/claude/default-guide.md` owns the marked default-Guide block for the global
  `CLAUDE.md`. Do not add a Claude Code Agent, plugin, hook, output style, or settings change unless the user requests
  it; the requested ones are the opt-in SessionStart hook that prints `tasks.py brief` and the opt-in handoff guard
  (a status line and a PreCompact hook).
- `releases/codex/skills/oh-my-guide/` owns exactly one Codex Skill; `releases/codex/default-guide.md` owns its silent
  default-Guide bootstrap. Do not add a Codex Agent, plugin, custom slash command, or second Codex Skill.
- `templates/task.md` is the task template, `scripts/tasks.py` (stdlib Python 3) the task bookkeeping tool, and
  `scripts/context.py` (stdlib Python 3) the handoff guard's commands; both releases carry byte-identical copies of
  each, Claude Code's inside the Guide Skill. `templates/instructions/` and the
  Codex Ship helper retain their current ownership.
- `scripts/install.sh` is the only installation entry point. `--claude` targets only Claude Code (`--session-brief` adds
  the brief hook), `--codex` targets only Codex, `--handoff-guard[=PERCENT]` on either adds that runtime's guard, and
  `--check` validates both.

Keep the two releases behaviorally equivalent while each follows its runtime's idiom: Claude text states rules once with
their reasons and relies on Claude Code's built-in behavior; Codex text targets GPT models. Changing one release must
not change the other's installed effects. Three differences are deliberate. Claude Code `/task` runs at high effort, and
with several ids runs each in a fresh foreground subagent at high effort, while Codex keeps the session's effort and
runs them one at a time in the current session, because its Skill hands no work to subagents. A planned fresh review
uses each runtime's built-in reviewer: Claude Code's `code-review` skill, which forks its own context, and in Codex a
separate `codex review` process, the one exception to that rule, which a sandbox lets run only once the user approves
it. The handoff guard blocks auto-compaction during a handoff only in Claude Code, because Codex's PreCompact hook
cannot skip a compaction without ending the turn; there the early warning is the whole guard.

Claude Code installation may own only its listed Skills, its manifest, the marked block in the global `CLAUDE.md`, and,
in its `settings.json`, the SessionStart hook with `--session-brief` and the status line and PreCompact hook with
`--handoff-guard`; an install without a flag removes what that flag added, and a status line the user set is never
replaced. Codex installation may own only its `oh-my-guide` Skill, manifest, marked global instruction block, and, with
`--handoff-guard`, one UserPromptSubmit hook in its `hooks.json`, which an install without the flag removes. Preserve
unrelated Skills, all user instruction content outside the marked blocks, configuration, settings, plugins, and project
instructions.

Do not add a reasoning-phase command, framework profile, project path, compatibility alias, execution lock, checkpoint,
runtime owner, or routine acceptance gate. `.tasks/` remains the only durable coordination contract: the task files are
the record, `tasks.py` derives the index from them, and the dirty set it notes in gitignored `.tasks/runtime/` is a
commit aid, not a lock.

Do not write outside the opened repository unless the user explicitly requests that external effect. Put every implicit
scratch copy, screenshot, log, and generated validation artifact under root `.tmp/` and remove it after use.

## Validation

Run `bash scripts/install.sh --check` after package changes. Exercise Claude Code only with `OH_MY_GUIDE_CLAUDE_DIR`
under project-root `.tmp/`. Exercise Codex only with both `OH_MY_GUIDE_CODEX_SKILLS_DIR` and `OH_MY_GUIDE_CODEX_DIR`
under `.tmp/`. Never install into the real home directory unless the user explicitly requests it. Do not stage, commit,
push, or write Git history without explicit authority.
