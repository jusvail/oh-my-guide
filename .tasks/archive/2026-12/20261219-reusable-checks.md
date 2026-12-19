---
id: 20261219-reusable-checks
status: completed
queue: current
depends_on: []
paths: [releases/claude/skills/guide/SKILL.md, releases/codex/skills/oh-my-guide/references/guide.md, releases/codex/skills/oh-my-guide/references/core.md, templates/task.md, releases/claude/skills/guide/assets/task.md, releases/codex/skills/oh-my-guide/assets/task.md, README.md]
created: 2026-12-19
updated: 2026-12-19
---
# Goal

Validation that would repeat a manual flow earlier tasks walked gets a reusable check, built once with the user's
agreement, and later tasks run that check instead of walking the flow again. From `20261219-agentic-practice-review`
proposal 3 (user, 2026-12-19).

## Acceptance

1. While writing `Validation`, Guide looks for the same manual flow in earlier tasks (`tasks.py find`) and the project
   instructions. When it was walked by hand before, Guide asks whether this task should also build a reusable check
   (a state dump, headless scenario, or script) and record how to run it. A yes is the request for test code the
   engineering preferences require; a no keeps the manual plan.
2. A built check's run command and what it proves are written into the project instructions that govern the flow
   (`docs/instructions/` topic when present, else the project's AGENTS.md or CLAUDE.md), so later `Validation` plans
   cite it.
3. `Validation` entries name the command to run where one exists (template comment).
4. Codex carries the same in `guide.md` and `core.md`; the three template copies stay byte-identical; the Codex release
   passes `install.sh --check` and installs under `.tmp/`.

## Design

Facts:
- `20261015-faster-execution` (2026-10-15): GUI driving was 31% of item time, about 49 screenshots per item; in
  `20261015-campaign-nation-colours` GUI validation took 19 of 33 minutes.
- ErrantAnt already keeps `docs/instructions/ui-validation.md`, the natural home for such a check's usage.
- The engineering preferences allow test code only on the user's request (Claude block; Codex `core.md`), so asking is
  the existing rule applied, not a new gate.

Design (agent): one sentence each in Claude Guide "Shape the design" (Validation bullet) and Codex `guide.md` "Resolve
the design"; Codex `core.md` evidence rule gains "a recorded check is the cheapest evidence for its flow"; Claude
gets that via the Guide sentence, since the default-guide block is loaded everywhere and stays as is. Template
`Validation` comment: "name the command where one exists".

## Scope

Files in `paths:`. No change to the engineering-preference wording on tests, `tasks.py`, or Task.

## Execution slices

- [x] Claude Guide and template copies.
- [x] Codex `guide.md` and `core.md`.
- [x] README "How it works" bullet; checks.

## Current state

Done: Claude Guide "Shape the design" and Codex `guide.md` "Resolve the design" each gained one bullet (look for the
flow in instructions and `tasks.py find`, cite a recorded check, ask about building one, record its usage in the
governing instructions); Codex `core.md` evidence rule names a recorded check as the cheapest evidence for its flow;
template `Validation` comment names the command; README describes the behavior. Nothing open.

## Validation

- `bash scripts/install.sh --check`; `cmp` on the three template copies; isolated installs under `.tmp/`.
- Acceptance 1: one Claude Guide run in a scratch repo under `.tmp/` seeded with an archived task that walked a GUI
  flow by hand; the new design asks the reusable-check question. Codex: read the changed text.

Results, 2026-12-19:

- Package: `install.sh --check` passes; the three template copies are byte-identical (`cmp`); isolated `--claude` and
  `--codex` installs under `.tmp/` match their sources (Codex manifest aside). `.tmp/` removed.
- Acceptance 1 (Claude 2.1.353, headless `claude -p`; scratch repo with the new Guide and Task as project Skills
  `guide-next`/`task-next` and the new block as its `CLAUDE.md`, seeded with two archived tasks that walked the
  Settings-threshold GUI flow by hand): for a per-category threshold objective, Guide found both tasks and asked
  "Should this task build a reusable check for the 'change threshold in Settings -> rows turn red' flow?", recommending
  a `--dump-state` command whose run command goes into `AGENTS.md`, with "No: test it by hand again" as the other
  option; the task recorded the question and left Validation pending on it. Headless `-p` has no AskUserQuestion, so it
  asked in text.
- Acceptance 2-3: read in the changed Claude bullet, Codex `guide.md` bullet, and the template comment.
- Acceptance 4: Codex `guide.md` and `core.md` carry the same rule; Codex not run (read only, as planned).

## Decisions

- 2026-12-19: User picked this direction; it must not break Codex.
- 2026-12-19 (agent): the check's usage lives in project instructions, which both runtimes already read for governing
  paths, not in `.tasks/context.md`, which no rule reads.
