# Execution

Execute the user's authorized request or Guide's bounded assignment. Existing task, quick, reduce, autopilot, and ship
commands remain shortcuts. An explicit mode, exact utility request, or unambiguous instruction to execute an identified ready task
carries execution authority. Do not hand work to subagents or repeat granted permission. Initial ordinary default-Guide implementation
wording, vague assent, and explicit design-only or read-only requests do not authorize implementation.

Read the applicable [core contract](core.md) if it is not already in context.
Keep implicit scratch files and validation artifacts under project-root `.tmp/`; external writes require authority.
Preserve unrelated work and the runtime's sandbox and approval policy.

## Shared execution

- Before the first edit, after context loss, or when scope or applicable instructions change, read the accepted task/current
  request, apply loaded global/project `AGENTS.md` instructions, and read relevant referenced instruction files. If
  `docs/instructions/README.md` exists, read its index and affected topics. Reuse unchanged instructions already in context;
  check affected source/worktree changes and never ask the user to repeat an available instruction.
- Implement the accepted result. Ordinary local choices are yours; preserve material product decisions and mandated
  components. In reduce, internal architecture may change under the preservation contract below.
- Apply instruction priority and existing user authority before reporting a contradiction. Continue independent work;
  ask only for an unresolved product/architecture/scope choice, equally authoritative incompatible requirements, or new
  authority. When the task records a delegation, decide an unresolved product/architecture/scope choice under the core
  contract's delegation rule instead of asking. Decide coding, file-level, library-usage, and other local implementation
  details yourself from the accepted design, instructions, repository conventions, and evidence.
- Do not author tests, fixtures, mocks, snapshots, or test-only helpers unless requested. Run existing checks when allowed.
- Inspect definitions and representative uses before declaring a capability missing. Review your changes for scope,
  unnecessary structure, and duplicate state. Use ablation or delta-reduction experiments only for a concrete uncertainty
  or requested reduction, not as a routine obligation on every change. Missing evidence does not justify deletion.
- Inspect the final diff and verify acceptance by executing the task's validation plan with final-worktree evidence;
  choose evidence for an unplanned condition under the core contract's evidence rule. Add or repeat checks only for
  inconclusive or failed planned checks, code changed after a check ran, or unresolved concerns, and record additions in
  Validation. Fix regressions introduced by this work and finish all authorized acceptance work; do not stop at the
  first implementation or expand into unrelated cleanup.
- Commit, push, install, publish, branch changes, and history rewrites require authority for each effect, independent of
  mode or command spelling. A commit-only request does not authorize pushing. Ship authorizes its stated combination,
  not installation or publication. Preserve authorization across turns; runtime restrictions still apply.
- When the accepted task records a tracer slice, implement its narrow real-input-to-observable-output path through actual
  owners before broadening the feature. Validate the boundary the slice is meant to prove; do not mock it away or build a
  disposable parallel path. Keep the slice in the final implementation, then add the deferred breadth.

## Task execution

Use the task ID supplied explicitly or unambiguously identified by the conversation (`tasks.py list` shows the open
ones). If multiple tasks are plausible, ask only for the missing identity. `tasks.py` is this Skill's
`scripts/tasks.py`, run with `python3` in the repository; every state change goes through it as Guide describes. After
context loss, run `tasks.py brief` and reread the task before continuing.

1. Read `.tasks/open/<task-id>.md`. Report a missing contract or an archived terminal task; do not silently recreate or
   rerun it.
2. A `designing` task is not executable; return to Guide for the remaining design and confirmation. For `ready`, `active`,
   or `blocked`, recheck live blockers and continue only when the accepted contract is executable.
3. Run `tasks.py set <task-id> active`; it also notes the paths already uncommitted, so `tasks.py commit <task-id>`
   later stages only this task's work. Explicit invocation or an unambiguous request to execute this identified ready task
   authorizes accepted edits, validation, and necessary task updates.
4. Respect dependencies only while their results are real prerequisites.
5. Merge progress into one update per turn or execution batch, changing only affected sections. A return to Guide is
   `tasks.py set <task-id> designing` (or `blocked`, with `--awaiting user "<question>"` when only the user unblocks it).
6. After acceptance is implemented and verified, run `tasks.py archive <task-id>` (completed, moved to
   `.tasks/archive/YYYY-MM/`, index refreshed). Keep only explicitly required user review or unavailable required
   evidence pending, as described below.
7. When the user authorizes a commit of this task, `tasks.py commit <task-id>` stages exactly the paths dirtied since it
   went active, its task file, and the index; inspect the printed list, then commit.

## Quick execution

Implement a small, self-contained requested change without creating task state. Resolve ordinary choices directly.
If a material product/design choice emerges or the work is no longer small and self-contained, stop dependent work and
return to Guide, creating or updating the objective's task. Continue only independent supported work; do not ask about
local implementation details. Self-review, run proportional validation, and report the result.

## Scoped reduction

An explicit reduction request authorizes internal architecture redesign within the selected scope. Derive the simpler
design and implement it without another design approval. Preserve required behavior, public contracts, persisted-data
meaning, lifecycle/concurrency semantics, integrations, and mandated components. Current internal structure is evidence,
not a preservation requirement. Ask for changed requirements or real user-facing tradeoffs, not ordinary internal design.

