# OPERATIONS

## Purpose

Reference page for the `wellmanifest.plesk` operation vocabulary. It lets a
reader or controller select an approved Plesk method, actor and effect without
inventing an unreviewed route.

## Syntax

An operation is a JSON object inside `dsl/plesk-operations.example.json` with
`id`, `title`, `method`, `actor`, `effect`, `target`, `requiresApproval`,
`inputs`, `verification`, `cleanup`, optional `rollback` and optional
`errorCodes`.

## Inputs

- `method`: `rest-v2`, `xml-api`, `cli-root`, `cli-subscription`, `panel-ui`,
  `subscription-exec`, `extension-api` or `ssh-root`.
- `actor`: `admin-api-key`, `admin-session`, `root`, `subscription` or
  `named-operator`.
- `effect`: `read`, `write` or `root`.
- `target`: host, optional domain/id/path/record.
- `inputs`: names only; secret values are leased from the vault.

## Outputs

A planned or executed operation must produce a
`wellmanifest.plesk/operation/v1` envelope with the observed verification,
approval reference, cleanup result and a non-secret receipt.

## Errors

Use the `errors/` catalog for runtime failures. The DSL manifest intentionally
does not duplicate the adopter error catalog; it declares no DSL-specific error
codes. See [`../errors/README.md`](../errors/README.md).

## Examples

```json
{
  "id": "plesk.tls.issue-exact-san",
  "method": "cli-root",
  "actor": "root",
  "effect": "root",
  "requiresApproval": true,
  "target": {"host": "docs.example.com"},
  "verification": ["certificate SAN matches", "https 200"],
  "cleanup": ["remove temporary certificate references"]
}
```

See [`plesk-operations.example.json`](../dsl/plesk-operations.example.json) and
[`PLESK_OPERATIONS_DSL.md`](INFORMATION/PLESK_OPERATIONS_DSL.md).
