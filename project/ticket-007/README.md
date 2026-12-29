# Ticket 007: Register `operations/dockuri.json` for `wellmanifest/plesk`

- **ID**: ticket-007
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: VALIDATION
- **Created**: 2026-12-29

## Goal and scope

- Added closed, read-only, catalog-only `operations/dockuri.json` (`wellmanifest.dockuri/manifest/v1`, `grants_execution_authority: false`) declaring `plesk_check_projects` (`proc://wellmanifest-plesk/projects/check/v1`, `effects: ["read"]`, `runtimeRef: "tools/check_projects.py:main"`, `outputSchema: {"type": "integer"}`).
- Added `operations/test_dockuri_manifest.py` verifying strict JSON uniqueness, secret/path hygiene, closed schemas, callable resolution, signature compatibility, and live offline `main() == 0` invocation.

## Acceptance criteria

- [x] AC-01: `ruff`, `tools/check_projects.py --offline`, and `python3 -B -m unittest discover -s operations -q` pass locally.
