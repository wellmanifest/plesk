# PLS-TLS-003: HTTP-01 attempted before DNS cutover

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["Public DNS still points to the old server before HTTP-01", "Only the origin was tested with curl --resolve", "A proxy or split-horizon resolver hides the public path"], "code": "PLS-TLS-003", "doNot": ["Do not submit repeated HTTP-01 orders while DNS points elsewhere", "Do not disable CA validation", "Do not assume an origin-only check proves the challenge path"], "meaning": "An HTTP-01 certificate order cannot succeed because the public name does not resolve to the Plesk origin serving the challenge.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Resolve every SAN on the public resolvers and compare with the origin", "Complete the DNS cutover or use DNS-01 through the approved integration", "Reissue only after the challenge path answers on the intended origin"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "HTTP-01 attempted before DNS cutover", "verification": ["every SAN resolves to the intended origin or approved proxy", "certificate SAN, issuer and expiry are valid over public HTTPS"], "version": 2}
```

## Situation

An HTTP-01 certificate order cannot succeed because the public name does not resolve to the Plesk origin serving the challenge.

## Safe resolution

1. Resolve every SAN on the public resolvers and compare with the origin
2. Complete the DNS cutover or use DNS-01 through the approved integration
3. Reissue only after the challenge path answers on the intended origin

## Verification

- every SAN resolves to the intended origin or approved proxy
- certificate SAN, issuer and expiry are valid over public HTTPS

## Do not

- Do not submit repeated HTTP-01 orders while DNS points elsewhere
- Do not disable CA validation
- Do not assume an origin-only check proves the challenge path
