# PLS-DOMAIN-001: Domain creation or docroot failure

## Error DSL

```log-error-dsl
{"category": "CONTRACT", "causes": ["The parent domain id is wrong", "The docroot path is unsafe or outside the webspace", "The subscription lack the required hosting permission"], "code": "PLS-DOMAIN-001", "doNot": ["Do not retry a rejected payload unchanged", "Do not point a temporary domain at a shared production docroot", "Do not edit the Plesk database directly"], "meaning": "A domain/subdomain create/update request failed validation or hosting configuration.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Read the REST error and the current domain state", "Use a dedicated relative docroot inside the subscription", "Create the directory and upload content with the fs API", "Verify the domain and docroot, then retry once"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Domain creation or docroot failure", "verification": ["GET /domains returns the expected docroot", "HTTPS serves the expected content"], "version": 2}
```

## Situation

A domain/subdomain create or docroot update is rejected or the resulting vhost
does not serve the expected content.

## Safe resolution

1. Read the REST error and the current domain state.
2. Use a dedicated relative docroot; never point a temporary domain at a shared
   release tree.
3. Create the directory and upload the content through the fs API.
4. Verify the domain and docroot, then retry once.
5. Delete the temporary domain and clean up per `PLS-DNS-001`.

## Verification

`GET /domains` shows the expected docroot and the public host serves the expected
content over HTTPS.

## Do not

Do not retry an unchanged rejected payload or edit the Plesk database directly.
