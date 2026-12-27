# Changelog

## 0.1.3

- Adds PLS-NGINX-001 to PLS-NGINX-005: safe additional nginx directives, one
  compatible CSP header, checked reconfiguration and file descriptor limits.
- Adds PLS-FS-001 to PLS-FS-003, PLS-SSH-001, PLS-SSH-002 and PLS-WAF-001 with a
  runbook, and recipes R13 and R14.

## 0.1.2

- Adds recipe R12: move the delegation of a domain to the name servers assigned
  by the Plesk Cloudflare module.
- Adds PLS-DNS-005: remove the DS records and wait out their TTL before the name
  servers of a signed domain change.
- Adds PLS-DNS-006: an authoritative check needs the `aa` flag and TCP or a
  second network, because a local router can answer from its own cache.
- Removes exact extension and host versions from the public example inventory.

## 0.1.1

- Adds explicit external-DNS integration rules: Plesk DNS + module sync is the
  normal path; direct provider changes need a recorded exception; module export
  state is not authoritative DNS evidence.
- Adds registrar-vs-DNS-authority, HTTP-01-before-cutover and new-subscription
  default rules, with error codes PLS-DNS-002, PLS-DNS-003, PLS-TLS-003 and
  PLS-DOMAIN-002.
- Adds PLS-DNS-004 and recipe R11 for a pre-existing external record that is
  not adopted by a same-value add/export; the old mapping survives and needs a
  controlled import or an approved provider-side deletion. Record-type changes
  are also covered: a surviving CNAME shadows the new A.
- Adds the fs-only deployment recipe for `/bin/false` subscriptions.
- Replaces live adopter fixtures with a synthetic example; real project
  manifests, hostnames and server data stay in private recovery.

## 0.1.0

- Initial normative draft of `wellmanifest/plesk`.
- Defines method selection across REST API v2, XML API, CLI, panel UI/session,
  subscription file/exec APIs and extension APIs.
- Adds operational recipes for domains, DNS, exact-SAN TLS, releases, credential
  rotation and temporary-resource cleanup.
- Records observed pitfalls: XML `site get` FTP password exposure, SSL It direct
  install flag limitations, wildcard/mail/webmail ACME conflicts, Cloudflare DNS
  deletion reconciliation, release checksum/permission traps and resolver-cache
  false evidence.
- Adds `policy.json` rules PLS-001 to PLS-020 and the
  `wellmanifest.plesk/operation/v1` envelope schema.
