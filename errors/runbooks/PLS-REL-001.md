# PLS-REL-001: Release checksum or permissions mismatch

## Error DSL

```log-error-dsl
{"category": "RUNTIME", "causes": ["The active release was patched after staging", "The staged SHA256 manifest is stale", "A directory lacks web-server traverse/read permission", "A hardlink copy changed the directory group"], "code": "PLS-REL-001", "doNot": ["Do not disable the checksum check", "Do not patch the active release", "Do not expose secret files to fix permissions"], "meaning": "Release activation or public verification failed because the staged manifest or filesystem permissions do not match the deployed tree.", "owner": "wellmanifest/plesk", "relatedEventTypes": ["error_raised"], "remediation": ["Build and stage a new release", "Verify .staged-sha256 before activation", "Set directory modes so the web group can traverse and read without exposing secrets", "Keep the previous release for rollback"], "schema": "wellmanifest.logs/error/v1", "severity": "ERROR", "title": "Release checksum or permissions mismatch", "verification": ["staged manifest matches", "public checks pass", "current symlink is the intended release"], "version": 2}
```

## Situation

Activation verification or a public check fails after a release change.

## Safe resolution

1. Compare the staged manifest with the deployed tree.
2. Rebuild and stage a new release; do not edit the active release.
3. Fix directory traversal/read permissions for the web group.
4. Activate atomically and keep the previous release.
5. Rehearse rollback when the release layout changes.

## Verification

The manifest matches, the symlink points to the intended release and public
checks pass.

## Do not

Do not bypass the checksum or recursively open file permissions.
