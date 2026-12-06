---
id: 20261015-faster-execution
status: completed
queue: current
depends_on: []
created: 2026-10-15
updated: 2026-10-15
---

# Goal

Make `/autopilot` runs, and task execution in general, finish much sooner without lowering the quality bar. User
feedback after several real runs: "IT'S TOO SLOW". This task covers two levers: validation planned in proportion to
the change, and autopilot item subagents at `high` effort.

## Acceptance

1. The Claude default-Guide block (`releases/claude/default-guide.md`, Engineering preferences) states the evidence
   rule once, with its reason. For each acceptance condition, use the cheapest evidence that would catch a regression
   in it. Exercise each changed flow once. Variants that run through the same code path (themes, locales, roles, times
   of day) get one exercised sample plus a derived check that the rest reach that path, not one exercise each. For
   GUI evidence, measure state, text, or pixels where they answer the question, and read a cropped screenshot only to
   judge appearance. The existing rules still hold: different kinds of evidence do not substitute for each other, and
   project instructions override.
2. Claude Guide writes `Validation` as a per-condition evidence plan under that rule; acceptance states results and
   does not list the variants to walk. Claude Task carries out that plan. It adds a check beyond the plan only where a
   planned check was inconclusive, found a problem, or ran before code changed, and records each addition in
   `Validation`.
3. The Codex release carries the same rule and plan in its own wording: `references/core.md`, `references/guide.md`,
   `references/task.md`.
4. The task template's `Validation` comment asks for the per-condition evidence plan. `templates/task.md` and both
   release copies stay byte-identical.
5. Claude `/autopilot` runs each item's subagent with `effort: "high"` and says why. Everything else stays as it is:
   waiting for other sessions, the foreground general-purpose subagent, reading the outcome from the task file,
   per-item commits, the single push, and the report.
6. `README.md` describes the evidence plan and the high-effort item subagents. `AGENTS.md`'s deliberate-difference
   sentence names the high-effort subagent. Codex autopilot text changes only through the shared validation rule.
7. `bash scripts/install.sh --check` passes. Isolated Claude and Codex installs under `.tmp/` succeed and match their
   sources.
8. Behavioral probes, with their limits reported:
   - (a) An Agent call with `effort: "high"` is accepted by the running Claude Code, and the subagent's effort is
     observed where Claude Code records it, or that limit is stated.
   - (b) A Guide design run in a scratch repository, using the new release text, for an objective whose acceptance
     spans variants sharing one code path, writes a `Validation` plan with one exercised sample plus derived checks
     rather than one exercise per variant.

## Design

### Verified facts (2026-10-15, transcripts under `~/.claude/projects/<vectori-vps project>/`)

Four autopilot runs since items became foreground subagents (sessions dd361836, 2f72144c, 0d500656, 4c8dfd97):
26 executed items, 1104 min of item time.

- **Orchestration is not the bottleneck.** Up-front design took 1–20 min per run; between items took about
  0.5–1 min; one run waited 18 min for another busy session.
- **Items are as fast as interactive `/task`.** The median item took ~31 min (range 10–112). Interactive `/task` turns
  in the same repo since 2026-09-26 have a median of roughly 50 min. Runs take 6–7.5 h because 8–12 items run in series.
- **Where item time goes:**
  - GUI driving via Bash: 343 min (31%, 1507 commands).
  - Builds: 104 min (9%, 157 builds, ~6 per item at 50–75 s).
  - Searches and reads: 60 min (5%).
  - Polling waits: 33 min (3%).
  - Model time: ~45%, at the global `effortLevel: xhigh`.

  Items read 1269 screenshots (~49 per item); per-item cache reads reached 14–320 M tokens.
- **Sample item** `20261015-campaign-nation-colours` (33 min):
  - Code and docs edits: 8.4 min.
  - Build: 1.5 min.
  - GUI validation: 19 min (58%), about 50 screenshots across 3 schemes × 2 seats × day/night. Its acceptance said
    "all 11 colour schemes, for both seats, by day and night".
  - Finish: 4 min.
- **Why validation is heavy.** Today's rules:
  - Task maps every condition to evidence.
  - The default-Guide block says build, startup, runtime, and visual evidence differ.
  - The project's UI rule requires rendered interaction.

  Nothing says that variants sharing one code path need only one rendered sample plus a derived check, so acceptance
  that lists variants gets walked one combination at a time.
