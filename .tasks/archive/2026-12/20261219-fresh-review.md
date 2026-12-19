---
id: 20261219-fresh-review
status: completed
queue: current
depends_on: []
paths: [releases/claude/skills/task/SKILL.md, releases/claude/skills/guide/SKILL.md, releases/codex/skills/oh-my-guide/SKILL.md, releases/codex/skills/oh-my-guide/references/*.md, README.md, AGENTS.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

A risky change is reviewed by a fresh context that did not write it before its task completes, and the executor fixes
what that review confirms. From `20261219-agentic-practice-review` proposal 2 (user, 2026-12-19).

## Acceptance

1. Guide plans the review in `Validation` when a change crosses boundaries, touches persistence or concurrency, or is
   large; the user can ask for it on any task. Tasks without it pay nothing.
2. Claude: `/task` runs the review in a fresh context on the task's changed paths with the task's Goal and Acceptance
   as reference; the executor checks each finding against the code, fixes the confirmed ones, and records in
   `Validation` what was found and fixed.
3. Codex: the same result through Codex's built-in `codex review` run as a separate process from inside the task
   (fresh context, no subagent); its first use in a session may need one network approval in the sandbox. The Codex
   Skill's no-subagent rule names this review as its one exception.
4. The Codex release still passes `install.sh --check` and installs under `.tmp/`; AGENTS.md states any deliberate
   difference.

## Design

Facts (2026-12-19):
- Claude Code 2.1.353 ships a model-invocable `code-review` skill: correctness review of the current diff or a path
  target, levels low to max (max and ultra only on the user's explicit request).
- Codex CLI 0.179.0 has `codex review [--uncommitted | --base <branch> | --commit <sha>] [PROMPT]`, non-interactive.
  `--uncommitted` cannot be combined with a PROMPT; a prompt alone that names the paths and asks for their uncommitted
  diff reviews them. Its stdout is the final review only; the transcript goes to stderr.
- The Codex Skill deliberately hands no work to subagents. Codex `multi_agent` is on (deprecated), `multi_agent_v2`
  off.

Tracer results (2026-12-19, scratch repo under `.tmp/`):
- Claude: from inside a multi-id `/task` subagent, `code-review` runs as a forked execution and returns JSON findings.
  Args `high <path> -- also check the change against the Goal and Acceptance in <task file>` work: it found a seeded
  defect visible only against Acceptance (a shipment never appended to the audit list).
- Codex: `codex review "<prompt>"` found a seeded defect (`have + qty` for `have - qty`). Run from a `codex exec`
  session in the workspace-write sandbox it fails at once with "failed to initialize in-process app-server client:
  Read-only file system" (it must write Codex's home), not for lack of network; with one approved escalation to run
  outside the sandbox it succeeds. The user's own config is `danger-full-access`, where no approval is needed.
- The nested Codex reviewer loads the global oh-my-guide block and Skill too, so the prompt states that the review is
  read-only.

Proposal (agent):
- Reuse each runtime's built-in reviewer instead of writing a reviewer prompt.
- The review is evidence in the Validation plan, not a routine step, so AGENTS.md's "no routine acceptance gate" stays
  true.
- First slice is a tracer in a scratch repo: the Codex reviewer runs from inside a Codex task and its findings come
  back; a Claude multi-id subagent runs `code-review`.

Codex subagents stay unused (user asked 2026-12-19 whether to enable them now; agent: not for this task, since `codex
review` gives the fresh context without them, and community reports through 2026 describe `multi_agent_v2`
regressions and config flags overridden by model metadata). Revisit as its own task if Codex multi-id `/task` should
get a fresh context per task.

## Scope

Claude Guide (Validation plan) and Task (Finish); Codex `SKILL.md` (workflow boundary), `guide.md`, `task.md`, maybe
`core.md`; README; AGENTS.md's sentence that Codex's Skill hands no work to subagents.

## Execution slices

- [x] Tracer: both reviewers run from inside a task in a scratch repo under `.tmp/` (results in Design).
- [x] Claude text: Guide plans the review; Task Finish step 2 runs `code-review`.
- [x] Codex text: `guide.md` plans it; `task.md` Fresh review section; `SKILL.md` names the exception.
- [x] README and AGENTS.md; checks.

## Current state

Done. All slices complete and validated; nothing open.

## Validation

- `bash scripts/install.sh --check` passes; isolated installs under `.tmp/` match their sources (manifest aside).
- Acceptance 1: Claude `guide/SKILL.md` and Codex `guide.md` plan the review under the same conditions; Task and
  `task.md` run it only when Validation plans it.
- Acceptance 2: `code-review` invoked with Finish step 2's argument form from inside a multi-id `/task` subagent ran
  forked and found the seeded acceptance-only defect (see Design).
- Acceptance 3: end to end, `codex exec -s workspace-write` with the isolated Skill executed a scratch task whose
  Validation planned the review: the nested `codex review` failed read-only, ran after one auto-reviewed escalation,
  found both seeded defects (shipment recorded before the stock check, fractional overship), and the executor fixed
  them, recorded them in Validation, and archived. It reran the review once because the reviewer had loaded the older
  globally installed Skill, an artifact of testing an uninstalled copy.
- Acceptance 4: AGENTS.md names the reviewer difference as the third deliberate one; README describes it.

## Decisions

- 2026-12-19: User picked this direction; it must not break Codex.
- 2026-12-19: The review runs when Guide plans it in Validation for risky changes, or on the user's request (user,
  recommended option).
- 2026-12-19: Codex uses `codex review` as a separate process (user, recommended option).
