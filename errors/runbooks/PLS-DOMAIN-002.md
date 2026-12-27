# PLS-DOMAIN-002: New subscription defaults block deployment

## Error DSL

```log-error-dsl
{"category": "CONTRACT", "causes": ["The new subscription uses /bin/false, so the exec API is forbidden", "Mail is enabled by default", "The PHP handler or docroot is a platform default"], "code": "PLS-DOMAIN-002", "doNot": ["Do not work around the shell by writing an executable wrapper into the docroot", "Do not enable a login shell without an approved change", "Do not use root SSH to bypass the subscription boundary"], "meaning": "A new subscription's default shell, mail or hosting settings block the planned deployment method.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Read GET /domains/<id> and record shell, PHP, mail and www_root", "Use the admin fs API parent-first with mkdir, base64 upload and chmod", "Point the domain at a direct release docroot or request a shell as a separate approved change", "Disable unused mail explicitly and verify from the origin"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "New subscription defaults block deployment", "verification": ["deployed checksum matches the release manifest", "public HTTPS returns the expected content", "mail and shell state match the approved configuration"], "version": 2}
```

## Situation

A new subscription's default shell, mail or hosting settings block the planned deployment method.

## Safe resolution

1. Read GET /domains/<id> and record shell, PHP, mail and www_root
2. Use the admin fs API parent-first with mkdir, base64 upload and chmod
3. Point the domain at a direct release docroot or request a shell as a separate approved change
4. Disable unused mail explicitly and verify from the origin

## Verification

- deployed checksum matches the release manifest
- public HTTPS returns the expected content
- mail and shell state match the approved configuration

## Do not

- Do not work around the shell by writing an executable wrapper into the docroot
- Do not enable a login shell without an approved change
- Do not use root SSH to bypass the subscription boundary
