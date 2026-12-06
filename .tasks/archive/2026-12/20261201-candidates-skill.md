---
id: 20261201-candidates-skill
status: completed
queue: current
depends_on: []
created: 2026-12-01
updated: 2026-12-06
---

# Goal

A way through user-owned choices when the user has no preference yet (the user, 2026-12-01: "I just have no idea most
of the time. so even you ask me back how to do, I just don't know ... I really need a new skill in oh-my-guide, which
is kind like, surprise me, or provide several different candidate to allow me to choose one, rather keep ask me which
one I choose").

## Acceptance

To be settled. Proposed: when a choice is the user's but they have no preference (they say so, or it is about look,
feel or direction), Claude shows a round of concrete, divergent candidates and its own pick instead of asking; the
user picks, mixes or rejects; the pick and the rejections with their reasons are kept as the direction later work
follows; with no pick, Claude goes on with its own, marked reversible.

## Design

Proposal (Claude's, 2026-12-01):

- A round: 3 or 4 candidates that differ on the axes that matter, not shades of one idea; each in the cheapest form
  that can be judged (a picture for a look, a one-page pitch for a direction, a switch in the build for a feel); each
  with a name, a line on what it is and what it commits the project to; Claude's pick and why; the round's cost told
  first, one proving generation before a batch.
- The user answers with a pick, a mix ("A's layout, C's colours"), or none; none leads to a round further from what
  was rejected. Each round is recorded in the task, its pick as a decision.
- "Surprise me": no round, Claude picks and builds; the user reacts in play.
- Guide's "Decide or ask" points to it when the user has no preference.

Facts: the Codex release holds exactly one Skill (`AGENTS.md`), so the Codex side would be a reference inside it;
the two releases stay equivalent. The worktree holds another session's uncommitted changes (2026-12-01), kept.

## Scope

`releases/claude/skills/` (a new Skill and Guide's rule), `releases/codex/skills/oh-my-guide/references/`,
`README.md`, `AGENTS.md`'s list of Skills.

## Execution slices

- [x] The Claude Skill `candidates`, Guide's pointer to it, the Codex Candidates section and route, README, AGENTS,
  `install.sh`'s list.

## Current state

Completed 2026-12-06: the user approved the draft as written; committed and installed into the home directory at the
user's request.

## Validation

`bash scripts/install.sh --check`: "Package is valid: 10 Claude Code Skills and one Codex Skill." (2026-12-01, again
2026-12-06 before the commit).

## Decisions

- 2026-12-01: a candidate flow for choices the user has no preference on (the user).
- 2026-12-01: the user's "go" on Claude's proposal; its open choices delegated. (delegated) Its own Skill named
  `candidates`, model-invocable so Guide follows it on its own, rather than a mode inside Guide alone (the alternative):
  a round's mechanics are long enough to load only when needed, and the user can call it directly. (delegated) Codex
  gets a section in `guide.md`, not a new reference file, to leave `install.sh`'s file check as it is.
- 2026-12-06: the user approved the draft as written, and asked for it to be committed and installed.
