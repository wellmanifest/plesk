# PLS-SEC-001: Plesk secret exposure

## Error DSL

```log-error-dsl
{"category": "SECURITY", "causes": ["Broad XML site get returned ftp_password", "A session URL or forgery token entered a log or receipt", "A key/password was passed in an argument or printed by a probe"], "code": "PLS-SEC-001", "doNot": ["Do not only delete the log; revoke the value", "Do not reuse the exposed credential", "Do not paste the value into a ticket"], "meaning": "A Plesk password, key, session id or token was exposed to a log, transcript, receipt or argument.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Revoke the exposed credential", "Rotate it and store the replacement in the vault", "Audit the exposure window", "Remove local artefacts that contain the value", "Harden redaction or narrow the read"], "schema": "wellmanifest.logs/error/v1", "severity": "CRITICAL", "title": "Plesk secret exposure", "verification": ["the old value is revoked", "the replacement is in the vault", "the new value works through the approved channel"], "version": 2}
```

## Situation

A secret value was printed, stored in a run artefact, or observed in a broad
Plesk response.

## Safe resolution

1. Revoke the credential/session immediately.
2. Rotate and store the replacement in the vault.
3. Audit the exposure window and actions.
4. Remove local run artefacts that contain the value.
5. Narrow the read or fix the redaction before retrying.

## Verification

The old value is revoked, the replacement is in the vault and works through the
approved channel.

## Do not

Do not treat log deletion as remediation and do not reuse the exposed value.
