# PLS-DNS-003: Registrar edited but not the DNS authority

## Error DSL

```log-error-dsl
{"category": "CONTRACT", "causes": ["The registrar is not the DNS authority", "The zone is delegated to Cloudflare or another provider", "The operator edited registrar-hosted records instead of the delegated zone"], "code": "PLS-DNS-003", "doNot": ["Do not edit registrar DNS records when NS are delegated", "Do not change nameservers without an approved cutover", "Do not assume a registrar panel is authoritative"], "meaning": "A DNS change was attempted at the registrar while the zone is delegated to another authority.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Run dig NS <domain> +short and record the delegated nameservers", "Change the Plesk DNS zone that feeds the configured integration", "Verify the same value on every delegated nameserver"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Registrar edited but not the DNS authority", "verification": ["delegated NS set is unchanged", "both authoritative nameservers return the intended value"], "version": 2}
```

## Situation

A DNS change was attempted at the registrar while the zone is delegated to another authority.

## Safe resolution

1. Run dig NS <domain> +short and record the delegated nameservers
2. Change the Plesk DNS zone that feeds the configured integration
3. Verify the same value on every delegated nameserver

## Verification

- delegated NS set is unchanged
- both authoritative nameservers return the intended value

## Do not

- Do not edit registrar DNS records when NS are delegated
- Do not change nameservers without an approved cutover
- Do not assume a registrar panel is authoritative
