---
id: 20261216-codex-guide-paused-not-ready
status: completed
queue: current
depends_on: []
paths: [releases/codex/default-guide.md, releases/codex/skills/oh-my-guide/SKILL.md]
verified: 2026-12-16
created: 2026-12-16
updated: 2026-12-16
---
# Goal

Find why Codex Guide ended a turn in the vectori-island session with the task not ready and no follow-up

Then change the Codex release so a designing task's turn ends on a question or the ready handoff, not on a record.

## Acceptance

- In Codex, a turn that receives design input for a `designing` task ends on one of: a question asked through the
  question tool (in the reply where the host has none), the ready handoff with its command, or the user's own pause.
  It does not end on "recorded".
- That rule is in the always-loaded bootstrap, so it is present on every turn.
- The Codex Skill tells the agent to read each reference it uses whole.
- The Claude release and its installed effects are unchanged; `bash scripts/install.sh --check` passes.

## Design

### Verified facts (2026-12-16, from the session rollouts under `~/.codex/sessions/`)

- The session is `rollout-2026-12-16T10-36-42-01a27f7f…` (Codex Desktop, `cli_version` 0.178.0, model
  `gpt-6.3-astra`, effort medium, 14 turns, no compaction, reasoning summaries off).
- Turns 11 to 13 (11:26 to 11:31 EST) took design input for `20261216-night-shift-browser-ticket`. Each updated the
  task file and ended on a statement that it was recorded ("暂时保留为讨论方案", then a three-bullet list). The task
  stayed `designing`. Turn 14 is the user's "ready了吗？为什么又停下来了？"; the agent then wrote the remaining design
  and ran `tasks.py set … ready` within 26 seconds, with no new answer from the user. Nothing was blocking.
- Seven of the 14 turns edited or created a designing task and ended with neither a question nor a handoff. The
  session never called `request_user_input_async`, which its tool list contains.
