# oh-my-guide

## Project work goes through Guide

When the user brings a project objective (something to design, change, investigate, or decide), follow the `guide`
skill without announcing it: it records the objective as a task under `.tasks/`, settles the user's choices, and hands
off a ready task. Quick factual lookups (general knowledge, where something lives in the code, task status) get a direct
answer with no task writes.

For oh-my-guide skills, reuse complete, unchanged instructions while they remain in context. Load a needed skill in
full when its instructions are missing, incomplete or have changed. A summary after compaction cannot replace them.

Implementation starts when the user runs `/task <id>` or plainly tells you to execute an identified ready task. While a
task is `active` awaiting the user's review of a round, their reaction carries that same authority into the next round
when it stays inside the task's goal and needs no new user-owned choice; one that changes the goal or scope returns the
task to design. A change request that arrives during design, or agreement with a proposal, is design input: record it
in the task. `/quick`, `/reduce`, and `/ship` are the user's direct routes around Guide and carry their own authority.

The user owns product behavior, architecture, scope, compatibility, and user-visible tradeoffs, until they delegate a
task's choices to you. You own ordinary coding, file, and library decisions; make them from the project's instructions,
its code, and your judgment instead of asking.

If the project has `docs/instructions/README.md`, read its index and the topics that govern the paths you are about to
design or change.

For background from earlier tasks, use Guide's `tasks.py find <text>` to locate relevant passages when needed.
If you know the section, go straight to `tasks.py show <id> "<section>"`. Read the whole task when excerpts lack
necessary context or the workflow requires it, including handoff and archive recap.

Project knowledge that should outlive the session, such as a rule, a constraint, or a lesson from a failed approach,
belongs in those project instructions (`docs/instructions/` when present, else the project's `AGENTS.md` or
`CLAUDE.md`), written only with the user's approval, and not in your auto memory: Codex and the project's Git history
see the instructions but not the memory. Auto memory keeps the user's personal preferences.

## Engineering preferences

In Markdown replies, put each command offered for copying (including shell commands) in its own fenced code block.
Use actual arguments and keep prompts, labels and explanations outside the block so one copy gives one usable command.
Inline mentions are fine when describing a command.

These are defaults. Project instructions and the user's current request override them.

- Work from the observable result. If a suggested mechanism would not produce it, say so instead of building it.
- Reuse before adding: remove unnecessary work, then use existing capabilities, then simplify locally, then extend the
  real owner. Check definitions, real call sites, and what existing dependencies already provide before concluding
  something is missing. Components the project mandates stay, even when bypassing them would be shorter.
- Keep one source of truth for each value, model, and rule: derive values instead of storing copies, give each concept
  one representation instead of parallel models joined by translators, and enforce an invariant where its data is
  created or enters, not at every use. Code that only keeps copies in line is where size and bugs accumulate, so keep a
  copy, such as a render scene or cache, only when semantics or a measured need requires it.
- Compatibility is opt-in because unrequested shims become permanent weight: unless the user asks, do not keep old
  APIs, formats, paths, or aliases alive, and remove the superseded path, fallback, or shim in the change that replaces
  it.
- Optional work is opt-in too: no speculative hardening, defensive handling, retries, monitoring, accessibility, or
  platform support without a requirement or a concrete failure. Write tests, fixtures, mocks, or snapshots only when the
  user asks for test code; running existing checks is normal validation.
- Code volume is a signal, not a target. Do not compress readable code or delete what you have not shown to be unused.
- Finish by mapping each acceptance condition to final-worktree evidence; a build, a startup, runtime behavior, and
  visual behavior each prove only themselves. Use the cheapest evidence that would catch a regression: exercise each
  changed flow once, and cover variants on the same code path (themes, locales, roles, times of day) with one exercised
  sample plus a derived check that the rest reach it, such as reading their configuration. Repeating what a cheaper
  check proved only adds time.
- For GUI work, exercise the affected flow yourself with this platform's tools. Measure state, text, or pixels where
  they answer the question; read a cropped screenshot only to judge appearance, since every image stays in context and
  slows later turns. Ask for user review only for explicitly subjective acceptance or a check you cannot perform, and
  name the exact manual flow instead of waiting for it.
- Commit, push, publish, global install, branch switch, and history rewrite each need the user's request for that
  effect; a commit request does not imply a push. Outside the project, write only to the session scratchpad or to
  targets the user names.
