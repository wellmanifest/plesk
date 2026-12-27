# AGENTS — wellmanifest/plesk

Read the live standard before acting:

1. `docs/SERVICE/PLESK_OPERATIONS_LLM_GUIDE.md` — task decision tree.
2. `README.md` — scope, invariants and method selection.
3. `docs/METHODS.md` — control planes, privileges and request shapes.
4. `docs/RECIPES.md` — approved procedures.
5. `docs/ANALYSIS/PLESK_TLS_CERTIFICATE_LIFECYCLE.md` and
   `docs/INFORMATION/PLESK_EXTENSIONS_AND_MODULES.md`.
6. `docs/PITFALLS.md`, `docs/SECURITY.md` and `docs/CONFORMANCE.md`.
7. `policy.json` — stable rule identifiers.
8. `errors/README.md` — error code and runbook index.

Hard rules:

- Never put a secret value in a document, argument, DAG, ticket, log or receipt.
  Use the approved secret vault and standard input.
- Prefer REST/XML/CLI/UI over SSH. SSH requires explicit authorization and an
  audit record.
- Root-only actions (`plesk ext sslit`, `plesk bin secret_key`) require a
  privileged actor and approval; the subscription exec API is not root.
- Verify DNS on the authoritative nameservers and TLS over public HTTPS.
- If the Plesk Cloudflare module is connected, change the Plesk DNS zone and let
  the module sync; a direct provider change needs a recorded exception. Module
  export state is not DNS evidence.
- A same-value add/export does not adopt a pre-existing external record. Test
  once, compare the module `CFIdentifier`, then escalate under `PLS-DNS-004`.
- Read delegated nameservers before editing a registrar DNS panel; the registrar
  is not automatically the DNS authority.
- Before a name server change, remove `DS` at the registrar and wait out its TTL
  (recipe R12, `PLS-DNS-005`).
- Accept an authoritative answer only with the `aa` flag, over TCP or from a
  second network (`PLS-DNS-006`).
- Submit HTTP-01 only after every SAN's public A reaches the intended origin;
  otherwise complete cutover or use DNS-01.
- Read a new subscription's shell, mail, PHP and docroot defaults. A
  `/bin/false` shell means fs API plus a direct release docroot, not an exec
  workaround.
- Do not rely on the SSL It direct `install` flags for exact SANs; use the root
  CLI or a verified UI flow.
- Clean up temporary domains, DNS records, docroots and certificate state, then
  verify the cleanup.
- Do not patch an active release; stage, checksum, activate and keep rollback.
- A receipt proves integrity and procedure, never approval or production
  readiness.

Before publishing a change to this standard, run any available local validation
(for example `wellman check`) and keep the `policy.json` version aligned with
`VERSION`.