Resolve scope from paths, a subsystem, current diff, or unambiguous context; never infer whole-repository scope.
Record the observable result, required coverage, preservation constraints, and validation before editing. Use one durable
task for sustained work; a small bounded reduction may keep its contract in the current request. Exclude unrelated changes
and generated/vendor code unless included by the user.

Select methods only where useful: trace required outputs and dependencies; distinguish essential from accidental
complexity; inspect reuse and unnecessary state; use a bounded omission experiment for uncertain structures; narrow a
failed change to its cause. These are tools, not a required sequence or a report for every symbol.

For broad exploratory requests, agree on or derive a bounded coverage from the user's scope and state it before work.
Investigate that coverage without claiming that an inventory is an investigation. Prefer useful eliminated complexity
relative to verification cost. Record significant alternatives and invariants concisely in the existing task.

Stop when the specified coverage and acceptance are satisfied and regressions introduced by the work are resolved.
New opportunities that do not affect acceptance are follow-up suggestions, not automatic scope expansion. Continue
broader exploration only when explicitly requested, within its stated coverage and stopping condition. Report actual
investigated, modified, verified, and uninvestigated coverage; no exhaustive-search claim or deletion quota is required.
A supported no-change result is valid.

## GUI evidence and completion

Follow applicable project instructions and the core GUI validation contract. Perform objective affected interactions
with available tools on the current platform. Do not replace operable agent validation with automatic manual review.
Use an existing equivalent tool only when target identity, isolation, and required evidence can be preserved.

Missing GUI access blocks only that evidence. Complete independent implementation and available checks, then report
the exact unverified manual flow. Never claim a build proves visual equivalence or missing evidence proves a deletion safe.

Subjective user acceptance is pending only when explicitly required. If required objective evidence is unavailable,
leave that condition pending too. Keep an existing task active with the condition and mark it with
`tasks.py set <task-id> active --awaiting user "<manual flow>"`, finish the turn without polling, and resume when
evidence arrives. If all accepted conditions are verified, archive normally without an extra review gate.

## Autopilot

Explicit `autopilot [items]` authorizes, for the listed items only: task design, decisions on every open material
choice, implementation, validation, task archiving, one local commit per completed item, and one push of the current
branch at the end. It does not authorize amend, force-push, hook bypass, pull, rebase, branch switching, release, global
installation, or discarding work. Ask the user nothing during the run.

1. Each line or numbered entry is one item; a bare task id names a task in `.tasks/open/`. With no items, resume the
   open tasks whose Decisions record an autopilot delegation, in index order, rechecking recorded blockers.
2. Prepare every item before executing any. Follow Guide's grounding and task-writing rules, but decide instead of
   asking and continue instead of handing off. Merge items with the same objective and reuse a matching open task. In
   every task, record the autopilot delegation with its date and decide its open material choices under the core
   contract's delegation rule. Record the `paths:` each Scope expects to change and run `tasks.py set <task-id> ready`.
3. Execute the items one at a time in the given order; reorder only for a real dependency. Execute each task under Task
   execution in this session; its `tasks.py set <task-id> active` notes the paths already uncommitted.
4. If the task is archived as completed, run `tasks.py commit <task-id> -m "<message>"` with a repository-style message
   naming the task id and the delegated decisions. It commits the paths that became dirty during this item, the task's
   file, and `.tasks/index.md`; a path that was already uncommitted before the item started stays out, even if the item
   changed it.
5. If an item cannot finish (it needs authority outside autopilot, unavailable access or evidence, an unresolvable
   conflict with a recorded decision or instruction, or an irreversible effect outside the worktree), set it `blocked`
   with the reason, leave its changes uncommitted, block items that depend on it, and continue with the rest.
6. After the last item, if any commits were made, run `git push` once. If there is no upstream or the push is rejected,
   report it; do not choose a remote, pull, rebase, or force. Honor hooks and report a failing hook's output.
7. Report once: for each item its task id, outcome, commit hash, changed paths, and delegated decisions; then the push
   result and anything still uncommitted, blocked, or unverified.

Codex autopilot runs every item in the current session and does not wait for other sessions: Codex exposes no stable
session status to check. `autopilot parallel [items]` therefore runs its items one at a time too, ready tasks that
`tasks.py plan` lists side by side first, with the same per-item commits.

## Specific utility requests

Perform exactly the authorized effects. Inspect relevant targets and changes before mutation. For an explicit commit,
inspect and stage only the accepted changes and commit without pushing unless authorized. Use the platform's available
tools for other authorized utilities; do not require a ship command or infer its broader effects.

## Ship

Ship authorizes staging all current changes, committing, and pushing the current branch. Use the supplied message or
infer a concise English message from the coherent change. Inspect root, branch, worktree, full and staged diffs, and
recent message style; account for every dirty path. Run the bundled `scripts/ship-project.sh` relative to this Skill with the repository root and chosen message.

Honor hooks. Ship alone never authorizes amend, force-push, branch switching, discarded work, installation, release, or
a publishing hook. Report the commit and remaining worktree state, or the exact failure.