- **Parallelism has little room.** Item pairs sharing a non-task file: 14/28 (10-13), 3/6 (10-14), 64/66 (10-15).
  The shared files are mostly `README.md` and docs.
- **Effort control exists.** In this Claude Code build the Agent tool takes `effort` (`low`…`max`); its description
  permits setting it when a Skill explicitly asks.
- **Measurement method** for later comparison: per-item wall time, Bash time by command kind, screenshot reads, and
  cache tokens, all read from the session transcript and the `subagents/agent-*.jsonl` + `.meta.json` files.

### Design (decided levers, see Decisions)

- **One source per release for the evidence rule.**
  - Claude: the Engineering-preferences bullet that starts "Finish by mapping each acceptance condition…" gains the
    proportionality rule and its reason (evidence that repeats what a cheaper check proved only adds time). The GUI
    bullet gains the measure-first, cropped-image guidance and its reason (every image stays in context and slows
    each later turn).
  - Codex: the same goes into `core.md` "Verify and communicate" (first bullet) and "Proportional GUI validation".
  - Guide and Task refer to the rule instead of restating it.
- **Guide.** In "Shape the design", next to the existing validation bullet: write `Validation` as the per-condition
  plan. Acceptance states results and does not enumerate the combinations to exercise, because execution walks
  whatever acceptance lists. Codex `guide.md` "Resolve the design" gets the equivalent sentence.
- **Task.** Claude Finish step 2 and Codex `task.md` "Shared execution" final-verification bullet: carry out the plan,
  add checks only for inconclusive or failed planned checks or code changed afterwards, and record additions. For a
  task without a plan for some condition, choose that condition's evidence by the same rule.
- **Template.** The `Validation` comment becomes a prompt for the per-condition plan, keeping reuse constraints,
  baseline failures, and unverified conditions.
- **Autopilot (Claude only).** Step 2's Agent call adds `effort: "high"`, with the reason: decisions are made during
  preparation at the session's effort, and an item's turns are mostly builds and GUI steps, where more reasoning adds
  time without changing the result. Codex autopilot runs items in its own session, so this joins the documented
  runtime difference.
- **Local choices (agent):**
  - Items use a fixed `high`, even when the session runs lower; the user asked for "high effort for autopilot items".
  - No new frontmatter, config knob, or script.

## Scope

Included:
- `releases/claude/default-guide.md`
- `releases/claude/skills/guide/SKILL.md`
- `releases/claude/skills/task/SKILL.md`
- `releases/claude/skills/autopilot/SKILL.md`
- `releases/codex/skills/oh-my-guide/references/core.md`
- `releases/codex/skills/oh-my-guide/references/guide.md`
- `releases/codex/skills/oh-my-guide/references/task.md`
- `templates/task.md`, `releases/claude/skills/guide/assets/task.md`, `releases/codex/skills/oh-my-guide/assets/task.md`
- `README.md` ("Bounded execution and validation", the autopilot runtime-difference paragraph, the `/autopilot` list
  entry)
- `AGENTS.md` (the deliberate-difference sentence)

Excluded:
- `sessions.py`, `scripts/install.sh`, Codex `SKILL.md` routing, and the other Skills (quick, reduce, redesign, ship,
  debugging, ast-grep)
- Parallel or worktree execution, batched Guide questions, removing Skills
- Any change to another project
- Installing into the real home directory (the user runs `bash scripts/install.sh --claude` / `--codex` when ready)
- Committing

## Execution slices

- [x] **Tracer: effort probe.** From the executing session, start a trivial general-purpose subagent with
      `effort: "high"`. Confirm that the call is accepted, then look for the effort in the subagent's transcript or
      `.meta.json`. Risk proved: the lever exists in the running Claude Code. If it is rejected, stop and return the
      task to `designing`.
- [x] **Evidence rule and plan, both releases.**
  - Claude: `default-guide.md` bullets; Guide "Shape the design"; Task Finish step 2.
  - Codex: `core.md`, `guide.md`, `task.md`.
  - The template comment in all three copies.
- [x] **Autopilot effort and docs.** Autopilot step 2 (`effort: "high"` plus its reason), README, and AGENTS.md.
- [x] **Validation.** Static checks, isolated installs, and probe (b). Review the diff for release equivalence and
      for restated rules.

## Current state

