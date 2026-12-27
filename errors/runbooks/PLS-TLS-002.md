# PLS-TLS-002: ACME issuance failure or rate limit

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["The CA rate limit was reached", "The HTTP-01 or DNS-01 challenge failed", "The domain does not resolve to the origin or the challenge path is blocked"], "code": "PLS-TLS-002", "doNot": ["Do not retry the production CA without a change", "Do not bypass CA validation", "Do not publish a private key or account credential"], "meaning": "Certificate issuance failed after the order was accepted, or the CA refused a new order.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Read the CA error detail and the extension log", "Verify DNS/reachability for the selected challenge", "Use a staging CA or wait for the rate-limit window", "Re-run the approved exact-SAN method"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "ACME issuance failure or rate limit", "verification": ["challenge path or DNS TXT observed", "certificate SAN/issuer/expiry verified"], "version": 2}
```

## Situation

The order is accepted but the certificate is not issued, or the CA returns a
rate-limit response.

## Safe resolution

1. Read the exact CA error and the Plesk extension log.
2. Prove the selected challenge (HTTP path or DNS TXT) from outside.
3. Fix DNS/reachability or wait for the rate-limit window.
4. Use a controlled test or staging CA where available.
5. Retry only the approved exact-SAN method.

## Verification

The challenge is observed, the certificate is present and public HTTPS validates.

## Do not

Do not loop production issuance or weaken TLS validation.
