# wellmanifest/plesk

Normative standard for performing operational tasks on Plesk Obsidian hosts.
It defines which Plesk control plane to use, what each method proves, where the
privilege boundary is, and which evidence must accompany a change.

- Version: `0.1.2`
- Home: `wellmanifest`
- Shape: `domain_pack`
- Status: normative draft
- Related standards: `wellmanifest/secrets`, `wellmanifest/logs`,
  `wellmanifest/uriprocess`, `wellmanifest/dockuri`, `wellmanifest/deployment`,
  `wellmanifest/report`.

## Scope

In scope:

- Plesk REST API v2, XML API, CLI, panel UI, file/exec API and extension APIs.
- Domain/subdomain, DNS, TLS, files, release activation and credential tasks.
- External DNS integrations, including the Plesk Cloudflare DNS module.
- Least-privilege selection between the subscription user and the Plesk root
  administrator.
- Verification, cleanup, rollback, receipts and secret handling.

Out of scope:

- A specific hosting product catalogue or price list.
- A replacement for `wellmanifest/deployment` release semantics.
- Copying a vendor's proprietary UI or storing its credentials in a document.

## Core invariants

1. **Prefer structured API over UI, and UI over SSH.** SSH is a last resort and
   requires explicit authorization and an auditable reason.
2. **Respect the privilege boundary.** The subscription system user can use
   REST, file and exec APIs. Root-only actions such as `plesk ext sslit` and
   `plesk bin secret_key` require a privileged channel.
3. **No secret ever enters a document, command argument, log or receipt.** Use
   `wellmanifest/secrets` (Lockerless) and pass values on standard input.
4. **Mutations are idempotent `ensure` operations.** Plan/dry-run first, then
   apply with an explicit approval; keep a rollback plan.
5. **Evidence is observed, not assumed.** Verify authoritative DNS, public
   HTTPS, TLS SAN/expiry, release checksum and the absence of temporary
   resources. A cached resolver or a successful HTTP status is not enough.
6. **Do not force one cert to carry defaults you did not choose.** SSL It
   defaults can add `www`, mail/webmail and a wildcard. Use the root SSL It CLI
   or a verified UI flow when exact SANs matter.
7. **Never patch an active release in place.** Build and stage a new release,
   refresh its checksum manifest, activate atomically and keep rollback.
8. **Clean up after every temporary change.** Remove the domain, DNS record,
   docroot and test certificate references, then verify both authoritative
   nameservers return no address.
9. **External DNS is changed through the configured Plesk integration.** When
   the Cloudflare module is connected, mutate the Plesk DNS zone and let the
   module sync. A direct provider change requires the recorded exception in
   `docs/CONFORMANCE.md`; module state (`isSyncEnabled`, an export status) is
   never evidence that the external zone changed.
10. **The registrar is not automatically the DNS authority.** Check delegated
    nameservers before editing a registrar DNS panel; edit the Plesk zone that
    feeds the configured integration.

## Method selection

| Task | Preferred method | Acceptable fallback | Avoid |
| --- | --- | --- | --- |
| Read domain, DNS, PHP settings | REST API v2 (`GET /domains`, `/dns/records`, `/php`) | XML API `site get` with secret redaction | UI scraping |
| Create/update a (sub)domain | REST API v2 `POST/PUT /domains` | XML API `site add/set`, CLI | Direct database edits |
| Upload files / run as subscription user | REST `fs` and `exec` endpoints | Restricted CLI over subscription SSH | Root SSH |
| Root action: exact-SAN TLS through SSL It | `plesk ext sslit` as root | Plesk panel UI SSL It session | Treating direct SSL It `install` flags as authoritative |
| Root action: secret keys | `plesk bin secret_key` | Plesk panel API keys UI | Scraping keys from the database |
| External Cloudflare DNS | Plesk DNS + Cloudflare module sync | Module UI/sync with a recorded exception | Direct provider API/UI outside the module; editing the module SQLite database |
| API key lifecycle | `POST /auth/keys` from admin credentials | Plesk UI | Long-lived unbound admin keys |
| Verification | Authoritative DNS + public HTTPS/TLS + receipts | Local HTTP against a staged tree | Relying on one resolver cache |

Detailed request shapes and examples are in
[`docs/METHODS.md`](docs/METHODS.md). Copy-ready operational procedures are in
[`docs/RECIPES.md`](docs/RECIPES.md). Observed failures and anti-patterns are in
[`docs/PITFALLS.md`](docs/PITFALLS.md).

## Documentation map

- **For an LLM:** [Plesk operations guide for LLMs](docs/SERVICE/PLESK_OPERATIONS_LLM_GUIDE.md).
- **Certificates:** [TLS certificate lifecycle](docs/ANALYSIS/PLESK_TLS_CERTIFICATE_LIFECYCLE.md).
- **Modules:** [Plesk extensions and modules](docs/INFORMATION/PLESK_EXTENSIONS_AND_MODULES.md)
  and [`inventory/extensions.json`](inventory/extensions.json).
- **Project details:** [Project deployment manifest](docs/INFORMATION/PLESK_PROJECT_DEPLOYMENT_MANIFEST.md)
  with [`templates/plesk-project.yaml`](templates/plesk-project.yaml) and its schema;
  the synthetic example in [`examples/projects/`](examples/projects/README.md) and
  private adopter manifests are checked by
  [`tools/check_projects.py`](tools/check_projects.py).
- **Procedures and evidence:** [Cotutorial and UriTask](docs/INFORMATION/PLESK_COTUTORIAL_AND_URITASK.md),
  [`examples/cotutorial/`](examples/cotutorial/) and
  [`templates/uritask-ticket.md`](templates/uritask-ticket.md).
- **Operations DSL:** [operation registry](docs/INFORMATION/PLESK_OPERATIONS_DSL.md)
  and [`dsl-manifest.json`](dsl-manifest.json).
- **Reports:** [operation evidence and reports](docs/INFORMATION/PLESK_REPORT_EVIDENCE.md).
- **SSH:** [SSH as a last resort](docs/INFORMATION/PLESK_SSH_LAST_RESORT.md).
- **Errors:** [`errors/README.md`](errors/README.md) and [`errors/runbooks/`](errors/runbooks/).

## Adoption

1. Read this document and the linked method and recipe pages.
2. Pin the standard by the current `main` revision in the adopting repository.
3. Map every Plesk operation to a method row above. If no row fits, stop and
   extend this standard rather than inventing an unreviewed path.
4. Keep credentials in the secrets vault and keep the resulting token names in
   the procedure, not the token values.
5. Record the operation receipt and the observed verification evidence under
   `docs/` or the repository's recovery evidence directory.
6. Run the adopting project's governance check and `wellman check`.

## Conformance

A conforming operation MUST:

- name the control plane, the actor (subscription user or root administrator)
  and the exact target;
- declare effect (`read`, `write`, `root`) and require an approval for `root`;
- keep all secret values in the vault;
- capture a before/after observation and a verification result;
- include cleanup and rollback steps, or explicitly declare why they are not
  applicable.

Rules with stable identifiers are in [`policy.json`](policy.json). The
conformance checklist is in [`docs/CONFORMANCE.md`](docs/CONFORMANCE.md).

## No production authorization

This standard describes how to perform operations safely. It grants no
authorization to mutate a live host. Every adopter remains responsible for its
own approved change window, backups, rate limits and rollback rehearsal.
