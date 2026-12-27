---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-project-deployment-manifest",
  "kind": "information",
  "version": 1,
  "title": "Plesk project deployment manifest",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["templates/plesk-project.yaml", "schemas/plesk-project.v1.json"]
}
---

# Information: Plesk project deployment manifest

<!-- docs:section purpose -->
## Purpose

Give every project with a Plesk deployment one machine-readable place that
describes its domains, DNS, TLS, PHP, extensions, release layout, monitoring,
vault references, approvals and runbooks.

<!-- docs:section scope -->
## Scope

The manifest is a project-owned deployment declaration. It is not an approval,
not a set of credentials and not a runtime secret store.

<!-- docs:section evidence -->
## Evidence

Template: [`../../templates/plesk-project.yaml`](../../templates/plesk-project.yaml).
Schema: [`../../schemas/plesk-project.v1.json`](../../schemas/plesk-project.v1.json).

<!-- docs:section content -->
## Content

### Required sections

- **subscription** — domain, subscription system user and vault entry names
  (never values).
- **domains** — host, kind, parent, docroot, PHP handler/version, mail, TLS
  method/SAN/challenge/renewal and DNS authority/module/records.
- **extensions** — required and observed module ids.
- **release** — root, current, staging, rollback, checksum manifest and web
  server group.
- **monitoring** — timer and check list.
- **evidence** — operation envelope path and receipt root.
- **approvals** — who approves root actions and which change window applies.
- **runbooks** — TLS, SSH and DSL documents.

### How an LLM uses it

1. Read the manifest before any operation.
2. Resolve every domain and docroot from it; do not guess.
3. Use the TLS `method` to choose the privileged CLI or the approved UI flow.
4. Use the DNS authority/module to choose the reconciliation path.
5. Use the release fields to stage, checksum, activate or roll back.
6. Use the vault entry names; never read a value from the manifest.
7. Put the result into the operation envelope and the receipt root.

### Relationship to other standards

- `wellmanifest/deployment` owns deployment/release semantics; this manifest
  supplies the Plesk binding details.
- `wellmanifest/report` owns bounded analysis/evidence manifests; the operation
  envelope is the input and the report is the publication projection.
- `wellmanifest/dsl` owns the operation vocabulary; see
  [PLESK_OPERATIONS_DSL.md](PLESK_OPERATIONS_DSL.md).

<!-- docs:section limitations -->
## Limitations

- The manifest does not prove that the live host matches it.
- Vault entry names are references, not credentials.
- Extension versions and module behavior are host-specific.

<!-- docs:section next_actions -->
## Next actions

- Add the manifest to each Plesk-deployed project.
- Add a read-only drift check that compares it with `GET /api/v2` state.
