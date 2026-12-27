# Security and secret handling

Plesk operations cross several secret planes. This page defines the minimum
handling rules for each.

## Secret planes

| Secret | Where it lives | Rule |
| --- | --- | --- |
| Plesk administrator password | secret vault | Used only for Basic Auth key/session creation; never logged |
| REST API key | secret vault | Sent in `X-API-Key`; IP-bound; revocable |
| Panel session id / login URL | process memory only | Bearer secret; never in a receipt, DAG result or ticket |
| SSL It forgery token | process memory only | Short-lived POST authority; never logged |
| FTP password | secret vault | Never read through broad XML `site get` output |
| SSH key / password | secret vault or hardware key | Last-resort transport, explicit authorization |
| Cloudflare/provider token | secret vault | Never mixed into a Plesk document or DAG payload |

## Vault-only values

- Leases come from `wellmanifest/secrets` (Lockerless) or an equivalent typed
  vault. A procedure names the entry and field, not the value.
- Values reach a process on standard input or through a leased environment
  variable, never through `argv` (process listings, shell history, crash dumps).
- A DAG/catalog contains process URIs, effects, argument names and expected
  observations. It never contains a secret value.
- An entry that is no longer used is revoked; a leaked entry is rotated and the
  replacement is stored before the old value disappears.

## Redaction

Redaction is a last line of defence, not a licence to print secrets.

- Redact XML/JSON properties whose name contains `password`, `passwd`,
  `secret`, `token`, `api_key`, `private_key` or `key`.
- Redact `<key>...</key>` and `<property><name>...password...</name><value>...`
  pairs explicitly; generic regexes can miss nested shapes.
- Do not treat a redaction pass as proof that no secret is present. Prefer
  narrow reads that never fetch the secret in the first place.
- Do not print a session URL or forgery token even in a debug log.

## Least privilege

- Choose the narrowest actor: subscription user for its own content; admin API
  only for domain/API-key/session operations; root only for root-only actions.
- Bind API keys to the exact IPs that need them. An unbound admin key requires a
  written exception.
- Root actions (`plesk ext sslit`, `plesk bin secret_key`, privileged
  extensions) require an explicit approval and a named operator or approved
  automated channel.
- A session token is created only for the exact operator action, with
  `skip_mfa` used as a recorded exception, never as a default.

## Transport and verification

- Use HTTPS with normal CA verification. `curl -k` is permitted only for an
  explicit origin probe that records why verification was disabled.
- Verify the presented certificate (SAN, issuer, expiry) in addition to the HTTP
  status.
- Verify DNS on the authoritative nameservers, not a resolver cache.
- Keep provider-side tokens and panel sessions out of the observed output.

## Audit and retention

- Keep the operation id, actor plane, target, effect, approval reference,
  before/after observation, verification result and cleanup result.
- Keep secret values out of all of it. A receipt may contain hashes of outputs,
  not the outputs themselves, when an output could contain a secret.
- Retain receipts and logs per the adopting repository's policy; never extend
  retention by copying a secret-bearing log.

## Incident response

1. Revoke the exposed credential (API key, session, FTP password, SSH key).
2. Rotate and store the replacement in the vault.
3. Audit the exposure window and the actions performed.
4. Remove local run artefacts that contain the value; do not assume removal is
   enough without revocation.
5. Record the incident and the remediation in the adopting repository's evidence
   store.
