# Ticket 004: Adopt new-project 0.20.186 governance

- **ID**: ticket-004
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-27

## Goal and scope

Migrate `wellmanifest/plesk` from the legacy `wellmanifest.manifest/v1` scaffold to native `wellmanifest/new-project` `0.20.186` (`d27c2562dc9f0d4caa8c0ce77be9db98658e29ac`) so that the repository has managed hooks, `project/new-ticket.sh`, `.governance/manifest.lock.json`, and GitHub governance CI workflows (`governance / enforce`, `governance / remote lifecycle`).

External plans preserve the existing `.gitignore` entries and add `TODO.md` and `project/TICKETS.md`. Existing Plesk standard content (`policy.json`, `docs/`, `errors/`, `tools/`, `examples/`) is unchanged.

## Acceptance criteria

- [x] AC-01: `wellmanifest/new-project 0.20.186` lockfile and managed files match `d27c2562dc9f0d4caa8c0ce77be9db98658e29ac`, `./project/governance-check.sh --actor ci` passes, and `python3 tools/check_projects.py` passes (4/4).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 72/100 |
| Complexity | L |
| Estimated effort | 220 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
