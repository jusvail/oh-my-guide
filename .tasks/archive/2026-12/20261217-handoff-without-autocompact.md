---
id: 20261217-handoff-without-autocompact
status: completed
queue: current
depends_on: []
paths: [scripts/context.py, scripts/install.sh, releases/claude/skills/guide/scripts/context.py, releases/codex/skills/oh-my-guide/scripts/context.py, AGENTS.md, README.md]
verified: 2026-12-17
created: 2026-12-17
updated: 2026-12-17
---
# Goal

Keep auto-compaction from preempting or replacing a handoff in Claude Code and Codex

Make handoff the primary way a long session continues and auto-compaction the fallback (user, 2026-12-17).

## Acceptance

- Opt-in: `--handoff-guard[=PERCENT]` on `--claude` and on `--codex` turns it on with that warning threshold (default
  75); a plain install of that runtime removes it.
- Claude Code: the status line shows the reported context share and, at or above the threshold, recommends `/handoff`.
  Automatic compaction is blocked while the latest user prompt is `/handoff` and allowed otherwise; manual `/compact`
  is never blocked.
- Codex: at the threshold the next turn carries a one-time warning recommending `$oh-my-guide handoff`, as a hook
  message and as context for the agent, so its reply says it. Auto-compaction is unchanged; the warning is the closest
  alternative, because Codex's `PreCompact` hook cannot skip a compaction without ending the turn.
- The installer preserves what it does not own: a foreign status line makes the Claude flag fail and stays; other
  hooks stay.
- `AGENTS.md` and `README.md` describe the flag, the threshold, Codex's one-time hook trust, and the Codex limitation;
  `bash scripts/install.sh --check` passes.

## Design

### Verified facts (2026-12-17)

Claude Code 2.1.332 (installed binary; headless `claude -p --settings <scratch>` run, `claude-haiku-5-5`, ~148k
tokens, `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=10`):

- Switches `autoCompactEnabled`, `DISABLE_AUTO_COMPACT`, `DISABLE_COMPACT`, `/autocompact <tokens>`, and
  `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` all apply to every session; none is per Skill.
- A `PreCompact` hook (matcher `auto`) answering `{"decision":"block"}` stopped the auto-compaction at turn start and
  the turn went on uncompacted. Manual `/compact` has its own trigger, `manual`.
- Hooks get `transcript_path`; slash commands appear there as `<command-name>/handoff</command-name>`. Hooks do not
  get the context window size (this session passed 225k tokens uncompacted); only the status line receives
  `context_window.used_percentage`.
- With `autoCompactWindow: 50000` a turn reached 147k tokens and compaction waited for the next turn.

Codex 0.178.0 (embedded hook schemas; `codex exec` with `-c` hooks, `--dangerously-bypass-hook-trust`, and a lowered
`model_auto_compact_token_limit`):

- No auto-compaction off switch. Hooks get `transcript_path`; the rollout's `token_count` events give
  `input_tokens` and `model_context_window` (258400 for `gpt-6.3-astra`), so the share is exact.
- `PreCompact` output has no block decision; `continue: false` skipped the compaction but ended the turn with no reply.
- Large tool output is truncated: a 240 KB `cat` added under 200 tokens of context.
- New hooks need the user's trust once. Whether Desktop shows a hook's `systemMessage` is unverified.

### Design

- `scripts/context.py` (stdlib), byte-identical in both releases next to `tasks.py` and checked like it. The threshold
  lives only in the installed command line.
- `statusline --warn N` (Claude `statusLine`): prints `context_window.used_percentage`, plus a `/handoff`
  recommendation at or above N.
- `precompact` (Claude `PreCompact`, matcher `auto`): finds the prompt with the hook's `prompt_id` in the transcript's
  tail and blocks with a reason when it is `/handoff`; otherwise prints nothing. Claude Code writes that prompt while
  the hook runs (it landed about 0.1 s in), so the hook waits up to 3 s for it; reading "the latest prompt" without
  waiting raced and let a `/handoff` turn compact once.
- `prompt --warn N` (Codex `UserPromptSubmit`): from the last `token_count`, at or above N returns `systemMessage` and
  `additionalContext` recommending `$oh-my-guide handoff`; silent when the rollout already holds its warning, so it
  needs no state.
- Installer: `--handoff-guard[=N]` next to `--session-brief`, editing Claude's `settings.json` and Codex's
  `hooks.json` the way `set_session_brief` does (entries recognized by command; nothing else touched).
- `AGENTS.md` records the new runtime difference (handoff protection in Claude Code only) beside the `/task` one. The
  `handoff` Skill texts do not change.

