# Cotutorial examples for Plesk operations

These examples show the Cotutorial shape described in
[PLESK_COTUTORIAL_AND_URITASK.md](../../docs/INFORMATION/PLESK_COTUTORIAL_AND_URITASK.md).

`example.com` / `203.0.113.10` and `plesk.example.com` are synthetic
placeholders. Replace them with the project values before running. Never commit
a real API key, session id or host secret.

## Read-only publication verification

```bash
# from the wellmanifest/plesk repository root
cotutorial from-oql examples/cotutorial/verify-publication.oql \
  --no-vm-probe --output /tmp/plesk-verify.tutorial.json
cotutorial run /tmp/plesk-verify.tutorial.json \
  --allow-shell-probes --human-done \
  --receipt-out /tmp/plesk-verify.receipt.json
cotutorial receipt verify /tmp/plesk-verify.receipt.json
```

The OQL checks the authoritative DNS answer, the public HTTPS status and the CSP
and HSTS headers, then reads the certificate SAN/issuer through
[`plesk-tls-probe.py`](plesk-tls-probe.py).

## Read-only Plesk REST

```bash
cotutorial from-oql examples/cotutorial/plesk-rest-read.oql \
  --no-vm-probe --output /tmp/plesk-rest-read.tutorial.json
cotutorial run /tmp/plesk-rest-read.tutorial.json \
  --allow-shell-probes --human-done \
  --receipt-out /tmp/plesk-rest-read.receipt.json
```

The probe leases an API key from Lockerless and calls
`GET /api/v2/server`. Store the API key under the vault entry named
`example-plesk-api` or change the entry name in the OQL. The helper never prints
the key.

## Human-gated certificate issuance

Exact-SAN issuance is a root action. It is documented as a human-gated runbook
in [`issue-tls-root.md`](issue-tls-root.md); it is not a machine-only OQL step.
A machine may prepare the approval and the verification, but an approved operator
runs the root command.

## Evidence

Keep the compiled tutorial, the receipt and the external DNS/TLS/HTTPS
observations together. A receipt proves procedure and integrity, not approval
or production readiness.