Completed on 2026-10-15; every acceptance condition maps to evidence below. Nothing was committed. Installed copies
under `~/.claude` and `~/.codex` still hold the previous release until the user runs `bash scripts/install.sh --claude`
/ `--codex`.

Follow-up, not a gate: after reinstalling, compare the next real GUI-heavy autopilot run with the baseline above
(median item ~31 min, ~49 screenshots per item, GUI ~31% and model ~45% of item time).

## Validation

Planned evidence per condition: diff review for 1–6, `cmp` for the templates, the package check and isolated installs
for 7, and two probes for 8. Results:

- **1** `releases/claude/default-guide.md`: the "Finish by mapping…" bullet keeps "different evidence; one does not
  prove another" and adds the cheapest-evidence rule (one exercise per changed flow, one sample plus a derived check
  for variants on one code path) with its reason. The GUI bullet adds measure-first and cropped-image-only, with the
  reason that images stay in context.
- **2** Claude Guide "Shape the design" adds the `Validation`-as-plan bullet, which refers to the rule rather than
  restating it. Task Finish step 2 now carries out the plan and adds checks only for inconclusive, failed, or stale
  ones, recording each addition.
- **3** Codex: `core.md` "Verify and communicate" carries the rule; "Proportional GUI validation" carries
  measure-first; `guide.md` "Resolve the design" and the `task.md` shared final-verification bullet refer to "the core
  contract's evidence rule".
- **4** The `Validation` comment changed in all three copies; `cmp` shows them identical, and the package check
  compares them too.
- **5** The autopilot diff touches only step 2: `effort: "high"` in the Agent call, plus the reason paragraph.
  Waiting, the foreground subagent, outcome reading, commits, push, and the report are unchanged.
- **6** README: a "Bounded execution and validation" paragraph on the evidence plan, "at high effort" with its reason
  in the runtime-difference paragraph, and the `/autopilot` list entry. AGENTS.md: the deliberate-difference sentence
  now says "at high effort". Codex autopilot text is unchanged.
- **7** `bash scripts/install.sh --check`: "Package is valid: 9 Claude Code Skills and one Codex Skill." `git diff
  --check` is clean. Isolated `--claude` into `.tmp/claude`: guide, task, and autopilot `SKILL.md` and the template
  are identical to their sources, and the source block appears verbatim in `.tmp/claude/CLAUDE.md`. Isolated
  `--codex` into `.tmp/agents/skills` and `.tmp/codex`: the Skill directory is identical apart from the manifest.
- **8a** A general-purpose subagent started with `effort: "high"` was accepted. Its `.meta.json` records
  `"effort":"high"` and its `.prefix.json` records `"effortValue":"high"`; earlier vectori-vps item subagents record
  `"effortValue":"xhigh"`.
- **8b** Two `claude -p` runs of the new Guide (project-level copy renamed `guide-next`, new block in the scratch
  `CLAUDE.md`), each with delegated choices:
  - **Desktop probe:** a Tk app with 6 themes × 2 languages, read at startup, and a project rule requiring Xvfb
    rendered checks. The plan exercised one sample (light/en) and a second sample covering the other inputs (dark/fr),
    both by pixel measurement, then derived checks for the rest (grep for theme reads, JSON parse of every theme and
    language). It cited "the evidence rule".
  - **Web-page probe:** the prompt demanded rendered checks for every combination. The plan measured computed style
    for all 12 combinations in one headless-browser loop ("as cheap as one"), with no screenshots, and used a derived
    check for collateral change.

  Both runs walked no combination by screenshots. The 105 s and 145 s runs are design time only.

Limits:
- The installed old global block loaded alongside the new text in the probes.
- Task's plan-following step was not exercised at runtime.
- The effect on real projects shows only after reinstalling (see the follow-up).
- The probes' own Claude Code transcripts remain under `~/.claude/projects/`.
- All scratch repositories, installs, and probe outputs under `.tmp/` were removed.

## Decisions

- 2026-10-15: Include proportional validation planned at design time, in both releases (user's choice).
- 2026-10-15: Claude autopilot item subagents run at `high` effort (user's choice).
- 2026-10-15: Batched Guide questions and removing `/redesign` or `debugging` are out of this task; the user chose
  only the two levers above.
- 2026-10-15: Items stay serial; the 2026-10-12 "nothing runs in parallel" decision stands. Parallel worktrees were
  proposed as out, given the measured file overlap.
