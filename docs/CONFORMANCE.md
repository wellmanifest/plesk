# Conformance checklist

An operation conforms to `wellmanifest/plesk` when every applicable item below
is true. Items marked **root** require a privileged actor.

## A. Method and actor

- [ ] The control plane is named: REST API v2, XML API, CLI, panel UI, file/exec
      API, or a named extension API.
- [ ] The actor is named: subscription user, admin REST key, admin session, or
      root administrator.
- [ ] The method matches the `README.md` selection table; an exception is
      recorded with a reason.
- [ ] When a Plesk DNS integration module is connected, the DNS write path is
      the Plesk zone; a direct provider change has a recorded exception.
- [ ] A root-only action has an explicit approval and a named privileged channel.
- [ ] SSH is used only as a recorded last resort with explicit authorization.

## B. Inputs and secrets

- [ ] No secret value appears in a document, argument, DAG, ticket or log.
- [ ] The secret is leased from the vault by entry/field name.
- [ ] API keys are IP-bound, described, verified and revocable.
- [ ] A session id, login URL or forgery token never enters observed output.
- [ ] Broad XML/JSON reads are redacted before logging.

## C. Mutation safety

- [ ] The operation is expressed as an idempotent `ensure`/plan/apply step.
- [ ] A dry-run or before-state observation is recorded.
- [ ] A write/root step has an approval bound to the exact target.
- [ ] A rollback or cleanup path is recorded (or its non-applicability is
      justified).
- [ ] A temporary domain, DNS record or docroot has a tracked cleanup step.

## D. Verification

- [ ] DNS is verified on the authoritative nameservers, and both agree.
- [ ] Module export/import state is corroborated by both authoritative
      nameservers and the complete answer set; it is never accepted as DNS
      evidence by itself, and conflicting duplicate addresses are a failure.
- [ ] Repeated authoritative queries are stable; a single answer that rotates
      between old and new is treated as an unmapped object, not propagation.
- [ ] Every HTTP-01 SAN resolves to the same Plesk origin before the order.
- [ ] HTTPS is verified with normal CA validation.
- [ ] The certificate SAN, issuer and expiry are observed.
- [ ] The expected security headers and status endpoint are checked where the
      site provides them.
- [ ] The release checksum and permissions are verified when content changed.

## E. Evidence

- [ ] The receipt contains the operation id, method, actor plane, target, effect,
      approval reference, before/after summary, verification and cleanup result.
- [ ] Secret values are absent from the receipt.
- [ ] The result distinguishes observed evidence from approval and from
      production readiness.
- [ ] Temporary-resource absence is verified after cleanup.

## F. External DNS and TLS

- [ ] Delegated nameservers are read before any registrar or provider edit; the
      registrar is not treated as the authority by default.
- [ ] If the Plesk Cloudflare module is connected, the Plesk DNS zone is the
      write plane and the module is the normal sync path.
- [ ] A divergence between the Plesk zone and the authoritative answer after a
      successful export is recorded and escalated, not papered over.
- [ ] A pre-existing external record is tested once for adoption; if the
      same-value add/export creates a new `CFIdentifier` and the old answer
      survives, it is escalated under `PLS-DNS-004` rather than looped.
- [ ] After a CNAME-to-A type change, both `CNAME` and `A` are queried; a
      surviving CNAME is treated as an unmapped record (`PLS-DNS-004`).
- [ ] An HTTP-01 order is submitted only after the public name reaches the
      intended origin; otherwise the order uses DNS-01 or waits for cutover.
- [ ] Before a delegation change, `DS` at the parent registry is absent for at
      least its TTL, or matches the keys of the new provider (`PLS-DNS-005`).
- [ ] Authoritative answers carry the `aa` flag and were confirmed over TCP or
      from a second network (`PLS-DNS-006`).

## G. New subscription defaults

- [ ] The system-user shell is read before choosing `exec`; `/bin/false` means
      the fs API and a direct release docroot, not an ad-hoc shell workaround.
- [ ] Mail, PHP handler/version and `www_root` are explicit, not platform
      defaults accepted by accident.
- [ ] A release deployed through the fs API is checksummed and verified over
      public HTTPS.

## H. Exceptions

An exception MUST record:

- the rule id from `policy.json`;
- the exact target and operation;
- why the compliant path is unavailable;
- the compensating control;
- the owner and expiry.

An expired exception is a failure, not an implicit approval.
