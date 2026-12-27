# Ticket 005: Assign workstream ownership for Plesk domain paths

- **ID**: ticket-005
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-27

## Goal and scope

Assign owning workstreams in `.governance/manifest.json` for the 19 Plesk domain paths reported by `GOV-WORKSTREAM-005`:
- `integration`: `dsl-manifest.json`, `dsl/**`, `schemas/**`, `policy.json`, `inventory/**`
- `application`: `examples/**`, `templates/**`, `tools/**`

## Acceptance criteria

- [x] AC-01: `./project/governance-check.sh --actor ci` reports `GOV-PASS: passed (0 errors, 0 warnings)`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
