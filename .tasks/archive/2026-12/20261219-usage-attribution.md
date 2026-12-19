---
id: 20261219-usage-attribution
status: completed
queue: current
depends_on: []
paths: []
created: 2026-12-19
updated: 2026-12-19
verified: 2026-12-19
---
# Goal

Check today's token usage and assess oh-my-guide's contribution to recent consumption.

## Acceptance

Report today's usage against recent comparable hours, distinguish cached input from quota, and check for direct evidence of Guide overhead.

## Design

Use local event timestamps in America/New_York. Compare changes in Codex cumulative counters with per-call usage, group separate reviewers by source, and match installed Skill text in tool results. Count Claude separately by message and request ID.

## Scope

Local read-only diagnosis. Keep personal logs and account details out of the repository. No installation, configuration or package changes.

## Execution slices

- [x] Verify time windows, aggregate local usage, and report the attribution limits.

## Current state

Completed the requested diagnosis through 04:36 local time on 2026-12-19. The new fresh review path added separate calls and repeated Skill reads. Even excluding all reviewers, call volume exceeded twice the highest matching interval of the previous four days. No product change requested.

## Validation

Codex daily counter deltas matched per-call fields after skipping unchanged counters. The 17 review sessions included 4 scratch investigations. The other 13 accounted for about 18% of uncached input. No review sessions appeared in the previous four days. Matched full Skill documents in reviewer tool results. Deduplicated Claude records had consistent usage fields. Logs cannot isolate the quota cost of the Skill.

## Decisions

Use observed quota snapshots directly. Avoid inferring quota weights or causal savings from token counts.
