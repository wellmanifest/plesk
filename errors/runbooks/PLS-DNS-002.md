# PLS-DNS-002: Module export diverged from authoritative DNS

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["The Plesk Cloudflare module reported a successful export but the external zone did not change", "The export added the intended value but left a stale duplicate", "A provider-side load balancer, split zone or anycast edge rotates a single old/new answer", "The module sync is one-sided, stale or bound to a different zone", "An out-of-band provider change overwrote the Plesk value"], "code": "PLS-DNS-002", "doNot": ["Do not treat module state or HTTP success as authoritative DNS evidence", "Do not stop at the first answer; conflicting duplicate A records are a failure", "Do not reimport the whole external zone", "Do not edit the provider directly unless the recorded exception exists"], "meaning": "The Plesk DNS value and the authoritative external answer disagree, or the external answer contains conflicting duplicate addresses, after a module export.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Compare GET /dns/records with both delegated nameservers and the complete answer set", "Repeat each authoritative query; a rotating single answer is not propagation", "Retry the module export/sync through the approved Plesk UI or module endpoint", "If divergence persists, record the module and zone ids; suspect an unmapped provider object", "Escalate under PLS-021 before any direct-provider change", "Verify both nameservers return the intended value before any TLS order"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Module export diverged from authoritative DNS", "verification": ["both delegated nameservers return the intended value with no conflicting duplicate and stable repeated answers", "public HTTPS serves the intended origin"], "version": 2}
```

## Situation

The Plesk DNS value and the authoritative external answer disagree after a module export.

## Safe resolution

1. Compare GET /dns/records with both delegated nameservers
2. Retry the module export/sync through the approved Plesk UI or module endpoint
3. If divergence persists, record the module and zone ids and escalate under PLS-021
4. Verify both nameservers return the intended value before any TLS order

## Verification

- both delegated nameservers return the intended value
- public HTTPS serves the intended origin

## Do not

- Do not treat module state or HTTP success as authoritative DNS evidence
- Do not reimport the whole external zone
- Do not edit the provider directly unless the recorded exception exists
