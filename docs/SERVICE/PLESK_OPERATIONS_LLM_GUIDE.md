---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-operations-llm-guide",
  "kind": "service",
  "version": 1,
  "title": "Plesk operations guide for LLMs",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-31",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["README.md", "policy.json", "docs/METHODS.md", "docs/RECIPES.md"]
}
---

# Service: Plesk operations guide for LLMs

<!-- docs:section purpose -->
## Purpose

Tell an LLM exactly what to read, which Plesk control plane to choose, and what
evidence to produce for a task.

<!-- docs:section scope -->
## Scope

All Plesk operations covered by this standard. It does not grant execution
authority, root access or production approval.

<!-- docs:section evidence -->
## Evidence

The method matrix in [`../README.md`](../README.md), the procedures in
[`../RECIPES.md`](../RECIPES.md), the failure modes in
[`../PITFALLS.md`](../PITFALLS.md) and the rules in
[`../../policy.json`](../../policy.json).

<!-- docs:section content -->
## Content

### Read order

1. This guide.
2. The project manifest in `templates/plesk-project.yaml` (or its deployment).
3. [`../METHODS.md`](../METHODS.md) for the selected control plane.
4. [`../RECIPES.md`](../RECIPES.md) for the exact procedure.
5. [`../PITFALLS.md`](../PITFALLS.md) before a TLS, DNS or release change.
6. [`../../errors/README.md`](../../errors/README.md) when a known code appears.

### Decision tree

- **Read-only** domain/DNS/PHP/extension state → REST v2; XML only when REST
  lacks the operation, with property-secret redaction.
- **Create/update domain or docroot** → REST v2 `POST/PUT /domains`; read the
  shell, mail, PHP and `www_root` defaults first.
- **Upload file / run as subscription user** → REST `fs`; use `exec` only after
  confirming the system-user shell is not `/bin/false`. For `/bin/false`, use
  the fs API and a direct release docroot (R10).
- **DNS A record** → Plesk DNS API, then the configured module sync. If the
  external zone is delegated, do not edit the registrar; if the module reports
  success but the authoritative answer differs, stop (PLS-DNS-002). A
  pre-existing record that survives a same-value add/export is unmapped
  (PLS-DNS-004); do not loop add/delete, escalate.
- **Certificate with exact SANs** → root `plesk ext sslit`; if no root channel,
  an approved panel UI session. Do not use direct `install` flags as a contract.
  HTTP-01 requires every SAN to reach this origin first; otherwise cut over or
  use DNS-01 (PLS-TLS-003).
- **Delegation change to the Cloudflare module** → recipe R12: export, check the
  assigned name servers, remove `DS` and wait out its TTL, then change the name
  servers (PLS-DNS-005).
- **Polish registrar inventory or NS cutover (`aftermarket.pl`, `premium.pl`)** →
  recipe R15: fetch both domain lists with `lockerless exec` + Playwright/CDP
  (or `aftermarket.pl` JSON API), check `DS` at `a-dns.pl`/`f-dns.pl`, clear
  cookie-banner obstructions (`#mjp_cookie`), submit once with no replay, and
  read back before waiting on `.pl` propagation.
- **Wildcard certificate** → DNS-01 through an authorized DNS integration.
- **Release** → stage, checksum, activate atomically, keep rollback.
- **Credential** → vault-only; rotate on exposure.
- **Root-only** → explicit privileged channel and approval; SSH only as a
  recorded last resort.

### Mandatory checks

- Secrets: no value in a document, argument, DAG, ticket, log or receipt.
- Writes: dry-run/before state, approval, apply, after state, cleanup/rollback.
- DNS: both authoritative nameservers agree on the complete answer set, with no
  conflicting duplicate; repeated queries are stable. A single answer that
  rotates between old and new is an unmapped object, not propagation. Delegated
  NS are identified before any registrar edit.
- DNS integration: module state is not evidence; query both authoritative
  nameservers after the export and record a divergence.
- TLS: SAN/issuer/expiry over public HTTPS with normal CA validation; HTTP-01
  is submitted only after the public A reaches the intended origin.
- New subscriptions: shell, mail, PHP and docroot are explicit; `/bin/false`
  selects the fs API path, not an exec workaround.
- Release: `.staged-sha256` and directory permissions.
- Temporary resources: domain absent, DNS absent, docroot removed.

### Evidence output

Use the operation envelope in
[`../../schemas/plesk-operation.v1.json`](../../schemas/plesk-operation.v1.json)
and, where a formal report is required, the mapping in
[PLESK_REPORT_EVIDENCE.md](PLESK_REPORT_EVIDENCE.md). A receipt proves procedure
and integrity, never approval or production readiness.

### Companion procedures

- Cotutorial examples: [`../../examples/cotutorial/README.md`](../../examples/cotutorial/README.md).
- UriTask ticket template: [`../../templates/uritask-ticket.md`](../../templates/uritask-ticket.md).
- DSL operation registry: [`../../dsl/plesk-operations.example.json`](../../dsl/plesk-operations.example.json).

<!-- docs:section limitations -->
## Limitations

- The guide cannot grant root or production approval.
- Extension routes and payloads are version-specific.
- A public check cannot prove a private panel action.

<!-- docs:section next_actions -->
## Next actions

- Bind each project to a concrete manifest and a vault entry.
- Run the read-only cotutorial verification before any mutation.
- Escalate to an operator when the required method is root/UI-only.
