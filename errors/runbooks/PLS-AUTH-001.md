# PLS-AUTH-001: Plesk API key rejected

## Error DSL

```log-error-dsl
{"category": "AUTH", "causes": ["The key is bound to a different source IP", "The key was revoked or never stored", "The request omitted X-API-Key or used Basic Auth incorrectly"], "code": "PLS-AUTH-001", "doNot": ["Do not guess another admin key", "Do not run an unapproved SQL/DB read to recover a key", "Do not disable IP binding"], "meaning": "A Plesk REST request returned 401 or 403 because the key, role or source IP is not accepted.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Confirm the source IP Plesk sees", "Recreate or rotate the key with the exact allowed IPs", "Store it in the vault and retry the read"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Plesk API key rejected", "verification": ["GET /api/v2/server returns HTTP 200", "the key value is absent from logs and receipts"], "version": 2}
```

## Situation

The Plesk REST API rejects a key. The API has no list-keys operation; a 405 on
`GET /auth/keys` is expected.

## Safe resolution

1. Check the observed source IP (panel log or a request from the same host).
2. Create a key with explicit `ips` (or revoke the stale key) and store it in
   the vault.
3. Retry a read-only endpoint.
4. If a secret was exposed, follow `PLS-SEC-001`.

## Verification

`GET /api/v2/server` returns 200 and the key is not present in any log.

## Do not

Do not use an unbound admin key as a shortcut or copy a key from a transcript.
