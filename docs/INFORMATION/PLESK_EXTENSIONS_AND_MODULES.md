---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-extensions-and-modules",
  "kind": "information",
  "version": 1,
  "title": "Plesk extensions and modules",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["inventory/extensions.json"]
}
---

# Information: Plesk extensions and modules

<!-- docs:section purpose -->
## Purpose

Give an LLM a representative extension inventory and the supported way to
operate each relevant module, without publishing a live host snapshot.

<!-- docs:section scope -->
## Scope

Example extension inventory from a Plesk 18 host. The inventory is a snapshot,
not a claim that every extension is enabled on every subscription. Publish only
the generic example; keep a real host snapshot in private recovery.

<!-- docs:section evidence -->
## Evidence

`GET /api/v2/extensions` with an admin API key. Normalized example snapshot:
[`../../inventory/extensions.json`](../../inventory/extensions.json). Real host
snapshots stay in private recovery, because exact versions help an attacker.

<!-- docs:section content -->
## Content

### Relevant modules

| Extension | Use and supported handling |
| --- | --- |
| `sslit` (SSL It!) | Panel TLS lifecycle, HSTS/OCSP settings, root `plesk ext sslit` exact-SAN CLI; direct install endpoint is version-specific and not a contract |
| `letsencrypt` | Let's Encrypt product/legacy CLI; root issuance and renewal |
| `cloudflaredns` | Cloudflare zone sync, DNS-01/wildcard capability; panel API `/modules/cloudflaredns/index.php/api/domain/*` is private |
| `sectigo` | Paid certificate products; panel flow |
| `acme` | Generic ACME product; panel flow |
| `git` | Repository deployment; not a release authority |
| `monitoring` | Server monitoring; read-only operational signals |
| `nodejs`, `composer`, `docker` | Runtime toolkits for deployed applications |
| `wp-toolkit` | WordPress-specific lifecycle; not used by a generic Plesk project |
| `firewall`, `watchdog`, `panel-migrator` | Server protection/administration; root-only effects |

### Inventory rules

- Query the live list with `GET /api/v2/extensions` before promising a module.
- Record at least `id`, `name`, `version`, `release` and `active`.
- Treat extension routes and CLI options as version-specific. Re-check after a
  Plesk or extension upgrade.
- A module being installed does not mean it is enabled for a subscription or a
  domain. Check the domain capability response as well.

### How to operate a module

1. **Read** the extension inventory and the domain capability state.
2. **Select** the control plane:
   - panel UI/session for UI-only extension actions;
   - root CLI for `plesk ext ...` exact operations;
   - documented extension API only when its version and payload are verified.
3. **Approve** a write/root effect; store secrets in the vault.
4. **Verify** with an independent probe (DNS, HTTPS/TLS, HTTP status, panel state).
5. **Record** the extension id/version and the observed result.

### Extension-specific notes

- **SSL It / Let's Encrypt**: see
  [TLS certificate lifecycle](../ANALYSIS/PLESK_TLS_CERTIFICATE_LIFECYCLE.md).
- **Cloudflare DNS**: when the module is connected, write the Plesk DNS zone
  and let the module sync; do not edit Cloudflare directly unless a recorded
  exception exists. Module state (`isSyncEnabled`, `lastOperationName=export`,
  success) is not evidence that the external zone changed; verify both
  authoritative nameservers. Adding an A record through the Plesk DNS API
  normally reaches Cloudflare; deleting an orphan after a domain deletion may
  require a single-record reconcile through Plesk and authoritative
  verification. A record that predates the module mapping is not adopted by a
  same-value add/export: it gets a new `CFIdentifier` and the original survives
  (`PLS-DNS-004`). Use a controlled import with a full before-state or an
  approved provider-side deletion.
- **Firewall/Watchdog**: root-only administration; do not script them as
  subscription-user steps.
- **Git/Node/Composer/Docker**: application build/runtime helpers; deployment
  activation and rollback remain a separate release contract.

<!-- docs:section limitations -->
## Limitations

- The inventory is host-specific and time-bound.
- Extension APIs are private implementation details and can change.
- Installed/active status is not a subscription-level enablement proof.

<!-- docs:section next_actions -->
## Next actions

- Re-query `/api/v2/extensions` on each Plesk upgrade.
- Add new modules to this table only with a supported method and a verification
  path.
