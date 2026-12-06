---
name: autopilot
description: Design, decide, and execute a list of work items or task ids, each in a fresh foreground subagent (with "parallel", disjoint ones side by side in worktrees), without asking questions.
disable-model-invocation: true
argument-hint: "[parallel] [items or task ids]"
allowed-tools: Bash(git add *) Bash(git commit *) Bash(git push) Bash(git merge *) Bash(git worktree remove *) Bash(git branch -d *)
---

# Autopilot

Items: $ARGUMENTS

Running `/autopilot` gives you the user's decisions as well as the go-ahead for these items. Design each one, decide
every choice that is still open, execute the items one at a time, commit each finished item, push once at the end, and
report. Ask the user nothing during the run: they started it so that they would not have to answer.

Items run under this session's permission mode. If this session is not in auto mode or another mode without permission
prompts, tell the user at the start that every approval prompt will pause the run until they answer it.

## Authority

Every open choice in these items is yours, including product behavior, architecture, scope, compatibility, and
user-visible tradeoffs. Decide from the project instructions, the code, and the item's wording, and pick the option that
fulfills the item with the smallest change that is easiest to reverse. Decisions the user already recorded in a task,
the project instructions, and components the project mandates stay binding: you fill gaps, you don't overturn choices.

Record the delegation in each item's task under `Decisions`, as a dated entry saying the user delegated its open choices
through autopilot. Record every user-owned choice you make there too, marked `(delegated)`, with its reason and the main
alternative you rejected. These entries are how the user reviews the run, and they keep any later session that reads
the task deciding instead of asking.

Beyond the task's own work, the run authorizes one local commit per finished item and one push at the end; a parallel
run also authorizes what its section below names. It does not cover amending, force-pushing, skipping hooks, pulling,
rebasing, switching branches, releasing, installing globally, or discarding work.

## Prepare the items

`tasks.py` below is `python3 ${CLAUDE_SKILL_DIR}/../guide/scripts/tasks.py`, the ledger's bookkeeping tool. A leading
`parallel` selects the parallel run below and is not an item. Each line or numbered entry is one item; a bare task id
names a task in `.tasks/open/`. With no items, resume the open tasks whose `Decisions` record an autopilot delegation,
in index order, rechecking any recorded blocker.

Turn every item into a ready task before running any of them. Follow the `guide` skill's rules for grounding and writing
tasks (invoke it if its instructions are not loaded), except that you decide instead of asking and keep going instead of
handing off. Merge items with the same objective and reuse a matching open task. Settle whatever a listed task still
leaves open the same way. Record the delegation and the `paths:` its Scope expects to change in every task, and run
`tasks.py set <task-id> ready` for each.

## Run each item

