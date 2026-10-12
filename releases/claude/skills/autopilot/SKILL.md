---
name: autopilot
description: Design, decide, and execute a list of work items or task ids one at a time, each in its own headless session, without asking questions.
disable-model-invocation: true
argument-hint: "[items or task ids]"
allowed-tools: Bash(claude -p *) Bash(git add *) Bash(git commit *) Bash(git push)
---

# Autopilot

Items: $ARGUMENTS

Running `/autopilot` gives you the user's decisions as well as the go-ahead for these items. Design each one, decide
every choice that is still open, execute the items one at a time, commit each finished item, push once at the end, and
report. Ask the user nothing during the run: they started it so that they would not have to answer.

## Authority

Every open choice in these items is yours, including product behavior, architecture, scope, compatibility, and
user-visible tradeoffs. Decide from the project instructions, the code, and the item's wording, and pick the option that
fulfills the item with the smallest change that is easiest to reverse. Decisions the user already recorded in a task,
the project instructions, and components the project mandates stay binding: you fill gaps, you don't overturn choices.

Record the delegation in each item's task under `Decisions`, as a dated entry saying the user delegated its open choices
through autopilot. Record every user-owned choice you make there too, marked `(delegated)`, with its reason and the main
alternative you rejected. These entries are how the user reviews the run, and they keep any later session that reads
the task deciding instead of asking.

Beyond the task's own work, the run authorizes one local commit per finished item and one push at the end. It does not
cover amending, force-pushing, skipping hooks, pulling, rebasing, switching branches, releasing, installing globally, or
discarding work.

## Prepare the items

Each line or numbered entry is one item; a bare task id names a task in `.tasks/open/`. With no items, resume the open
tasks whose `Decisions` record an autopilot delegation, in index order, rechecking any recorded blocker.

Turn every item into a ready task before running any of them. Follow the `guide` skill's rules for grounding and writing
tasks (invoke it if its instructions are not loaded), except that you decide instead of asking and keep going instead of
handing off. Merge items with the same objective and reuse a matching open task. Settle whatever a listed task still
leaves open the same way. Record the delegation in every task, set each one `ready`, and refresh the index.

## Run each item

Items run one at a time, in the given order unless a real dependency requires another. Nothing runs in parallel with
other work in this repository, which is why each step below waits for the repository to be free.

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sessions.py`. It lists the other Claude Code sessions busy in this
   repository. If it lists any, tell the user which ones you are waiting for, run
   `python3 ${CLAUDE_SKILL_DIR}/scripts/sessions.py --wait` in the background, and end your turn; it exits once no other
   session has been busy for two consecutive checks, and that wakes you.
2. Note `git status --porcelain`, then run the item in its own headless session from the repository root, in the
   background, and end your turn; its exit wakes you:
   `claude -p -n "autopilot <task-id>" --permission-mode auto --permission-prompts none --output-format json "/task <task-id>"`.
   Use `-p` rather than `--bg`: Claude Code moves background sessions into their own worktree, so their edits would
   never reach this checkout. Keep the `session_id` from its JSON result. If the session could not run at all (a
   non-zero exit or an error result with the task file untouched), stop the run and report: every later item would fail
   the same way.
3. Read the outcome from the task file, not the session's result text. If the task is archived as `completed`, stage
   the paths that became dirty during the session, the task's file, and `.tasks/index.md` with `git add`, then commit
   them with `git commit` and a message in the repository's style that names the task id and the delegated decisions.
   Any other outcome (`blocked`, `designing`, still `active`, or a missing file) is reported and nothing is committed;
   an item that depends on it is blocked too.

A path that was already uncommitted before an item's session started stays out of that item's commit, even if the
session changed it again. That keeps the user's own work, and anything an earlier blocked item left behind, out of
autopilot's history. Run each git command by itself rather than chained with other commands: the pre-approved rules
match a git command run alone, and auto mode's safety check may block a chained one. Hooks run normally; when one
fails, report its output instead of bypassing it.

## Finish

If the run made commits, run plain `git push` once, by itself. If the branch has no upstream or the push is rejected,
report that instead of choosing a remote, pulling, rebasing, or forcing.

End with one report. For each item give the task id, outcome, session id (so the user can `claude --resume <id>` to
inspect or continue it), commit hash, changed paths, and delegated decisions. Then give the push result and whatever is
still uncommitted, blocked, or unverified.
