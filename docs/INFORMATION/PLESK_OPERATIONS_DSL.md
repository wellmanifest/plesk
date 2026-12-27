---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-operations-dsl",
  "kind": "information",
  "version": 1,
  "title": "Plesk operations DSL and registry",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["dsl-manifest.json", "dsl/plesk-operations.example.json"]
}
---

# Information: Plesk operations DSL and registry

<!-- docs:section purpose -->
## Purpose

Define a small, versioned operation vocabulary so an LLM or controller selects an
approved Plesk method, effect and verification path instead of inventing one.

<!-- docs:section scope -->
## Scope

The registry describes operations; it does not execute them or grant authority.
Execution remains with the selected control plane and its approval boundary.

<!-- docs:section evidence -->
## Evidence

- DSL manifest: [`../../dsl-manifest.json`](../../dsl-manifest.json).
- Operation schema: [`../../dsl/plesk-operations.schema.json`](../../dsl/plesk-operations.schema.json).
- Example registry: [`../../dsl/plesk-operations.example.json`](../../dsl/plesk-operations.example.json).
- Operation envelope: [`../../schemas/plesk-operation.v1.json`](../../schemas/plesk-operation.v1.json).

<!-- docs:section content -->
## Content

### Operation shape

Each operation declares:

- **id** — stable dotted identifier.
- **method** — `rest-v2`, `xml-api`, `cli-root`, `cli-subscription`,
  `panel-ui`, `subscription-exec`, `extension-api` or `ssh-root`.
- **actor** — `admin-api-key`, `admin-session`, `root`, `subscription` or
  `named-operator`.
- **effect** — `read`, `write` or `root`.
- **requiresApproval** — required for write/root.
- **target** — host and optional domain, id, path or record.
- **inputs** — names only; secret values are leased from the vault.
- **verification** — independent observations that prove the result.
- **cleanup / rollback** — the temporary-resource and recovery path.
- **errorCodes** — matching `errors/` runbooks.

### Using the registry

1. Parse the registry and match the task id and effect.
2. Reject an operation whose target or inputs do not match the project manifest.
3. Lease the required secret by name.
4. Execute through the declared method and actor only.
5. Emit the operation envelope with the observed verification and cleanup.
6. On failure, use the declared error code and its runbook.

### Design rules

- Never add an operation that hides a root step inside a subscription method.
- Never make a direct extension route the normative path for exact SANs.
- Never put a secret value in `inputs`; use a vault reference name.
- Every write/root operation needs verification and a cleanup/rollback line.
- The registry is versioned; an additive operation is a minor change, a changed
  effect/actor is a breaking change.

<!-- docs:section limitations -->
## Limitations

- The registry is a vocabulary and a review surface, not an executor.
- Host-specific extension versions can make a method unavailable.
- The Wellmanifest DSL runtime is experimental; the manifest is validated by the
  pinned `wellmanifest/dsl` checker when available.

<!-- docs:section next_actions -->
## Next actions

- Validate with `python3 ../dsl/src/dsl_check.py validate dsl-manifest.json`.
- Add a new operation only with a recipe, a verification path and an error code.
