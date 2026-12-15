---
id: 20261214-codex-initiative
status: completed
queue: current
depends_on: []
paths: [releases/codex/*]
created: 2026-12-14
updated: 2026-12-15
---
# Goal

Find why the Codex release of oh-my-guide shows less initiative than the Claude Code release, and change the Codex text so it drives work as proactively.

## Acceptance

- In Guide, Codex does the design work it owns (reading, investigating, drafting and revising the task, opening the
  next task) in the same turn instead of proposing it and waiting for "OK".
- A turn ends only on a user-owned question with a recommendation, the ready handoff, or a direct answer.
- Codex does not ask what the conversation, the tasks, or the instructions already answer, and does not re-ask for
  authority the user already gave.
- The design-only boundary and the explicit `task` handoff stay as they are; the Claude release is unchanged.
- `bash scripts/install.sh --check` passes, and the user's real Codex install matches the repo release.

## Design

### Verified facts (2026-12-14)

- The installed Codex Skill (`~/.agents/skills/oh-my-guide`, and the block in `~/.codex/AGENTS.md`) dates from
  2026-10-15 and differs from `releases/codex/`: it has no `tasks.py`, no Candidates section, and the older bootstrap.
  The Claude install (`~/.claude/skills/`) matches the repo (2026-12-06). The user's December Codex sessions therefore
  ran a release two months behind the Claude one.
- Text differences in the current repo that bear on initiative:
  - Reading: Claude Guide says "Read anything and run read-only commands freely"; Codex `core.md` and `guide.md` gate
    reading instead ("Do not perform a full repository preflight", "read history only for historical questions",
    "only when it can change the current design").
  - Asking: Claude Guide leads with deciding ("Decide your own choices… record the consequential ones"), then asks with
    a recommendation first. Codex `core.md` "Resolve decisions within authority" leads with "Ask only when…" followed by
    a list of ask triggers, and `guide.md` frames design as "Ask the core contract's material questions progressively".
  - The execution-authority restriction (vague assent does not authorize) is stated four times: `default-guide.md`,
    `SKILL.md`, `core.md`, `guide.md`. Claude states it once.
  - Debugging: Claude has a `debugging` Skill (reproduce, trace to owner, one hypothesis, fix, keep going until no
    evidence step remains). Codex has no equivalent route.

### Session evidence from December 12 and 14, 2026 with the October install

- In 12 turns Codex suggested the next step and stopped. The user had to agree or restate the step.
  In one session the user also had to ask for the next plan.
- Codex asked about a role the user had already described and who should implement a phase already assigned to Claude.
- Staying design-only and handing coding to Claude was the user's own choice in that project, so it is not a defect.
- Codex recommends often (69 of 104 final messages). It never cited a rule when it stopped, so the rule links are
  interpretation.
- The suspected phrases ("vague assent", "full repository preflight", one question at a time) are in both the
  installed copy and the current repo, so updating the install alone would not remove the pattern.

### Change (Codex release only; scope 1–5 accepted 2026-12-14)

1. `guide.md`, a new "drive the design" rule. Design work Guide may do without the user is done now, not proposed.
   Agreement to a recommended next step starts it without restating it. Before asking, check the conversation, the
   tasks, and the instructions for the answer. A turn ends only on a user-owned question, the ready handoff, or a
   direct answer. Claude gets this from Claude Code's own "when you have enough information to act, act"; Codex has no
   built-in equivalent, so the Codex text must say it.
2. Reading. Replace the gating text ("Do not perform a full repository preflight", "read history only for…", "only
   when it can change the current design") with Claude's license: read anything and run read-only commands freely,
   reuse what is in context, and stop once the question is answered.
3. `core.md` "Resolve decisions". Lead with deciding owned choices, then asking. Replace "Silence or vague assent does
   not settle a material choice" with: a yes to a specific recommendation settles that choice but does not authorize
   implementation.
4. State the execution-authority rule once (`core.md`, plus the handoff in `guide.md`). Drop its restatements from
   `default-guide.md` and `SKILL.md`, and trim the extra "only/never" qualifiers that restate other rules.
5. Parity: a Debugging section in `references/task.md` mirroring Claude's `debugging` Skill (reproduce, trace
   to the owner, one hypothesis at a time, keep going until no evidence step remains).

After the text change, run `bash scripts/install.sh --codex` into the real Codex home (requested by the user on
2026-12-14). It refreshes `~/.agents/skills/oh-my-guide`, its manifest, and the marked block in `~/.codex/AGENTS.md`.


## Scope

`releases/codex/default-guide.md`, `releases/codex/skills/oh-my-guide/SKILL.md`, and
`releases/codex/skills/oh-my-guide/references/{core,guide,task}.md`, plus the real Codex reinstall. Not the Claude
release, `tasks.py`, the template, or `install.sh`. Write each rule once, with its reason where the reason prevents
misreading, and remove the text it supersedes; do not add new prohibitions to balance the new initiative.

## Execution slices

- [x] Edit the Codex text for changes 1–4 (`guide.md`, `core.md`, `SKILL.md`, `default-guide.md`).
- [x] Add the Debugging section to `references/task.md` and route bug, failure, and unexpected-behavior diagnosis to
      it from `SKILL.md`.
- [x] Run `install.sh --check` and a scratch install under `.tmp/`. Then run the real `install.sh --codex` and the
      replay check.

## Current state

Implemented and installed on December 14. The [dialog follow-up](20261215-codex-guide-dialogs.md)
replaced the turn-ending rule and extended validation through the ready handoff.

## Validation

Results (2026-12-14):

- Changes 1–5: the final `git diff releases/codex` was reviewed against Design. "full repository preflight",
  "Silence or vague assent", and "progressively" are gone; "vague assent" appears only in `core.md`.
- Claude release unchanged: `git diff --stat releases/claude` is empty.
- `bash scripts/install.sh --check` passes. A scratch install under `.tmp/` matched the repo.
- Real install: `~/.agents/skills/oh-my-guide` matches the release apart from the manifest. The marked block in
  `~/.codex/AGENTS.md` equals `default-guide.md`, and the lines outside it are unchanged.
- Replay: one `codex exec` run in a scratch repo, sending "OK, let's do that." to a `designing` task whose next step
  was a recommended Design draft. Codex read `todo.py` and filled Acceptance, Design, Scope, slices, and Validation in
  that run. It left code untouched and ended on a single user-owned question with its recommendation. This is one
  sample, and the old text was not replayed for comparison.
- Scratch files removed.

## Decisions

- 2026-12-14: Scope is changes 1–5 in Design, including the Debugging section (user).
