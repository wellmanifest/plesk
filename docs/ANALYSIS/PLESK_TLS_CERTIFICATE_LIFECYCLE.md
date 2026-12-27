---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "plesk-tls-certificate-lifecycle",
  "kind": "analysis",
  "version": 1,
  "title": "Plesk TLS certificate lifecycle",
  "status": "draft",
  "owner": "wellmanifest/plesk",
  "scope": "repository",
  "created": "2026-12-12",
  "updated": "2026-12-12",
  "review_after": "2027-06-12",
  "source_revision": "0.1.3",
  "affected_repositories": ["wellmanifest/plesk"],
  "evidence": ["docs/PITFALLS.md", "docs/RECIPES.md", "inventory/extensions.json"]
}
---

# Analysis: Plesk TLS certificate lifecycle

<!-- docs:section purpose -->
## Purpose

Describe how a Plesk-hosted project obtains, verifies, renews and retires a TLS
certificate without granting an LLM unsafe defaults.

<!-- docs:section scope -->
## Scope

Plesk Obsidian 18.x, the SSL It and Let's Encrypt extensions, the Cloudflare DNS
extension, panel sessions and the root SSL It CLI. This is not a CA policy
document and grants no issuance authority.

<!-- docs:section evidence -->
## Evidence

Observed on Plesk Obsidian 18 with SSL It, Let's Encrypt and Cloudflare
DNS (2026-12): direct SSL It `install` requests produced ACME
`malformed` orders when Plesk added `www`, mail/webmail and a wildcard. The exact
CLI path and the UI path are the supported controls.

<!-- docs:section content -->
## Content

### Lifecycle

1. **Resolve the target.** Exact host, SANs, challenge type, DNS authority and
   whether the domain is a subdomain of a wildcard-capable zone.
2. **Choose the method.** Root SSL It CLI for exact SANs; panel UI with an
   approved operator when no root channel exists; never rely on direct
   `install` flags for exact SANs.
3. **Prove DNS and reachability.** Query both authoritative nameservers and
   confirm the HTTP challenge path (or the DNS TXT path) before issuing. If any
   SAN still resolves to another server, HTTP-01 is answered there, not on
   Plesk: complete the public cutover first or use DNS-01 through the approved
   integration (PLS-TLS-003). An origin-only `curl --resolve` is not proof of
   the public challenge path.
4. **Issue.** Use the chosen method with a bounded approval, respect CA rate
   limits and never reuse a production CA for repeated experiments.
5. **Verify.** Check SAN, issuer and expiry with normal CA validation; check
   HTTPS 200 and the expected security headers.
6. **Renew.** Let SSL It renew automatically; verify the renewal window and
   OCSP/HSTS policy deliberately.
7. **Retire.** Remove temporary domains, DNS records, docroots and certificate
   references; verify both authoritative nameservers are empty.

### Method selection

| Need | Method |
| --- | --- |
| Exact SANs, no implicit `www`/mail/wildcard | root `plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http` |
| No root channel, exact SANs | panel SSL It UI with an approved operator; deselect unwanted SANs |
| Read current certificate state | REST/UI domain certificate page; public TLS probe |
| Wildcard SAN | DNS-01 through the DNS integration (Cloudflare module) or the root CLI with the DNS challenge |
| Automated status only | read-only probes; no issuance authority |

### Root CLI

```bash
# root-only; require an approval and a named operator
plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http
```

Do not try this through the subscription `exec` API; it fails with "must run as
root". Keep the command and its output in the operation evidence, never a
private key or token.

### UI session

`POST /api/v2/server/session` creates a single-use panel session. Open the
`rsession_init.php` URL, read the `forgery_protection_token` meta tag and perform
the approved UI action. The session id and token are bearer secrets; never put
them in a DAG result, receipt or ticket.

### Why direct install is not a contract

The panel's `POST /modules/sslit/index.php/index/install/` endpoint is an
implementation detail. In the observed version its `validate*` fields did not
prevent `www`, mail/webmail and a wildcard from entering the ACME order. That
produces `urn:ietf:params:acme:error:malformed` with "redundant with a wildcard
domain". Use the root CLI or the verified UI flow when SANs matter.

### Extensions involved

- **SSL It (`sslit`)**: UI, session, forgery token, HSTS/OCSP settings, root CLI.
- **Let's Encrypt (`letsencrypt`)**: legacy product/CLI path and ACME issuance.
- **Cloudflare DNS (`cloudflaredns`)**: DNS-01/wildcard support and zone sync.
  When connected, write the Plesk DNS zone and let the module sync; module
  export state is not proof that the authoritative zone changed. Direct
  provider edits require the recorded exception (PLS-021, PLS-DNS-002).
- **Sectigo (`sectigo`) / ACME (`acme`)**: paid and generic ACME products.
- **`plesk bin certificate`**: certificate inventory/installation where exposed.

See [Plesk extensions and modules](PLESK_EXTENSIONS_AND_MODULES.md) and
[`../inventory/extensions.json`](../../inventory/extensions.json).

### Verification

```bash
openssl s_client -servername {{host}} -connect {{host}}:443 </dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
curl --fail --silent --show-error https://{{host}}/
```

A panel success message is not certificate evidence. A certificate SAN, issuer,
expiry and public HTTPS response are.

<!-- docs:section limitations -->
## Limitations

- Exact-SAN issuance needs a privileged channel; the standard does not create one.
- The extension install API can change between Plesk/SSL It releases.
- Wildcard DNS-01 depends on a DNS integration that is allowed to write the
  challenge record.
- A module can report a successful sync while the delegated nameservers still
  return the old answer; verify the authoritative zone, not the module state.
- Rate limits are CA-side and cannot be proven by the panel.

<!-- docs:section next_actions -->
## Next actions

- Use [PLESK_OPERATIONS_LLM_GUIDE.md](../SERVICE/PLESK_OPERATIONS_LLM_GUIDE.md)
  to select a method.
- Use [`../RECIPES.md`](../RECIPES.md) R4 and R9 for the exact commands and
  failure handling.
- Record the issuance and verification in an operation envelope and, when a
  formal report is required, in a `wellmanifest.report` manifest.