Without `parallel`, items run one at a time, in the given order unless a real dependency requires another. Nothing runs
in parallel with other work in this repository, which is why each step below waits for the repository to be free.

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sessions.py`. It lists the other Claude Code sessions busy in this
   repository. If it lists any, tell the user which ones you are waiting for, run
   `python3 ${CLAUDE_SKILL_DIR}/scripts/sessions.py --wait` in the background, and end your turn; it exits once no other
   session has been busy for two consecutive checks, and that wakes you.
2. Run the item in a fresh general-purpose subagent in the foreground at high effort (the Agent tool with
   `subagent_type: general-purpose`, `run_in_background: false`, and `effort: "high"`), with this prompt:

   > Read `${CLAUDE_SKILL_DIR}/../task/SKILL.md` and follow it for task `<task-id>`. Its `Decisions` record that the
   > user delegated its open choices through autopilot, so decide instead of asking. End with the task's final status,
   > the changed paths, and the delegated decisions.

   In the foreground, this session stays visibly working, the user can watch the item's tool calls and interrupt it, and
   its result returns into this turn. The subagent starts with a fresh context and has every tool this session has.
   It runs at high effort whatever this session uses: the decisions that need the most reasoning were made here while
   preparing the items, and most of an item's turns are builds and GUI steps, where more reasoning adds time without
   changing the result.
   Don't use `claude -p`: a headless session lacks the desktop app's tools, such as the built-in browser and the
   terminal panel, and hides its progress behind a background shell. Don't use `claude --bg` either: Claude Code moves
   background sessions into their own worktree, so their edits would never reach this checkout. If the subagent ends in
   an error and the task file is untouched, stop the run and report: every later item would fail the same way.
3. Read the outcome from the task file, not the subagent's result text. If the task is archived as `completed`, run
   `tasks.py commit <task-id> -m "<message>"` with a message in the repository's style that names the task id and the
   delegated decisions. It commits the paths that became dirty since the item's `/task` set it active, the task's file,
   and `.tasks/index.md`. Any other outcome (`blocked`, `designing`, still `active`, or a missing file) is reported and
   nothing is committed; an item that depends on it is blocked too.

A path that was already uncommitted before an item started stays out of that item's commit, even if the item changed
it again. That keeps the user's own work, and anything an earlier blocked item left behind, out of autopilot's history.
Run each git command by itself rather than chained with other commands: the pre-approved rules match a git command run
alone, and auto mode's safety check may block a chained one. Hooks run normally; when one fails, report its output
instead of bypassing it.

## Parallel run

`/autopilot parallel` runs ready items whose `paths:` overlap neither each other nor uncommitted files at the same time,
each in its own git worktree, so a long item no longer holds up an unrelated one. Running at once costs memory and CPU
for every build, so at most N items run together: N is the number the project's instructions give for parallel
autopilot items, else 2. Coordination stays advisory: `tasks.py plan` reads the task files, and nothing is locked.

Besides the per-item commits, a parallel run authorizes one commit of the prepared task files, merging each completed
item's branch into the current branch, and removing a merged item's worktree and branch.

1. After preparing the items, wait for the other sessions as in step 1 above. Worktrees start from the last commit, so
   stage the prepared items' task files, `.tasks/context.md` if it is new, and `.tasks/index.md` with `git add`, and
   commit them with `git commit` and a message naming the task ids.
2. Run `tasks.py plan`. From the run's items it lists side by side, start up to N, in one message, each as a foreground
   subagent of the kind step 2 above uses with `isolation: "worktree"` added, and this prompt:

   > You work in your own git worktree. Read `${CLAUDE_SKILL_DIR}/../task/SKILL.md` and follow it for task
   > `<task-id>`. Its `Decisions` record that the user delegated its open choices through autopilot, so decide instead
   > of asking. If you archive it as `completed`, commit it on your branch with
   > `python3 ${CLAUDE_SKILL_DIR}/../guide/scripts/tasks.py commit <task-id> -m "<message>"`, a message in the
   > repository's style naming the task id and the delegated decisions. End with the task's final status, your worktree
   > path and branch, the changed paths, and the delegated decisions.

3. When the batch returns, read each item's outcome from the task file in its worktree. Merge the completed items'
   branches one at a time with `git merge --no-edit <branch>`. When `.tasks/index.md` is the only conflict, run
   `tasks.py index`, `git add .tasks/index.md`, and `git commit --no-edit`, because the index is derived from the task
   files. Any other conflict: `git merge --abort`, and report the item with its branch. After a clean merge, remove its
   worktree with `git worktree remove <path>` and its branch with `git branch -d <branch>`. An item that did not
   complete keeps its worktree and branch, and is reported with both.
4. Once the batch is merged, run the combined checks once on the merged tree: the checks the merged tasks' `Validation`
   and the project's instructions name. Items that pass alone can still break together; report a failure with the items
   merged in that batch, and don't revert or start the next batch until it is understood.
5. Repeat from `tasks.py plan` until none of the run's items is listed side by side. The rest (overlapping paths,
   unrecorded paths, or a dependency) then run one at a time as in "Run each item" above.

## Finish

If the run made commits, run plain `git push` once, by itself. If the branch has no upstream or the push is rejected,
report that instead of choosing a remote, pulling, rebasing, or forcing.

End with one report. For each item give the task id, outcome, commit hash, changed paths, and delegated decisions; for a
parallel run, also any branch or worktree left behind and the combined checks' result.
Then give the push result and whatever is still uncommitted, blocked, or unverified.
