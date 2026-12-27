# PLS-UI-001: Panel session or forgery token expired

## Error DSL

```log-error-dsl
{"category": "AUTH", "causes": ["The single-use session was not established", "The forgery token expired or was sent in the wrong field/header", "The panel session was reused after expiry"], "code": "PLS-UI-001", "doNot": ["Do not retry with an old token", "Do not put the session URL or token in a receipt", "Do not disable forgery protection"], "meaning": "A Plesk panel POST was rejected by the ForgeryProtection plugin or the session is no longer valid.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Create a new single-use session", "Read the current forgery_protection_token meta tag", "Send it in the endpoint's expected field or X-Forgery-Protection-Token header", "Use the approved UI flow or the root CLI"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Plesk panel session or forgery token expired", "verification": ["the panel action returns the expected result", "the session/token is absent from logs"], "version": 2}
```

## Situation

The panel returns `Session token has expired` or a request is rejected before
the controller runs.

## Safe resolution

1. Create a new session with `POST /server/session`.
2. Establish the session, then read the current `forgery_protection_token`.
3. Use the exact endpoint's form-field or header expectation.
4. If the UI remains unreliable, use a root CLI path for the privileged action.

## Verification

The approved action returns its expected result and the session/token is not in
any log or receipt.

## Do not

Do not reuse tokens across sessions or log the single-use login URL.
