# PLS-DNS-006: Authoritative check was answered by a cache on the path

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["A router intercepts UDP port 53 and answers from its cache", "The check looked at the value but not at the aa flag", "Only one network was used"], "code": "PLS-DNS-006", "doNot": ["Do not report a provider fault from one network", "Do not save the record again to clear a cache that is not the provider's", "Do not hold a certificate order because of a local cached answer"], "meaning": "A query addressed to an authoritative name server was answered by a local router or resolver, so an old value looked like the state of the provider.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Read the header of the answer; without aa it is not authoritative", "Repeat the query with dig +tcp +norec and from a second network", "Use the value on which the authoritative answers agree", "Mark conclusions based on the earlier answers as superseded"], "schema": "wellmanifest.logs/error/v1", "severity": "WARNING", "title": "Authoritative check was answered by a cache on the path", "verification": ["Both delegated name servers return the intended value with the aa flag", "TCP and a second network give the same answer"], "version": 1}
```

## Situation

A query addressed to an authoritative name server was answered by a local router or resolver, so an old value looked like the state of the provider.

## Safe resolution

1. Read the header of the answer; without aa it is not authoritative
2. Repeat the query with dig +tcp +norec and from a second network
3. Use the value on which the authoritative answers agree
4. Mark conclusions based on the earlier answers as superseded

## Verification

- Both delegated name servers return the intended value with the aa flag
- TCP and a second network give the same answer

## Do not

- Do not report a provider fault from one network
- Do not save the record again to clear a cache that is not the provider's
- Do not hold a certificate order because of a local cached answer
