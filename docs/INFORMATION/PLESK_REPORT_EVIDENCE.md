---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-report-evidence",
  "kind": "information",
  "version": 1,
  "title": "Plesk operation evidence and reports",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["schemas/plesk-operation.v1.json", "templates/operation-evidence.example.json"]
}
---

# Information: Plesk operation evidence and reports

<!-- docs:section purpose -->
## Purpose

Tie one Plesk operation to a bounded, secret-free evidence envelope that can be
projected into a `wellmanifest/report` manifest when a formal report is needed.

<!-- docs:section scope -->
## Scope

Evidence and report projection only. Neither the envelope nor a receipt grants
approval, execution authority or production readiness.

<!-- docs:section evidence -->
## Evidence

- Operation envelope schema:
  [`../../schemas/plesk-operation.v1.json`](../../schemas/plesk-operation.v1.json).
- Filled example:
  [`../../templates/operation-evidence.example.json`](../../templates/operation-evidence.example.json).
- Report standard: `wellmanifest/report` (`report-manifest.schema.json`).

<!-- docs:section content -->
## Content

### Envelope fields

- **identity**: `operationId`, `method`, `actor`, `effect`.
- **target**: host, domain, domain id, path or record.
- **approval**: required flag, reference, approver and reason for write/root.
- **before/after**: sanitized observations.
- **verification**: `dns-authoritative`, `https`, `tls`, `http-status`,
  `checksum`, `domain-absent`, `dns-absent`, `docroot-absent`,
  `release-symlink` or `custom`, each with `pass`/`fail`/`not-applicable`.
- **cleanup**: required flag, result and details.
- **rollback**: plan and rehearsal state.
- **evidence**: receipt path and non-secret hashes.

### Projection to wellmanifest/report

When a formal report is required, map the envelope into the report manifest's
`document`, `scope`, `coverage`, `assessment`, `findings`, `evidence`, `checks`,
`limitations`, `next_actions`, `redaction` and `publication` fields. Keep the
report's `authority: none`; a report never authorizes an effect.

### Publication states

Use `draft`, `final` or `superseded` per the report standard. A `final` report
still grants no approval. Keep the operation receipt and the report document in
the same evidence root.

<!-- docs:section limitations -->
## Limitations

- `wellmanifest/report` is initialized but not released/adopted; this page is a
  mapping, not a claim of report conformance.
- The operation envelope is not a certificate, a signature or an approval.
- Hashes prove byte identity of what was captured, not that the capture is
  complete or true.

<!-- docs:section next_actions -->
## Next actions

- Fill the example envelope for each operation.
- Adopt `wellmanifest/report` when its publication contract is available.
- Never place a secret value in an envelope, receipt or report.
