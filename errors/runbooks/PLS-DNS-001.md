# PLS-DNS-001: Orphaned external DNS record

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["A temporary domain was deleted but the external provider record remained", "The Cloudflare/Plesk sync is asynchronous or one-sided", "A resolver cache still shows the old value"], "code": "PLS-DNS-001", "doNot": ["Do not reimport the whole external zone", "Do not trust one resolver cache", "Do not delete shared production records"], "meaning": "A temporary or deleted host still resolves because an external DNS record was not reconciled.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Check GET /dns/records and both authoritative nameservers", "Add the same A record through the Plesk DNS API to let the module observe it", "Delete it through Plesk and wait for both authoritative nameservers to be empty", "Remove the temporary docroot"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Orphaned external DNS record", "verification": ["Plesk DNS has no temp record", "both authoritative nameservers return no address"], "version": 2}
```

## Situation

A deleted temporary host still resolves. The Plesk zone may be clean while an
external provider record remains.

## Safe resolution

1. Compare `GET /dns/records` with both authoritative nameservers.
2. If the record is external and orphaned, add the same A record through the
   Plesk DNS API, wait for the module to sync, then delete it through Plesk.
3. Wait and verify both authoritative nameservers.
4. Remove the temporary docroot.

## Verification

No temp record in Plesk DNS; both authoritative nameservers empty. A public
resolver may keep a cached value until TTL expiry; that is not zone state.

## Do not

Do not import the whole external zone or delete unrelated records.
