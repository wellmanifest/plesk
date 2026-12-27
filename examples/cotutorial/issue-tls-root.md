# Human-gated runbook: exact-SAN TLS issuance

**Effect:** root. **Method:** root SSH + `plesk ext sslit` (or the approved
panel UI session when no root channel exists). **Approval:** named operator and
exact target.

## Preconditions

- The project manifest names the host, the domain and the intended SAN.
- Both authoritative nameservers return the origin IP.
- Port 80 is reachable for `http-01`, or the DNS integration is ready for
  `dns-01`.
- The change window and root approval are recorded.

## Apply

```bash
ssh -o BatchMode=yes -o IdentitiesOnly=yes root@{{plesk_host}} \
  'plesk ext sslit --certificate -issue -domain {{host}} -secure-domain -challenge http'
```

Capture the exit status and a sanitized result. Do not print a private key,
session id, forgery token or provider token.

## Verify

```bash
openssl s_client -servername {{host}} -connect {{host}}:443 </dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
curl --fail --silent --show-error https://{{host}}/
```

A panel message is not proof. The SAN must equal the intended host; the issuer
must be the expected CA; the expiry must be beyond the policy minimum; HTTPS
must return 200.

## On failure

Use [`../../errors/PLS-TLS-001.md`](../../errors/PLS-TLS-001.md) and
[`PLESK_TLS_CERTIFICATE_LIFECYCLE.md`](../../docs/ANALYSIS/PLESK_TLS_CERTIFICATE_LIFECYCLE.md).
Do not retry blindly against the production CA.

## Cleanup

Remove any temporary domain, DNS record, docroot or test certificate reference;
verify both authoritative nameservers are empty.
