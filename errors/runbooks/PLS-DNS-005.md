# PLS-DNS-005: Delegation changed while DS records were still valid

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["The name servers changed before DNSSEC was disabled at the registrar", "The registry had removed DS, but resolvers still cached it", "The panel message was taken as proof of the registry state"], "code": "PLS-DNS-005", "doNot": ["Do not change name servers on the same day as DNSSEC without checking the DS TTL", "Do not treat a resolver with validation disabled as proof", "Do not delete the old zone before the new delegation works"], "meaning": "Validating resolvers reject the domain because the parent registry, or a resolver cache, still holds DS records that the new name servers do not match.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Query DS at every parent name server and record the TTL", "If DS still exists, return the previous name servers, which still sign the zone, or publish matching DS for the new provider", "Disable DNSSEC at the registrar and wait until every parent server returns no DS", "Wait at least one more DS TTL, then change the name servers"], "schema": "wellmanifest.logs/error/v1", "severity": "CRITICAL", "title": "Delegation changed while DS records were still valid", "verification": ["No parent name server returns DS, or DS matches the new DNSKEY", "A validating resolver returns the intended address with status NOERROR"], "version": 1}
```

## Situation

Validating resolvers reject the domain because the parent registry, or a resolver cache, still holds DS records that the new name servers do not match.

## Safe resolution

1. Query DS at every parent name server and record the TTL
2. If DS still exists, return the previous name servers, which still sign the zone, or publish matching DS for the new provider
3. Disable DNSSEC at the registrar and wait until every parent server returns no DS
4. Wait at least one more DS TTL, then change the name servers

## Verification

- No parent name server returns DS, or DS matches the new DNSKEY
- A validating resolver returns the intended address with status NOERROR

## Do not

- Do not change name servers on the same day as DNSSEC without checking the DS TTL
- Do not treat a resolver with validation disabled as proof
- Do not delete the old zone before the new delegation works
