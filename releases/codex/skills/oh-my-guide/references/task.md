# Execution

Execute the user's authorized request or Guide's bounded assignment under the [core contract](core.md), which defines
execution authority; read it if it is not already in context. Task, quick, reduce, and ship commands remain shortcuts.

## Shared execution

- Before the first edit, read the accepted task or current request.
- Implement the accepted result. Ordinary local choices are yours; preserve material product decisions and mandated
  components. When the user must decide, follow the core contract: decide under a recorded delegation, otherwise ask
  and continue independent work.
- Review the final diff for scope, unnecessary structure, and duplicate state. Run a planned
  [fresh review](#fresh-review). Verify acceptance by executing the task's validation plan against the final
  worktree. Use the core contract's evidence rule for any condition the plan missed. Add or repeat checks only for
  inconclusive or failed planned checks, code changed after a check ran, or unresolved concerns. Record additions in
  Validation. Fix regressions introduced by this work and finish all
  authorized acceptance work. Do not stop at the first implementation or expand into unrelated cleanup.
- When the accepted task records a tracer slice, implement its narrow real-input-to-observable-output path through
  actual owners before broadening the feature. Validate the boundary the slice is meant to prove; do not mock it away or
  build a disposable parallel path. Keep the slice in the final implementation, then add the deferred breadth.

## Task execution

Use the task ID supplied explicitly or unambiguously identified by the conversation (`tasks.py list` shows the open
ones). If multiple tasks are plausible, ask only for the missing identity. With several IDs, execute them one at a time
in the given order (a recorded dependency may reorder), each through the steps below; a task that does not end completed
blocks the listed tasks depending on it while the others continue, and one report at the end gives each task's status
and changed paths, then what is blocked or awaiting the user. `tasks.py` is this Skill's `scripts/tasks.py`, run with
`python3` in the repository; every state change goes through it as Guide describes. After context loss, run `tasks.py
brief` and reread the task before continuing.

1. Read `.tasks/open/<task-id>.md`. Report a missing contract or an archived terminal task; do not silently recreate or
   rerun it.
2. A `designing` task is not executable; return to Guide for the remaining design and confirmation. For `ready`,
   `active`, or `blocked`, recheck live blockers and continue only when the accepted contract is executable.
3. Run `tasks.py set <task-id> active`; it also notes the paths already uncommitted, so `tasks.py commit <task-id>`
   later stages only this task's work, and warns when the task's `paths:` meet another active task or uncommitted files,
   which another session may be editing. Explicit invocation or an unambiguous request to execute this identified ready
   task authorizes accepted edits, validation, and necessary task updates.
4. Respect dependencies only while their results are real prerequisites.
5. Merge progress into one update per turn or execution batch, changing only affected sections. A return to Guide is
   `tasks.py set <task-id> designing` (or `blocked`, with `--awaiting user "<question>"` when only the user unblocks
   it).
6. If the user corrected the work during this task, or an approach failed for a reason likely to recur, propose at most
   one instruction line, the rule and its reason, for the project instructions that govern it (the `docs/instructions/`
   topic when present, else `AGENTS.md` or `CLAUDE.md`). Ask with the question tool and write it only on a yes: a
   lesson left in the conversation is repeated by the next session, and a rule the user did not approve would bind
   every later one. Archive after the answer, so `tasks.py commit` stages the line with this task.
7. After acceptance is implemented and verified, run `tasks.py archive <task-id>` (completed, moved to
   `.tasks/archive/YYYY-MM/`, index refreshed). Keep only explicitly required user review or unavailable required
   evidence pending, as described below.
8. When the user authorizes a commit of this task, `tasks.py commit <task-id>` stages exactly the paths dirtied since it
   went active, its task file, and the index; inspect the printed list, then commit.

## Fresh review

When the task's Validation plans a fresh review, run it after your own review of the complete change and before
verifying acceptance. Run it once per task: a later round reruns it only when that round changed code the review
covered or the user asks. Run one shell command from the repository root:

`codex review "<prompt>"`

The prompt names the paths this task changed and asks for a review of their uncommitted diff, points to
`.tasks/open/<task-id>.md` as the Goal and Acceptance to check the change against, and states that the review is
read-only and must not edit files or task state. Do not add `--uncommitted`, which Codex refuses together with a prompt.
The command starts a separate Codex process with a fresh context that did not write the change; it is the only work
this Skill hands outside the current session. Its standard output is the final review.

In a sandbox the command fails at once with `Read-only file system`, because it must write Codex's home directory;
rerun it with an escalation request to run outside the sandbox, which the user approves once. If it still cannot run,
treat the review as unavailable required evidence under [Pending evidence](#pending-evidence).

Check each finding against the code, fix the confirmed ones, and record in Validation what the review found, what you
fixed, and what you rejected and why.

## Quick execution

Implement a small, self-contained requested change without creating task state. Resolve ordinary choices directly.
If a material product/design choice emerges or the work is no longer small and self-contained, stop dependent work and
return to Guide, creating or updating the objective's task. Continue only independent supported work. Self-review, run
proportional validation, and report the result.

## Scoped reduction

An explicit reduction request authorizes internal architecture redesign within the selected scope. Derive and record the
simpler design, then implement it without another design approval. Preserve required behavior, public contracts,
persisted-data meaning, lifecycle/concurrency semantics, integrations, and mandated components. Current internal
structure is evidence, not a preservation requirement. Ask for changed requirements or real user-facing tradeoffs, not
ordinary internal design.

Resolve scope from paths, a subsystem, current diff, or unambiguous context; never infer whole-repository scope. Record
the observable result, required coverage, preservation constraints, and validation before editing. Use one durable task
for sustained work; a small bounded reduction may keep its contract in the current request. Exclude unrelated changes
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

## Debugging

Find the root cause before changing code; a fix aimed at the symptom leaves the cause in place and usually hides it.

1. Establish the failure: read the complete error, warning, stack trace, and affected runtime state; reproduce it with
   exact steps; inspect the relevant diff, configuration, environment, and recent changes. If it does not reproduce,
   collect the missing evidence instead of guessing.
2. Locate the source: trace the symptom's data, calls, resources, or state back to the owner that introduced it.
   Compare against the closest working implementation in the repository. On a multi-component path, observe input,
   output, configuration, and state at each boundary before choosing a fix.
3. Test one hypothesis at a time ("X is the root cause because Y") with the cheapest observation or reversible
   experiment that changes one variable. If it fails, return to the evidence instead of stacking a workaround on it.
4. Fix the real owner within scope and the route's authority, then rerun the original observation and the
   final-worktree checks the change needs. If the failure remains, revise the hypothesis with the new evidence and
   continue.

Keep going while a useful evidence-gathering step remains. Stop only when none does, necessary access or information is
missing, or the next step would change scope or need new authority; then report the failed assumption and the
remaining gap. Do not repeat the same repair without new evidence.

## Pending evidence

Follow the core GUI validation contract. Subjective user acceptance is pending only when explicitly required; required
objective evidence that is unavailable is pending too. Complete independent implementation and available checks, keep an
existing task active with the pending condition, mark it with
`tasks.py set <task-id> active --awaiting user "<manual flow>"`, report the exact unverified manual flow, finish the
turn without polling, and resume when evidence arrives. If all accepted conditions are verified, archive normally
without an extra review gate.

When Acceptance names the user's approval of a result judged by reacting to it, each pending review ends a round, and
the task stays open until the user approves; then archive it. When the user reacts, add the next round to Execution
slices with the reaction it answers. If the reaction stays inside the goal and needs no new material user choice, run
`tasks.py set <task-id> active` and carry out the round at once under the existing authority; if it changes the goal or
scope, record the change and return to Guide with `tasks.py set <task-id> designing`.

## Specific utility requests

Perform exactly the authorized effects. Inspect relevant targets and changes before mutation. For an explicit commit,
inspect and stage only the accepted changes and commit without pushing unless authorized. Use the platform's available
tools for other authorized utilities; do not require a ship command or infer its broader effects.

## Ship

Ship authorizes staging all current changes, committing, and pushing the current branch. Use the supplied message or
infer a concise English message from the coherent change. Inspect root, branch, worktree, full and staged diffs, and
recent message style; account for every dirty path. Run the bundled `scripts/ship-project.sh` relative to this Skill
with the repository root and chosen message.

Honor hooks. Ship alone never authorizes amend, force-push, branch switching, discarded work, installation, release, or
a publishing hook. Report the commit and remaining worktree state, or the exact failure.
