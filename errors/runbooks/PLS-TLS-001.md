# PLS-TLS-001: SSL It malformed order / wildcard conflict

## Error DSL

```log-error-dsl
{"category": "SECURITY", "causes": ["The SSL It install defaults add www, mail/webmail and a wildcard", "validate-* form flags were not authoritative", "A wildcard and a specific subdomain were requested together"], "code": "PLS-TLS-001", "doNot": ["Do not retry the same install payload blindly", "Do not disable the shared zone wildcard configuration", "Do not delete a production certificate to make room"], "meaning": "Let's Encrypt rejected an SSL It order as malformed because a requested name is redundant with a wildcard SAN.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Use root plesk ext sslit --certificate -issue -domain <host> -secure-domain -challenge http", "Or use an approved panel UI session and deselect unwanted SANs", "Verify SAN/issuer/expiry over public HTTPS"], "schema": "wellmanifest.logs/error/v1", "severity": "CRITICAL", "title": "SSL It malformed order or wildcard conflict", "verification": ["certificate SAN equals the intended host", "HTTPS 200 with normal CA validation"], "version": 2}
```

## Situation

The panel returns HTTP 200 with an `actionMessages` error; ACME reports
`urn:ietf:params:acme:error:malformed` and a "redundant with a wildcard domain"
message. See [`../../docs/PITFALLS.md`](../../docs/PITFALLS.md).

## Safe resolution

1. Capture the install response and the domain id; do not infer success.
2. Stop using the direct install flags as the SAN contract.
3. Use the root exact-SAN CLI or an approved UI flow.
4. Verify the certificate over public HTTPS.
5. Clean up temporary domains, DNS records and docroots.

## Verification

The SAN is exact, the issuer is the expected CA, the expiry is valid and HTTPS
returns 200.

## Do not

Do not weaken shared zone settings or retry production issuance repeatedly.
