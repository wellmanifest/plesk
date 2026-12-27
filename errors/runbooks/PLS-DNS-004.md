# PLS-DNS-004: Pre-existing external record was not adopted

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["A pre-existing external record has no module mapping", "Adding the same value to Plesk created a new CFIdentifier instead of adopting the old record", "Deleting the Plesk record removed only the new mapping", "A CNAME-to-A type change left the old CNAME in the provider, shadowing the new A"], "code": "PLS-DNS-004", "doNot": ["Do not loop add/delete/export and call it reconciliation", "Do not import the whole external zone without an approval and a before-state snapshot", "Do not delete unrelated records or edit the module database"], "meaning": "A same-value add/export created a new external record while the pre-existing unmapped record survived, so the authoritative answer still contains the old value.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Snapshot Plesk DNS and the module domainRecords with their CFIdentifiers", "Query both CNAME and A after a record-type change", "Add the same host/type/value to Plesk and export once", "Compare the new CFIdentifier with the pre-existing answer; if the old value survives after deleting the added record, it is unmapped", "Stop and escalate for an approved provider-side deletion or a controlled import with a full before-state", "Verify both authoritative nameservers after the approved change"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Pre-existing external record was not adopted", "verification": ["Plesk DNS has only the intended record set", "both authoritative nameservers return the intended value and no stale duplicate"], "version": 2}
```

## Situation

A same-value add/export created a new external record while the pre-existing unmapped record survived, so the authoritative answer still contains the old value.

## Safe resolution

1. Snapshot Plesk DNS and the module domainRecords with their CFIdentifiers
2. Add the same host/type/value to Plesk and export once
3. Compare the new CFIdentifier with the pre-existing answer; if the old value survives after deleting the added record, it is unmapped
4. Stop and escalate for an approved provider-side deletion or a controlled import with a full before-state
5. Verify both authoritative nameservers after the approved change

## Verification

- Plesk DNS has only the intended record set
- both authoritative nameservers return the intended value and no stale duplicate

## Do not

- Do not loop add/delete/export and call it reconciliation
- Do not import the whole external zone without an approval and a before-state snapshot
- Do not delete unrelated records or edit the module database
