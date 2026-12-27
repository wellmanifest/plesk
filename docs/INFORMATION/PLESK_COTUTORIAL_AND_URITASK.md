---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-cotutorial-and-uritask",
  "kind": "information",
  "version": 1,
  "title": "Plesk operations with Cotutorial and UriTask",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["examples/cotutorial/", "templates/uritask-ticket.md"]
}
---

# Information: Plesk operations with Cotutorial and UriTask

<!-- docs:section purpose -->
## Purpose

Show how a Plesk operation becomes an executable procedure with probes and
human gates, and how it is tracked as a reproducible ticket with evidence.

<!-- docs:section scope -->
## Scope

Companion tooling, not a Wellmanifest standard:
[Cotutorial](https://github.com/cotutorial/cotutorial) and
[UriTask](https://github.com/uri-pot/uritask). This page does not add them to
the Wellmanifest registry and grants no execution authority.

<!-- docs:section evidence -->
## Evidence

- [`../../examples/cotutorial/`](../../examples/cotutorial/) — OQL scenarios and
  a read-only REST probe.
- [`../../templates/uritask-ticket.md`](../../templates/uritask-ticket.md) —
  the ticket/evidence template.
- [`../../schemas/plesk-operation.v1.json`](../../schemas/plesk-operation.v1.json)
  — the operation envelope.

<!-- docs:section content -->
## Content

### Cotutorial shape

A Plesk procedure is a sequence of machine probes and explicit human boundaries:

1. **Read** the project manifest and resolve the target.
2. **Probe** DNS, HTTPS/TLS, panel state or release checksum.
3. **Human gate** any root/UI-only action (exact-SAN TLS, credential rotation).
4. **Apply** only an approved command or API request.
5. **Verify** with an independent probe.
6. **Receipt** the run; treat it as integrity evidence, not approval.

Example:

```bash
cotutorial from-oql examples/cotutorial/verify-publication.oql \
  --no-vm-probe --output /tmp/plesk-verify.tutorial.json
cotutorial run /tmp/plesk-verify.tutorial.json \
  --allow-shell-probes --human-done \
  --receipt-out /tmp/plesk-verify.receipt.json
cotutorial receipt verify /tmp/plesk-verify.receipt.json
```

### UriTask shape

A Plesk ticket carries the reproducible context, the selected procedure, the
approvals and the evidence references:

- **Context** — project, host, subscription, domains, extension versions,
  manifest path.
- **Goal and non-goals** — exact target and forbidden paths.
- **Procedure** — the recipe id, method, actor plane, pre/post probes.
- **Approvals** — root/UI action, change window, operator.
- **Evidence** — operation envelope, receipt, external verification.
- **Cleanup/rollback** — exact commands and verification.
- **Blockers** — missing root channel, unresolved provider state or rate limit.

Start from [`../../templates/uritask-ticket.md`](../../templates/uritask-ticket.md)
and link the resulting `wellmanifest.plesk/operation/v1` envelope.

### Mapping

| Cotutorial / UriTask element | Standard element |
| --- | --- |
| Probe step | `verification[].kind` and observed result |
| Human gate | `approval` in the operation envelope |
| Apply command/request | `method`, `actor`, `effect`, `target` |
| Receipt | `evidence.receipt` |
| Ticket root cause | `errors/` runbook code |
| Follow-up | `docs/INFORMATION/` or `errors/` link |

<!-- docs:section limitations -->
## Limitations

- Cotutorial receipts are unsigned unless a separate signing layer is used.
- UriTask supplies ticket context and evidence references, not an executor.
- Both tools can only run what the host policy and approvals allow.

<!-- docs:section next_actions -->
## Next actions

- Add a project-specific OQL scenario using the example as a template.
- Store the operation envelope and the receipt together under the project's
  evidence root.