Unknown: Codex's default trigger for `gpt-6.3-astra`; whether Claude Code's auto-compaction circuit breaker (three
consecutive failures, read from the binary) trips on repeated blocks during a long handoff, which would leave
auto-compaction off for the rest of that session.

## Scope

Included: new `scripts/context.py` and its two release copies; `scripts/install.sh` (flag parsing for both runtimes,
the settings and `hooks.json` edits, owned-file lists and `--check` comparisons); `AGENTS.md` (hook ownership and the
runtime difference); `README.md` (install options and behavior).

Excluded: changing auto-compaction settings or thresholds (`autoCompactEnabled`, `/autocompact`,
`model_auto_compact_token_limit`); a Codex `PreCompact` hook; a state file; changes to `tasks.py`, the template, or
the Skill texts; installing into the real home (that needs the user's request).

## Execution slices

- [x] Tracer, Claude Code: `context.py statusline` and `precompact`, the `--claude --handoff-guard` install path, and
      a live check that auto-compaction is blocked during `/handoff` and allowed on a later ordinary prompt. Proves the
      transcript reading and hook contract end to end; defers Codex and docs.
- [x] Codex: `context.py prompt`, the `--codex --handoff-guard` install path into `hooks.json`, and a live check.
- [x] `AGENTS.md` and `README.md`.
- [x] Validate as planned and remove `.tmp/` and any scratch sessions the checks create.

## Current state

Completed 2026-12-17. `scripts/context.py` and `--handoff-guard[=N]` are in both releases; nothing is committed or
installed into the real home, so the guard reaches the user only through `install.sh --claude --handoff-guard` and
`install.sh --codex --handoff-guard` when they ask for it.

Left for the user after a real install: Codex's one-time hook trust and whether Desktop shows the hook message, and
the status line's look in their terminal.

## Validation

Results, 2026-12-17:

- Status line: `statusline --warn 75` printed `context 40%` for 40 and `context 80% · run /handoff, then continue in a
  fresh session` for 80, nothing without a percentage; the installed command printed the warning for 71 at 70. The
  input key `context_window.used_percentage` is the one Claude Code's own status line example uses.
- Handoff protection, live (`claude -p`, `claude-haiku-5-5`, the scratch-installed settings via `--settings`,
  `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=10`, session at about 150k tokens): the first version, which read the latest prompt,
  let a `/handoff` turn compact once, because the prompt reaches the transcript about 0.1 s after the hook starts. With
  the prompt-id wait, the `/handoff` turn stayed at 152780 tokens with no compact boundary, and the next ordinary
  prompt compacted to 36423. Sample transcripts confirmed a manual trigger and an ordinary prompt are never blocked.
- Codex warning, live (`codex exec`, the installed command as a `-c` hook, `--warn 5`, three turns): turn 1 was silent
  (no token count yet), turn 2's reply ended "I recommend running `$oh-my-guide handoff` and continuing in a new
  session before auto-compaction.", turn 3 was silent; the rollout held the warning once, as a developer message. On a
  copied real rollout the command warned at 29% for a 20% threshold, and stayed silent at 99%, after the marker, and
  without a transcript.
- Install ownership, under `.tmp/`: Claude `--handoff-guard=80`, then `--session-brief --handoff-guard`, then plain,
  over a settings file with a foreign hook and key, ended back at the original settings; a foreign status line stopped
  the install before anything was copied and stayed as it was. Codex `--handoff-guard=70` over a copy of the user's
  `hooks.json` added one UserPromptSubmit entry, and a plain install restored the original. `--codex --session-brief`,
  `--handoff-guard=0`, and `--check --handoff-guard` were refused. `bash scripts/install.sh --check` passes and checks
  both release copies of `context.py`.
- Scratch sessions created by the live checks were deleted from both histories; `.tmp/` is removed.
- Not checked here: Codex Desktop's trust prompt and its display of the hook's `systemMessage` (the agent's reply
  carries the warning either way), and the status line's appearance.

## Decisions

- 2026-12-17: Handoff becomes the primary context mechanism and auto-compaction the fallback: an opt-in, configurable
  early warning (about 75%) that recommends `/handoff`, room reserved for the handoff, no auto-compaction during a
  handoff, manual `/compact` kept. The user chose this over turning auto-compaction off, protecting only the handoff
  run, or documentation only, and asked for the closest practical alternative wherever a runtime cannot do a part
  reliably.
- 2026-12-17: Claude Code shows the early warning in its status line, which receives the exact used percentage. The user
  chose this over a hook warning at a token count and over a percentage of a window size kept in the config.