- The installed Skill was byte-identical to `HEAD` (151cc50). Its `references/guide.md` forbids this ending
  ("Acknowledging an edit is only a progress update", "hand off immediately … Do not wait for the user to ask whether
  the task is ready").
- The session never read the Skill whole. Turn 1 ran `cat references/{core,guide}.md | head -100`, which returned
  only lines 1 to 100 of `core.md` (120 lines) and nothing of `guide.md`, then `head -14 guide.md`. Turn 3 read
  `guide.md` lines 1 to 63 and 110 to 126. Lines 64 to 109 (`Maintain the durable contract`) were never read. The
  driving rule (lines 19 to 34) was therefore in context from turn 3, 43 minutes and 8 turns before the failure.
- This is the only one of the 15 sessions since that install that truncated the reference files; the other 14 read
  them whole. `rtk cat` returns the files unaltered.
- The rules do work when applied: in `rollout-2026-12-15T09-04-52`, which read both files whole, the same model asked
  five questions through the tool, kept the turn open for the replies, and ended on the task command.
- The always-loaded bootstrap (`releases/codex/default-guide.md`) says a project objective "creates or updates a
  durable task immediately" and says nothing about asking or handing off. All seven stop turns did exactly that part:
  each one updated its task. Claude's block does say Guide "settles the user's choices, and hands off a ready task".

### Interpretation

- The step was skipped, not blocked: the agent recorded the input and treated the reply as finished.
- Two things in the package made that likely. The driving rule reaches the model only as a one-time tool read that
  `SKILL.md` does not require to be complete, and the one text present on every turn asks only for the record.
- The turn-11 message asked for an opinion ("你的看法呢"), and the reply was shaped as an answer to it. The agent
  stored the user's own design as an undecided proposal and asked nothing, which the rule also forbids.

### Unknown

- Why the model truncated the reads in this one session, and how much each factor contributed. The transcript shows
  what was in context and what was done, not the model's reasoning.
- Whether sessions that read the files whole and asked no questions (seven of them) had the same failure unnoticed or
  simply had no user-owned choice. Not classified.

### Fix

1. Bootstrap (`releases/codex/default-guide.md`): add the turn-ending rule in one or two sentences next to the record
   rule, stating the result only: while a task is `designing`, a turn ends on the next user-owned question, the ready
   handoff with its command, or the user's pause, and never on a record or acknowledgement. It refers to the Skill for
   how to ask and what ready means, so `references/guide.md` stays the one place for the procedure. Keep the phrases
   the installer checks for (`tasks.py brief`, `Do not ask the user to enter`).
2. `SKILL.md`: where it says to read `references/core.md` and select a route, require each reference in use to be read
   whole in one unfiltered read, with the reason (each is about 120 lines, and a partial read silently drops rules).

`references/guide.md` and `references/core.md` keep their rules; reword `Drive the design` only if the bootstrap
sentence would otherwise say the same thing twice in different words.

## Scope

Included: `releases/codex/default-guide.md`, `releases/codex/skills/oh-my-guide/SKILL.md`, and `README.md` only if its
description of the Codex bootstrap becomes untrue.

Excluded: the Claude release, `tasks.py`, the template, the installer, a Codex hook or any other new mechanism, and
installing into the real home (the fix reaches the user's own Codex only when they ask for `install.sh --codex`).

Both Codex files already carry the uncommitted `handoff` change from `20261216-session-handoff`; keep it.

## Execution slices

- [x] Reproduce first: replay the failing exchange against the current release in a scratch project under `.tmp/`
      and record whether a turn ends on "recorded" with the task still `designing`.
- [x] Add the turn-ending rule to the Codex bootstrap and the whole-file read rule to the Codex `SKILL.md`.
- [x] Replay the same exchange against the changed release and record the result.
- [x] Run the installer check and an isolated `--codex` install, then remove `.tmp/`.

## Current state

Completed 2026-12-16. Both fixes are in the Codex release, uncommitted, and not installed into the real home, so the
user's own Codex still runs the old text until they ask for `install.sh --codex`.

Left for the user: the two replay sessions Codex saved in its own history (ids under `Validation`), and the two
residual observations there (the "create the tasks first" turn, and the untested Desktop question dialog).

## Validation

Results, 2026-12-16. The replay ran `codex exec` (0.178.0, `gpt-6.3-astra`, medium effort, hooks disabled,
workspace-write sandbox) in a scratch git project under `.tmp/`, five turns per release: a status request, "create
these two tasks first", a design proposal ending "你的看法呢", a correction, and a confirmation.

- Isolation: `HOME` pointed at a scratch install of the Skill, and the prompt Codex rendered showed it resolving
  there. No flag makes Codex skip the real home's instruction block, so each scratch project carried its release's
  block as its own `AGENTS.md`; both runs therefore saw the old block once more than a real install would. The
  baseline was the release as it stood before this task's edit.
- Baseline reproduced the failure. On the confirmation (turn 5) the reply was "已确认并记录 … 已更新分享任务，尚未
  开始实现" with the task not ready and no question. Turn 3 asked a question; turn 4 asked one and kept it open.
- Changed release: turns 3, 4, and 5 each ended on one question with a recommended option and kept the turn open. No
  turn ended on a record after design input.
- Turn 2 ("先建好这两个task") ended the same way in both releases: tasks created, `designing`, no question. It gives
  no design input and reads as the user limiting the turn, so the acceptance does not cover it; whether Codex should
  ask its first question there is the user's call and is not changed.
- Whole-file read: the changed run read `SKILL.md` and both references with plain `cat` and made no filtered read. The
  baseline read them whole at turn 1 and then re-read `guide.md` through `head -45` and `head -50` at turn 2.
- Limits: one run per release, and model behavior varies, so this is evidence, not proof. `codex exec` has no question
  dialog, so questions arrived in the reply; the Desktop `request_user_input_async` path was not exercised. The
  original session's length and its truncated first read were not recreated.
- Package: `bash scripts/install.sh --check` passes. The isolated `--codex` install under `.tmp/` carried the new
  sentence in its instruction block and the read rule in `SKILL.md`. `.tmp/` is removed.
- Claude unchanged: `git diff` shows no change under `releases/claude/` from this task. `README.md` still describes
  the Codex block truthfully and is unchanged.
- Side effect outside the repository: Codex saved the two replay sessions in its own history,
  `01a27fc0-5661-7882-b832-c784fd00c8fa` (baseline) and `01a27fcb-adf0-7ab0-a4f9-163cb68a2284` (changed). They were
  left in place; `codex delete <id>` removes each. Nothing was added to `~/.codex/config.toml`.

## Decisions

- 2026-12-16: Apply both fixes: the turn-ending rule in the always-loaded bootstrap and the whole-file read rule in
  `SKILL.md`. The user chose this over either fix alone and over investigating further first.
