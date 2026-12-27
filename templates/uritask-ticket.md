# UriTask ticket — Plesk operation

## Context

- **Project:** {{project}}
- **Repository:** {{owner/repo}}
- **Plesk host:** {{host}}
- **Subscription system user:** {{system_user}}
- **Project manifest:** `templates/plesk-project.yaml` → {{manifest_path}}
- **Plesk/extension versions:** {{versions}}
- **Vault references:** {{vault_entry_names_only}}

## Goal and non-goals

- **Goal:** {{one exact operation and target}}
- **Non-goals:** {{paths/services that must not change}}
- **Success evidence:** {{DNS/TLS/HTTPS/release checks}}

## Procedure

- **Standard:** `wellmanifest/plesk`
- **Recipe:** {{recipe id, e.g. R4 exact-SAN TLS}}
- **Method and actor:** {{rest-v2 / xml-api / cli-root / panel-ui / ssh-root}}
- **Effect:** {{read / write / root}}
- **Before state:** {{observed values}}

## Approvals

- **Write/root approval:** {{reference and operator}}
- **Change window:** {{window}}
- **Exception (if any):** {{policy rule and compensating control}}

## Steps

1. {{read/probe step}}
2. {{human gate or plan}}
3. {{apply step}}
4. {{verification step}}
5. {{cleanup/rollback step}}

## Evidence

- **Operation envelope:** {{path to wellmanifest.plesk/operation/v1 JSON}}
- **Receipt:** {{path}}
- **External verification:** {{DNS authoritative / TLS SAN / HTTPS / checksum}}
- **Logs/error code:** {{errors/CODE.md if any}}

## Cleanup and rollback

- **Cleanup:** {{domain/DNS/docroot removal and verification}}
- **Rollback:** {{previous release / certificate / DNS state}}
- **Rehearsed:** {{yes/no and evidence}}

## Blockers

- {{missing root channel / provider state / rate limit / approval}}

## Notes

- No secret value appears in this ticket, its evidence or its chat transcript.
